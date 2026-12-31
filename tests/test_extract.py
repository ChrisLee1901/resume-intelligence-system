import json
import sys
import tempfile
import unicodedata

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
def model(monkeypatch, tmp_path):
    """Fake gemini.generate: replies are dicts or exceptions, the last one repeats."""
    class Model:
        replies = [EMPTY]
        calls = []

        def generate(self, prompt, schema, *, files=(), model=None, run=0, resolution=None):
            self.calls.append({"prompt": prompt, "schema": schema, "files": list(files), "model": model})
            reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
            if isinstance(reply, BaseException):
                raise reply
            return {"data": json.loads(json.dumps(reply)), "model": model}

    fake = Model()
    fake.replies, fake.calls = [EMPTY], []
    monkeypatch.setattr(gemini, "generate", fake.generate)
    monkeypatch.setattr(extract, "_model", None)
    monkeypatch.setattr(extract, "STORE", tmp_path / "store")
    monkeypatch.setattr(gemini, "RECORDINGS", tmp_path / "recordings")
    monkeypatch.setattr(gemini, "LIVE", False)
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
    assert stop.value.code == 0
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
    assert extract.extract_folder(cvs, out) == 1  # a run cut short by the quota must not look complete
    assert [c["model"] for c in model.calls] == ["main", "spare", "spare", "spare"]
    assert len(list(out.glob("*.json"))) == 3
    err = capsys.readouterr().err
    assert "switching to spare" in err and "c: " in err


def test_unwritable_page_store_keeps_the_result(model, tmp_path, capsys):
    cvs, out = tmp_path / "in", tmp_path / "out"
    cvs.mkdir()
    pdf(cvs / "a.pdf", "Jane Doe, a perfectly fine resume page")
    (extract.STORE.parent / "pages").write_text("a file where the folder should be", encoding="utf-8")
    model.replies = [EMPTY | {"name": "Jane Doe"}]
    assert extract.extract_folder(cvs, out) == 0
    assert json.loads((out / "a.json").read_text(encoding="utf-8"))["name"] == "Jane Doe"
    assert "warning" in capsys.readouterr().err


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
        pdf(cvs / f"{name}.pdf", f"Jane Doe, a perfectly fine resume page {name}")
    (out / "a.json").mkdir(parents=True)
    model.replies = [EMPTY | {"name": "Jane\ud800"}]
    assert extract.extract_folder(cvs, out) == 0
    assert json.loads((out / "b.json").read_text(encoding="utf-8"))["name"] == "Jane?"


def scanned_reply(*pages):
    return EMPTY | {"pages": [{"page": n, "text": t} for n, t in pages]}


def test_transcription_entries_are_joined(model, tmp_path, capsys):
    two = pdf(tmp_path / "two.pdf", "", "")
    model.replies = [scanned_reply((1, "top"), (1, "bottom"))]
    pages = extract.extract("two", two)[1]
    assert [p.text.strip() for p in pages] == ["top\nbottom", ""]
    err = capsys.readouterr().err
    assert "page 2" in err and "page 1" not in err
    one = pdf(tmp_path / "one.pdf", "")
    model.replies = [scanned_reply((1, "left"), (2, "right"))]
    assert extract.extract("one", one)[1][0].text == "left\nright"


@pytest.mark.parametrize("raw, want", [
    ("to present", "present"), ("till now", "present"), ("Present (part-time)", "present"),
    (unicodedata.normalize("NFD", "Hiện tại"), "present"), ("từ đó đến nay", "present"),
    ("tháng 3 năm 2024", "2024-03"), ("Tháng 3, 2024", "2024-03"),
])
def test_more_dates(raw, want):
    assert extract.date(raw) == want


@pytest.mark.parametrize("raw, start, end", [
    ("2020 - 2022", "2020", "2022"), ("2020-2022", "2020", "2022"), ("03/2020 - 05/2022", "2020-03", "2022-05"),
    ("Jan 2021 - Present", "2021-01", "present"), ("2024-03-15", "2024-03", "2024-03"),
])
def test_date_ranges(raw, start, end):
    assert (extract.date(raw), extract.date(raw, end=True)) == (start, end)


def test_stored_result_survives_a_new_process(model, tmp_path, monkeypatch):
    path = pdf(tmp_path / "cv.pdf", "Jane Doe, a perfectly fine resume page")
    model.replies = [gemini.DailyQuota("used up"), EMPTY | {"name": "Spare"}, EMPTY | {"name": "Main"}]
    data, pages = extract.extract("cv", path)
    monkeypatch.setattr(extract, "_model", None)  # as in a later process, quota reset
    assert extract.extract("cv", path) == (data, pages) and len(model.calls) == 2
    # a result from the fallback model does not count when the fallback is disabled
    assert extract.extract("cv", path, fallback=False)[0]["name"] == "Main"
    assert extract.extract("cv", path, fallback=False)[0]["name"] == "Main" and len(model.calls) == 3


@pytest.mark.parametrize("bypass", ["live", "recording", "corrupt", "model"])
def test_store_is_bypassed(model, tmp_path, monkeypatch, bypass):
    path = pdf(tmp_path / "cv.pdf", "Jane Doe, a perfectly fine resume page")
    extract.extract("cv", path)
    if bypass == "live":
        monkeypatch.setattr(gemini, "LIVE", True)
    elif bypass == "recording":
        monkeypatch.setattr(gemini, "recorded", lambda *a, **k: True)
    elif bypass == "corrupt":
        next(extract.STORE.iterdir()).write_text("{", encoding="utf-8")
    else:
        monkeypatch.setenv("RIS_MODEL", "newer")
    extract.extract("cv", path)
    assert len(model.calls) == 2


