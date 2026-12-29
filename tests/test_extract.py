import json
import sys

import jsonschema
import pymupdf
import pytest

import run
from ris import extract, gemini

SCHEMA = json.loads(extract.SCHEMA_FILE.read_text(encoding="utf-8"))
EMPTY = {"name": None, "email": None, "phone": None, "education": [], "experience": [],
         "skills": [], "projects": [], "certifications": []}


def job(quote, page=1, start="03/2024", end="Present"):
    return {"company": "Acme Co., Ltd", "title": "Intern", "start_date": start, "end_date": end,
            "description": None, "page": page, "quote": quote}


def pdf(path, *pages, **save):
    with pymupdf.open() as doc:
        for text in pages:
            page = doc.new_page()
            if text:
                page.insert_text((50, 50), text)
        doc.save(path, **save)
    return path


@pytest.fixture
def model(monkeypatch):
    """Fake gemini.generate: replies are dicts or exceptions, the last one repeats."""
    class Model:
        replies = [EMPTY]
        calls = []

        def generate(self, prompt, schema, *, files=(), model=None, run=0):
            self.calls.append({"prompt": prompt, "schema": schema, "files": list(files), "model": model})
            reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
            if isinstance(reply, BaseException):
                raise reply
            return {"data": json.loads(json.dumps(reply)), "model": model}

    fake = Model()
    fake.replies, fake.calls = [EMPTY], []
    monkeypatch.setattr(gemini, "generate", fake.generate)
    monkeypatch.setattr(extract, "_model", None)
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setenv("RIS_MODEL", "main")
    monkeypatch.setenv("RIS_FALLBACK_MODEL", "spare")
    return fake


def test_page_fixed_dates_normalized_and_request(model, tmp_path):
    path = pdf(tmp_path / "cv.pdf", "Jane Doe, a line of page one text", "Worked at Acme Co., Ltd as an intern here")
    model.replies = [EMPTY | {"experience": [
        job("Worked at Acme Co., Ltd", page=1), job("not on any page", page=9), job("", page=2)]}]
    data, pages = extract.extract("cv", path)
    jsonschema.validate(data, SCHEMA)
    assert [e["page"] for e in data["experience"]] == [2, 2, 2]
    assert data["experience"][0]["start_date"] == "2024-03" and data["experience"][0]["end_date"] == "present"
    assert [p.number for p in pages] == [1, 2]
    [call] = model.calls
    assert call["files"] == [path] and "Worked at Acme" in call["prompt"] and "pages" not in call["schema"]["properties"]
    request = json.dumps(call["schema"])
    assert '"pattern"' not in request and '"minimum"' not in request


@pytest.mark.parametrize("raw, want", [
    ("03/2024", "2024-03"), ("Mar 2024", "2024-03"), ("September, 2023", "2023-09"), ("2024-3", "2024-03"),
    ("15/03/2024", "2024-03"), ("2024-03-15", "2024-03"), ("tháng 3/2024", "2024-03"), ("2024", "2024"),
    ("Present", "present"), ("Hiện tại", "present"), ("Summer 2023", "2023"), ("13/2024", "2024"),
    ("soon", None), ("", None), (None, None),
])
def test_dates(raw, want):
    assert extract.date(raw) == want


def test_scanned_page_is_transcribed(model, tmp_path):
    path = pdf(tmp_path / "cv.pdf", "A first page with a real text layer", "")
    model.replies = [EMPTY | {"experience": [job("Barista at Cafe", page=1)],
                             "pages": [{"page": 2, "text": "Barista at Cafe 2022"}, {"page": 1, "text": "ignored"}]}]
    data, pages = extract.extract("cv", path)
    assert "pages" in model.calls[0]["schema"]["required"]
    assert "pages" not in data and data["experience"][0]["page"] == 2
    assert pages[0].text.startswith("A first page") and pages[1].text == "Barista at Cafe 2022"
    jsonschema.validate(data, SCHEMA)


def test_batch_survives_bad_files(model, tmp_path, monkeypatch, capsys):
    cvs, out = tmp_path / "in", tmp_path / "out"
    cvs.mkdir()
    (cvs / "a_broken.pdf").write_bytes(b"garbage")
    pdf(cvs / "b_locked.pdf", "secret", encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="u", owner_pw="o")
    pdf(cvs / "c_good.pdf", "Jane Doe, a perfectly fine resume page")
    model.replies = [EMPTY | {"name": "Jane Doe"}]
    monkeypatch.setattr(sys, "argv", ["run.py", "extract", "--input", str(cvs), "--output", str(out)])
    with pytest.raises(SystemExit) as stop:
        run.main()
    assert stop.value.code == 1
    results = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in out.iterdir()}
    assert results == {"a_broken.json": EMPTY, "b_locked.json": EMPTY, "c_good.json": EMPTY | {"name": "Jane Doe"}}
    for data in results.values():
        jsonschema.validate(data, SCHEMA)
    err = capsys.readouterr().err
    assert "a_broken" in err and "b_locked" in err and "password" in err


def test_daily_quota_falls_back_for_the_rest_of_the_run(model, tmp_path, capsys):
    cvs, out = tmp_path / "in", tmp_path / "out"
    cvs.mkdir()
    for name in "abc":
        pdf(cvs / f"{name}.pdf", "Jane Doe, a perfectly fine resume page")
    model.replies = [gemini.DailyQuota("used up"), EMPTY, EMPTY, gemini.DailyQuota("spare used up")]
    assert extract.extract_folder(cvs, out) == 1
    assert [c["model"] for c in model.calls] == ["main", "spare", "spare", "spare"]
    assert len(list(out.glob("*.json"))) == 3
    err = capsys.readouterr().err
    assert "switching to spare" in err and "c: " in err


def test_each_result_is_written_before_the_next_call(model, tmp_path):
    cvs, out = tmp_path / "in", tmp_path / "out"
    cvs.mkdir()
    for name in "ab":
        pdf(cvs / f"{name}.pdf", "Jane Doe, a perfectly fine resume page")
    model.replies = [EMPTY, KeyboardInterrupt()]
    with pytest.raises(KeyboardInterrupt):
        extract.extract_folder(cvs, out)
    assert [p.name for p in out.iterdir()] == ["a.json"]


def test_unwritable_output_and_lone_surrogate_do_not_stop_the_batch(model, tmp_path):
    cvs, out = tmp_path / "in", tmp_path / "out"
    cvs.mkdir()
    for name in "ab":
        pdf(cvs / f"{name}.pdf", "Jane Doe, a perfectly fine resume page")
    (out / "a.json").mkdir(parents=True)
    model.replies = [EMPTY | {"name": "Jane\ud800"}]
    assert extract.extract_folder(cvs, out) == 1
    assert json.loads((out / "b.json").read_text(encoding="utf-8"))["name"] == "Jane?"
