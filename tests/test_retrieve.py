import sys

import pytest

import run
from ris import extract, gemini, retrieve
from ris.docs import Page
from ris.retrieve import Chunk


def words(n, w="word"):
    return " ".join([w] * n)


def item(resume_id, name, *texts):
    data = {"resume_id": resume_id, "name": name, "skills": []}
    return data, [Page(i, t, False) for i, t in enumerate(texts, 1)]


@pytest.fixture
def embed(monkeypatch):
    """Fake vectors: [mentions python, mentions java, constant]."""
    def fake(texts):
        return [[float("python" in t.lower()), float("java" in t.lower()), 0.1] for t in texts]
    monkeypatch.setattr(gemini, "embed", fake)


def broken(texts):
    raise gemini.ApiError("boom")


def test_chunks_stay_on_their_page_and_carry_name_and_section():
    long = "\n".join(words(50) for _ in range(12))  # 600 words
    pages = [Page(1, f"Jane Doe\nWORK EXPERIENCE\n{long}", False),
             Page(2, f"still the job\nSkills:\nPython\n{words(600, 'x')}", False), Page(3, "  \n", False)]
    chunks = retrieve.chunk("cv", "Jane Doe", pages)
    for c in chunks:
        assert c.candidate == "Jane Doe" and c.section and len(c.text.split()) <= 250
        assert c.text in pages[c.page - 1].text  # verbatim, never across pages
    assert [(c.page, c.section) for c in chunks][:2] == [(1, "header"), (1, "WORK EXPERIENCE")]
    assert [c.section for c in chunks if c.page == 2][:2] == ["WORK EXPERIENCE", "Skills"]
    assert [c.first for c in chunks] == [True] + [False] * (len(chunks) - 1)
    assert sum(c.section == "WORK EXPERIENCE" and c.page == 1 for c in chunks) >= 3


def test_no_headings_and_no_text_still_give_chunks():
    [c] = retrieve.chunk("cv", "A", [Page(1, "I managed projects\nand gained experience", False)])
    assert c.section == "header"
    [c] = retrieve.chunk("cv", "A", [Page(1, "", True)])
    assert (c.page, c.first) == (1, True)


def test_tokens_keep_language_names():
    assert retrieve.tokens("C++, C#, .NET and Node.js.") == ["c++", "c#", ".net", "and", "node.js"]


def test_bm25_and_rrf():
    docs = [["java"], ["python", "python"], ["python", "x", "y", "z"], ["none"]]
    assert retrieve.bm25(["python"], docs) == [1, 2]
    # 0: 1/61 + 1/63, 1: 1/62 + 1/62, 2: 1/63 + 1/61
    assert retrieve.rrf([[0, 1, 2], [2, 1, 0]]) == [0, 2, 1]
    assert retrieve.rrf([[1], [1, 2]]) == [1, 2]


def test_select():
    def c(r, i, text="t" * 40):
        return Chunk(r, r, 1, "s", f"{i}{text}", first=i == 0)
    ranked = [c("a", 3), c("a", 2), c("a", 1), c("a", 0), c("b", 1), c("b", 0)]
    got = retrieve.select(ranked, k=2)
    assert [(x.resume_id, x.text[0]) for x in got] == [("a", "3"), ("a", "0"), ("b", "1"), ("b", "0")]
    assert retrieve.select(ranked, mode="global", k=2) == ranked[:2]
    assert retrieve.select(ranked, mode="all") == ranked
    with pytest.raises(ValueError):
        retrieve.select(ranked, mode="nope")


def test_select_budget_lowers_k_but_keeps_every_resume(monkeypatch):
    ranked = [Chunk(r, r, 1, "s", "t" * 400, first=i == 0) for r in "ab" for i in range(3)]
    monkeypatch.setenv("RIS_MAX_CONTEXT_TOKENS", "450")
    assert [c.resume_id for c in retrieve.select(ranked, k=3)] == ["a", "a", "b", "b"]
    assert len(retrieve.select(ranked, mode="global", k=6)) == 4
    monkeypatch.setenv("RIS_MAX_CONTEXT_TOKENS", "1")
    got = retrieve.select(ranked, k=3)
    assert [c.resume_id for c in got] == ["a", "b"] and all(c.first for c in got)


def test_rank_hybrid_and_fallback(embed, monkeypatch, tmp_path, capsys):
    retrieve.build_index([item("a", "Ann", "Java developer"), item("b", "Bob", "Python developer")], tmp_path)
    assert [c.resume_id for c in retrieve.rank("python", tmp_path)] == ["b", "a"]
    index = retrieve.load(tmp_path)
    assert index["resumes"]["a"]["data"]["name"] == "Ann" and index["resumes"]["a"]["pages"][0].text == "Java developer"
    monkeypatch.setattr(gemini, "embed", broken)
    assert [c.resume_id for c in retrieve.rank("python", tmp_path)] == ["b", "a"]
    assert "BM25" in capsys.readouterr().err
    with pytest.raises(gemini.ApiError):
        retrieve.rank("python", tmp_path, strict=True)
    assert len(retrieve.rank("python", tmp_path, hybrid=False, strict=True)) == 2


