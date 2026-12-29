import json
import sys

import pytest

import run
from ris import answer, gemini, retrieve
from ris.docs import Page


def verdict(resume_id, match, *evidence):
    return {"resume_id": resume_id, "match": match, "evidence": [{"page": p, "quote": q} for p, q in evidence]}


def reply(*verdicts, answerable=True, text="Jane Doe."):
    return {"verdicts": list(verdicts), "answerable": answerable, "answer": text}


class Model:
    def __init__(self):
        self.replies, self.calls = [], []

    def generate(self, prompt, schema, *, files=(), model=None, run=0):
        self.calls.append((prompt, schema, model))
        item = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(item, Exception):
            raise item
        return {"data": item}


@pytest.fixture
def model(monkeypatch, tmp_path):
    fake = Model()
    monkeypatch.setattr(gemini, "generate", fake.generate)
    monkeypatch.setattr(gemini, "embed", lambda texts: [[1.0, 0.0] for _ in texts])
    monkeypatch.setattr(answer, "_model", None)
    monkeypatch.setattr(answer, "JD", tmp_path / "job_description.md")
    return fake


@pytest.fixture
def folder(model, tmp_path):
    items = [({"resume_id": "jane", "name": "Jane Doe"},
              [Page(1, "Jane Doe\nPython developer", False), Page(2, "Led the billing team", False)]),
             ({"resume_id": "bob", "name": "Bob Roe"}, [Page(1, "Bob Roe\nJava developer", False)])]
    retrieve.build_index(items, tmp_path / "index")
    return tmp_path / "index"


def ask(folder, question="Who knows Python?", **options):
    return answer.answer({"id": 7, "question": question}, folder, **options)


def test_line_shape_and_schema_order(model, folder):
    model.replies = [reply(verdict("jane", True, (1, "python   DEVELOPER")), verdict("bob", False, (1, "Java developer")))]
    assert ask(folder) == {"id": 7, "answer": "Jane Doe.", "answerable": True,
                           "citations": [{"resume_id": "jane", "page": 1, "quote": "Python developer"}]}
    prompt, schema, _ = model.calls[0]
    assert list(schema["properties"]) == ["verdicts", "answerable", "answer"]
    assert list(schema["properties"]["verdicts"]["items"]["properties"]) == ["resume_id", "evidence", "match"]
    assert "Who knows Python?" in prompt and "Java developer" in prompt and "job_description" not in prompt


def test_job_description_is_included_when_present(model, folder):
    answer.JD.write_text("Backend role: Go", encoding="utf-8")
    model.replies = [reply(verdict("jane", True), verdict("bob", False))]
    ask(folder)
    assert "Backend role: Go" in model.calls[0][0]


def test_missing_verdict_is_asked_once_more(model, folder):
    model.replies = [reply(verdict("jane", True)), reply(verdict("jane", True), verdict("bob", False))]
    ask(folder)
    assert len(model.calls) == 2 and "bob" in model.calls[1][0].split("Question:")[-1]
    model.calls.clear()
    model.replies = [reply(verdict("jane", True))]  # still missing: give up
    assert ask(folder)["answerable"] and len(model.calls) == 2


def test_named_person_limits_the_context(model, folder):
    model.replies = [reply(verdict("bob", True, (1, "Java developer")), text="Bob Roe writes Java.")]
    ask(folder, "What does bob roe do?")
    assert len(model.calls) == 1 and "Jane Doe" not in model.calls[0][0]
    model.calls.clear()
    ask(folder, "Who knows more Java than Bob Roe?")
    assert "Jane Doe" in model.calls[0][0]


def test_missing_names_are_added(model, folder):
    model.replies = [reply(verdict("jane", True), verdict("bob", True), text="Jane Doe does.")]
    text = ask(folder)["answer"]
    assert text.startswith("Jane Doe does.") and "Bob Roe" in text and text.count("Jane Doe") == 1


def test_wrong_page_is_fixed_and_unfound_quote_dropped(model, folder):
    model.replies = [reply(verdict("jane", True, (1, "Led the billing team"), (2, "Invented sentence here")),
                           verdict("bob", True, (1, "Nothing like this")), text="Jane Doe, Bob Roe")]
    result = ask(folder)
    assert result["citations"] == [{"resume_id": "jane", "page": 2, "quote": "Led the billing team"}]
    assert result["answerable"] and "Bob Roe" in result["answer"]


@pytest.mark.parametrize("data, expected", [
    (reply(verdict("jane", True, (1, "Python developer")), verdict("bob", False), answerable=False,
           text="The resumes do not say."), "The resumes do not say."),
    # a list question nobody matches
    (reply(verdict("jane", False, (1, "Python developer")), verdict("bob", False), text="Nobody."),
     answer.NOT_FOUND["en"]),
])
def test_unanswerable(model, folder, data, expected):
    model.replies = [data]
    result = ask(folder)
    assert (result["answerable"], result["citations"], result["answer"]) == (False, [], expected)


def test_not_found_follows_the_question_language(model, folder):
    model.replies = [reply(verdict("jane", False), verdict("bob", False), text="")]
    assert ask(folder, "Ai biết tiếng Nhật?")["answer"] == answer.NOT_FOUND["vi"]


def test_daily_quota_switches_model(model, folder, capsys):
    good = reply(verdict("jane", True), verdict("bob", False))
    model.replies = [gemini.DailyQuota("daily quota used up"), good]
    with pytest.raises(gemini.DailyQuota):
        ask(folder, fallback=False)
    model.replies = [gemini.DailyQuota("daily quota used up"), good]
    ask(folder)
    ask(folder)
    assert [m for _, _, m in model.calls[-3:]] == ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite",
                                                   "gemini-3.1-flash-lite"]
    assert "switching" in capsys.readouterr().err


def test_answer_file(model, folder, tmp_path, capsys):
    questions = tmp_path / "q.jsonl"
    questions.write_text('{"id": 1, "question": "Who?", "accept": [["GOLD"]]}\n\n'
                         '{"id": "b", "question": "Who else?"}\nnot json\n', encoding="utf-8-sig")
    good = reply(verdict("jane", True), verdict("bob", False), text="Jane Doe \ud800")
    model.replies = [good, gemini.ApiError("boom")]
    out = tmp_path / "out" / "a.jsonl"
    assert answer.answer_file(questions, out, folder) == 2
    lines = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines()]
    assert [x["id"] for x in lines] == [1, "b", 4]
    assert [x["answerable"] for x in lines] == [True, False, False]
    assert all(set(x) == {"id", "answer", "citations", "answerable"} and x["answer"] for x in lines)
    assert "GOLD" not in model.calls[0][0] and "boom" in capsys.readouterr().err


def test_ask_command(model, folder, tmp_path, monkeypatch, capsys):
    questions, out = tmp_path / "q.jsonl", tmp_path / "a.jsonl"
    questions.write_text('{"id": 1, "question": "Who?"}\n', encoding="utf-8")
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(sys, "argv", ["run.py", "ask", "--questions", str(questions), "--output", str(out)])
    monkeypatch.setattr(retrieve, "INDEX", tmp_path / "none")
    with pytest.raises(SystemExit) as e:
        run.main()
    assert "run.py index" in str(e.value.code) and not out.exists()
    monkeypatch.setattr(retrieve, "INDEX", folder)
    model.replies = [gemini.ApiError("boom")]
    with pytest.raises(SystemExit) as e:
        run.main()
    assert e.value.code == 1 and json.loads(out.read_text(encoding="utf-8"))["id"] == 1