def test_no_fallback_raises(model, tmp_path, monkeypatch):
    path = pdf(tmp_path / "cv.pdf", "Jane Doe, a perfectly fine resume page")
    monkeypatch.setattr(extract, "_model", "spare")
    model.replies = [gemini.DailyQuota("used up")]
    with pytest.raises(gemini.DailyQuota):
        extract.extract("cv", path, fallback=False)
    assert [c["model"] for c in model.calls] == ["main"]


def test_output_uses_default_mode_and_leaves_no_tmp(model, tmp_path, monkeypatch):
    target = tmp_path / "a.json"
    monkeypatch.setattr(tempfile, "NamedTemporaryFile", None)  # it creates 0600 files
    extract._write(target, EMPTY)
    assert json.loads(target.read_text(encoding="utf-8")) == EMPTY
    blocked = tmp_path / "b.json"
    blocked.mkdir()
    with pytest.raises(OSError):
        extract._write(blocked, EMPTY)
    assert not list(tmp_path.glob("*.tmp"))


def test_file_failing_twice_is_counted_once(model, tmp_path, capsys):
    cvs, out = tmp_path / "in", tmp_path / "out"
    cvs.mkdir()
    (cvs / "a.pdf").write_bytes(b"garbage")
    (out / "a.json").mkdir(parents=True)
    assert extract.extract_folder(cvs, out) == 1
    assert "extracted 0 of 1" in capsys.readouterr().out


@pytest.mark.parametrize("quote, before, after", [
    ("Licence, FCC Mar. 2024", {"date": "2024"}, {"date": "2024-03"}),  # the month was lost
    ("Clerk\n08/2012 – 12/2014", {"start_date": "2012-08", "end_date": "2012-12"},
     {"start_date": "2012-08", "end_date": "2014-12"}),
    ("Clerk, treasurer of the club 2013", {"start_date": "2010-09", "end_date": "2014-06"}, None),  # another date
    ("Clerk\nJan '23 – Present", {"start_date": "2023-01", "end_date": "present"}, None),
    ("TOEIC T8/2025", {"date": "2025-08"}, None),
    ("Clerk 2024", {"start_date": None, "end_date": "2024"}, None),
    ("Current role since 03/2020", {"start_date": "2020", "end_date": "present"}, None)])
def test_dates_are_checked_against_the_quote(quote, before, after):
    item = before | {"quote": quote}
    extract._check_dates(item)
    assert item == (after or before) | {"quote": quote}


def test_role_technologies_and_skill_rows(model, tmp_path):
    project = {"name": "Kiosk", "description": "Sells tea.", "page": 1, "quote": "Kiosk"}
    model.replies = [EMPTY | {
        "projects": [project | {"role": "Role: lead (3 people)", "technologies": "Go, SQL"},
                     project | {"role": None, "technologies": None},
                     project | {"description": None, "role": "Solo", "technologies": None}],
        "skills": ["Selenium, Postman; SQL", "Cloud (AWS, GCP)", "C++"]}]
    data, _ = extract.extract("cv", pdf(tmp_path / "cv.pdf", "Jane Doe, a line of page one text"))
    assert [p["description"] for p in data["projects"]] == ["Role: lead (3 people) Sells tea.", "Sells tea.", "Solo"]
    assert data["skills"] == ["Selenium", "Postman", "SQL", "Cloud (AWS, GCP)", "C++"]
    jsonschema.validate(data, SCHEMA)


@pytest.mark.parametrize("name, text, want", [("a.pdf", "Jane Doe, a line of page one text", None),
                                               ("b.pdf", "", "HIGH"), ("c.png", None, "ULTRA_HIGH")])
def test_scans_and_images_are_read_at_high_resolution(model, monkeypatch, tmp_path, name, text, want):
    path = tmp_path / name
    path.write_bytes(b"image") if text is None else pdf(path, text)
    seen, plain = [], model.generate
    monkeypatch.setattr(gemini, "generate", lambda *a, resolution=None, **k: seen.append(resolution) or plain(*a, **k))
    model.replies = [EMPTY | {"pages": [{"page": 1, "text": "Jane"}]}]
    extract.extract("cv", path)
    assert seen == [want]


@pytest.mark.parametrize("printed, want", [("Hillside College · Austin, TX", "Hillside College"),
                                           ("Khoa CNTT · Đại học Hillside", "Khoa CNTT · Đại học Hillside"),
                                           ("Khoa CNTT · ĐH Hillside", "Khoa CNTT · ĐH Hillside")])
def test_a_city_after_a_dot_is_not_part_of_a_name(model, tmp_path, printed, want):
    school = {"degree": "BSc · Physics", "start_date": None, "end_date": None, "page": 1, "quote": "Hillside"}
    model.replies = [EMPTY | {"education": [school | {"institution": printed}]}]
    [entry] = extract.extract("cv", pdf(tmp_path / "cv.pdf", "Jane Doe, a line of page one text"))[0]["education"]
    assert (entry["institution"], entry["degree"]) == (want, "BSc · Physics")