def test_index_skips_bad_files_and_replaces_old_index(embed, monkeypatch, tmp_path, capsys):
    cvs, out = tmp_path / "cvs", tmp_path / "index"
    cvs.mkdir()
    for name in ("bad.pdf", "good.pdf"):
        (cvs / name).write_bytes(b"x")

    def fake(resume_id, path):
        if resume_id == "bad":
            raise ValueError("broken PDF")
        return {"name": None}, [Page(1, f"text of {resume_id}", False)]

    monkeypatch.setattr(extract, "extract", fake)
    retrieve.build_index([item("old", "Old", "old text")], out)
    assert retrieve.index_folder(cvs, out) == 0
    assert "bad: broken PDF" in capsys.readouterr().err
    assert list(retrieve.load(out)["resumes"]) == ["good"]
    assert retrieve.load(out)["chunks"][0].candidate == "good"
    before = (out / "index.json").read_bytes()
    monkeypatch.setattr(gemini, "embed", broken)
    assert retrieve.index_folder(cvs, out) == 0  # embedding down: a BM25-only index
    assert "BM25" in capsys.readouterr().err
    index = retrieve.load(out)
    assert (index["embed_model"], index["vectors"], list(index["resumes"])) == (None, [], ["good"])
    assert [c.resume_id for c in retrieve.rank("good", out)] == ["good"]
    with pytest.raises(gemini.ApiError):
        retrieve.rank("good", out, strict=True)
    before = (out / "index.json").read_bytes()
    (cvs / "good.pdf").unlink()
    assert retrieve.index_folder(cvs, out) == 1
    assert (out / "index.json").read_bytes() == before and [p.name for p in out.iterdir()] == ["index.json"]


def test_index_accepts_the_output_folder_of_extract(embed, monkeypatch, tmp_path):
    cvs, extracted, out = tmp_path / "cvs", tmp_path / "extracted", tmp_path / "index"
    cvs.mkdir()
    monkeypatch.setattr(extract, "STORE", tmp_path / "store")
    (cvs / "cv.pdf").write_bytes(b"x")
    (cvs / "cv.png").write_bytes(b"x")  # the ids cv_pdf and cv_png must survive the round trip
    monkeypatch.setattr(extract, "extract",
                        lambda resume_id, path: ({"name": path.suffix}, [Page(1, path.name, False)]))
    assert extract.extract_folder(cvs, extracted) == 0
    assert sorted(p.name for p in extracted.glob("*.json")) == ["cv_pdf.json", "cv_png.json"]
    moved = extracted.rename(tmp_path / "moved")
    for path in cvs.iterdir():
        path.unlink()  # only the JSON and .ris are needed
    assert retrieve.index_folder(moved, out) == 0
    assert sorted(retrieve.load(out)["resumes"]) == ["cv_pdf", "cv_png"]
    (moved / "cv_pdf.json").write_text('{"name": "edited"}', encoding="utf-8")
    assert retrieve.index_folder(moved, out) == 0
    assert list(retrieve.load(out)["resumes"]) == ["cv_png"]  # the edited file is left out


def test_cli_index(monkeypatch, tmp_path):
    seen = []
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(retrieve, "index_folder", lambda folder: seen.append(folder) or 0)
    monkeypatch.setattr(sys, "argv", ["run.py", "index", "--input", str(tmp_path)])
    with pytest.raises(SystemExit) as e:
        run.main()
    assert e.value.code == 0 and seen == [tmp_path]


@pytest.mark.parametrize("error", [gemini.DailyQuota])
def test_index_api_error_keeps_the_complete_index(embed, monkeypatch, tmp_path, error):
    cvs, out = tmp_path / "cvs", tmp_path / "index"
    cvs.mkdir()
    for name in ("a.pdf", "b.pdf"):
        (cvs / name).write_bytes(b"x")

    def fake(resume_id, path):
        if resume_id == "b":
            raise error("quota")
        return item(resume_id, None, "text")

    monkeypatch.setattr(extract, "extract", fake)
    retrieve.build_index([item("old", "Old", "old text")], out)
    with pytest.raises(error):
        retrieve.index_folder(cvs, out)
    assert list(retrieve.load(out)["resumes"]) == ["old"]


def test_context_budget_is_capped_by_tokens_per_minute(embed, monkeypatch):
    chunks = [Chunk("a", "Ann", 1, "s", words(100), True), Chunk("a", "Ann", 1, "s", words(100))]
    assert len(retrieve.select(chunks)) == 2
    monkeypatch.setenv("RIS_TPM", "300")
    assert len(retrieve.select(chunks)) == 1


def test_tokens_split_possessives_and_hyphens():
    assert retrieve.tokens("Ann's Python-based app") == ["ann", "s", "python", "based", "app"]


def test_rank_ignores_vectors_of_another_embed_model(embed, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("RIS_EMBED_MODEL", "old-model")
    retrieve.build_index([item("a", "Ann", "Java developer"), item("b", "Bob", "Python developer")], tmp_path)
    monkeypatch.setenv("RIS_EMBED_MODEL", "new-model")
    monkeypatch.setattr(gemini, "embed", lambda texts: pytest.fail("vectors are not comparable"))
    assert [c.resume_id for c in retrieve.rank("python", tmp_path)] == ["b", "a"]
    assert "old-model" in capsys.readouterr().err
    with pytest.raises(gemini.ApiError):
        retrieve.rank("python", tmp_path, strict=True)
    assert len(retrieve.rank("python", tmp_path, hybrid=False, strict=True)) == 2
