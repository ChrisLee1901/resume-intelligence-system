import json

import httpx
import pymupdf
import pytest

from ris import answer, config, evaluate, extract, gemini

KEY = "sekret-key"
USAGE = {"promptTokenCount": 1000, "candidatesTokenCount": 100, "thoughtsTokenCount": 100}


def fake_api(request):
    body = json.loads(request.content)
    if request.url.path.endswith("batchEmbedContents"):
        return httpx.Response(200, json={"embeddings": [{"values": [1.0] * 768} for _ in body["requests"]]})
    parts = body["contents"][0]["parts"]
    if "inlineData" in parts[0]:  # extraction
        data = {"name": "Jane Doe", "email": None, "phone": None, "education": [], "experience": [],
                "skills": ["Python"], "projects": [],
                "certifications": [{"name": "AWS", "issuer": None, "date": "May 2020", "page": 9,
                                    "quote": "AWS  certificate"}]}
        if "are scans" in str(parts):
            data["pages"] = [{"page": 1, "text": "Jane Doe"}]
    else:
        data = {"type": "single", "answerable": True, "answer": "Python",
                "verdicts": [{"resume_id": "R1", "match": True, "evidence": [{"page": 1, "quote": "Python"}]}]}
    return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": json.dumps(data)}]}}],
                                     "usageMetadata": USAGE})


@pytest.fixture
def world(tmp_path, monkeypatch):
    class World:
        cfg = {"GEMINI_API_KEY": KEY, **config.DEFAULTS}
        requests, handler = [], staticmethod(fake_api)

        def handle(self, request):
            self.requests.append(request)
            return self.handler(request)

        def run(self, **options):
            evaluate.run(tmp_path / "labels", tmp_path / "metrics.json", **options)
            return json.loads((tmp_path / "metrics.json").read_text(encoding="utf-8"))

    world = World()
    world.requests, world.path = [], tmp_path
    monkeypatch.setattr(config, "load", lambda: dict(world.cfg))
    monkeypatch.setattr(gemini, "_client", httpx.Client(transport=httpx.MockTransport(world.handle)))
    monkeypatch.setattr(gemini, "_sleep", lambda s: None)
    monkeypatch.setattr(gemini, "_windows", {})
    monkeypatch.setattr(gemini, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(gemini, "RECORDINGS", tmp_path / "recordings")
    monkeypatch.setattr(evaluate, "WORK", tmp_path / "work")
    monkeypatch.setattr(extract, "STORE", extract.STORE)
    monkeypatch.setattr(answer, "JD", tmp_path / "job_description.md")

    labels = tmp_path / "labels"
    labels.mkdir()
    (tmp_path / "resumes").mkdir()
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Jane Doe\nPython developer\nAWS certificate May 2020")
        doc.save(tmp_path / "resumes" / "jane.pdf")
    (labels / "config.json").write_text('{"resumes": "../resumes"}', encoding="utf-8")
    (labels / "ie_gold.json").write_text(json.dumps(
        {"jane": {"split": "dev", "name": "Jane Doe", "skills": ["Python"]}}), encoding="utf-8")
    question = {"id": "q1", "question": "What does Jane Doe code in?", "type": "single", "split": "test",
                "answerable": True, "accept": [["Python"]], "reject": [], "candidates": None,
                "sources": [{"resume_id": "jane", "page": 1}]}
    (labels / "qa_gold.jsonl").write_text(json.dumps(question) + "\n", encoding="utf-8")
    (labels / "PROVENANCE.md").write_text("## ie_gold.json\n- `human_reviewed: false`\n## qa_gold.jsonl\n"
                                          "- `human_reviewed: false`\n## Other\n", encoding="utf-8")
    return world


def test_recorded_run_replays_without_key_or_cache(world, capsys):
    world.run()  # fills .ris only: a later --record run must still copy everything
    first = world.run(record=True)
    assert KEY not in "".join(p.read_text(encoding="utf-8") for p in (world.path / "recordings").iterdir())

    for path in [*(world.path / "cache").iterdir()]:
        path.unlink()
    world.cfg["GEMINI_API_KEY"] = ""
    world.requests.clear()
    capsys.readouterr()
    again = world.run()
    assert not world.requests
    # 1 extraction, 4 answers (whole resume, passages, answer first, run=1), 1 passage and 1 question embedding
    assert "7 replayed from recorded API responses, 0 live" in capsys.readouterr().out
    assert again["scores"] == first["scores"] and again["usage"] == first["usage"]

    scores = again["scores"]
    assert scores["extraction"]["all"]["strict"]["fields"]["skills"]["f1"] == 1.0
    assert scores["extraction"]["by_file_type"]["text_pdf"]["n"] == 1
    assert scores["extraction"]["test"]["n"] == 0
    assert scores["retrieval"]["test"]["recall@5"]["value"] == 1.0
    assert scores["qa"]["all"]["answer_accuracy"]["value"] == 1.0
    assert scores["quote_match"]["extraction"] == {"n": 1, "on_claimed_page": 0.0, "on_any_page": 1.0}
    assert scores["quote_match"]["qa"] == {"n": 1, "on_claimed_page": 1.0, "on_any_page": 1.0}
    assert again["usage"]["qa"]["usd"] == pytest.approx((1000 * 0.30 + 200 * 2.50) / 1e6)
    assert again["usage"]["extraction"]["latency_secs"]["n"] == 1
    assert again["human_reviewed"] == {"ie_gold.json": False, "qa_gold.jsonl": False}
    assert gemini.LOG is None and not gemini.LIVE


@pytest.mark.parametrize("gone", ["generate", "embed"])
def test_missing_recording_without_key_lists_it_and_writes_nothing(world, gone):
    world.run(record=True)
    (world.path / "metrics.json").unlink()
    for folder in ("cache", "recordings"):
        for path in (world.path / folder).iterdir():
            value = json.loads(path.read_text(encoding="utf-8"))
            if (gone == "embed") == ("embedding" in value):
                path.unlink()
    world.cfg["GEMINI_API_KEY"] = ""
    with pytest.raises(gemini.ApiError, match="jane" if gone == "generate" else "embeddings"):
        world.run()
    assert not (world.path / "metrics.json").exists()


def test_daily_quota_stops_without_switching_model(world):
    world.handler = lambda request: httpx.Response(429, text="PerDay")
    with pytest.raises(gemini.DailyQuota):
        world.run(record=True)
    assert len(world.requests) == 1
    assert not (world.path / "metrics.json").exists() and not (world.path / "recordings").exists()


def test_live_ignores_recordings(world, capsys):
    world.run(record=True)
    world.requests.clear()
    capsys.readouterr()
    world.run(live=True)
    assert len(world.requests) == 7
    assert "0 replayed from recorded API responses, 7 live" in capsys.readouterr().out


def test_record_dates_the_recordings_apart_from_the_scoring(world):
    world.run(record=True)
    meta = world.path / "recordings" / "meta.json"
    meta.write_text('{"recorded_on": "2000-01-01"}', encoding="utf-8")
    run = world.run(record=True)["run"]  # nothing new: the old date stays
    assert run["recorded_on"] == "2000-01-01" and run["scored_on"] != "2000-01-01"


def test_labels_without_split_or_provenance(world):
    labels = world.path / "labels"
    (labels / "PROVENANCE.md").unlink()
    for name in ("ie_gold.json", "qa_gold.jsonl"):
        text = (labels / name).read_text(encoding="utf-8")
        (labels / name).write_text(text.replace('"split": "dev", ', "").replace('"split": "test", ', ""),
                                   encoding="utf-8")
    report = world.run()
    assert report["human_reviewed"] == {}
    assert report["scores"]["extraction"]["all"]["n"] == 1 and report["scores"]["extraction"]["dev"]["n"] == 0


@pytest.mark.parametrize("content", [None, "{}"])
def test_bad_config_says_what_it_must_contain(world, content):
    path = world.path / "labels" / "config.json"
    path.unlink() if content is None else path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match='must contain .*"resumes"'):
        world.run()


@pytest.mark.parametrize("name", ["bad.pdf", "bad.jpg"])
def test_broken_resume_is_scored_as_misses_and_listed(world, name):
    (world.path / "resumes" / name).write_bytes(b"not a resume")
    gold = world.path / "labels" / "ie_gold.json"
    ie = json.loads(gold.read_text(encoding="utf-8"))
    ie["bad"] = {"name": "Nobody", "skills": []}
    gold.write_text(json.dumps(ie), encoding="utf-8")
    report = world.run()
    assert list(report["resumes"]["failed"]) == ["bad"]
    assert report["scores"]["extraction"]["all"]["strict"]["fields"]["name"]["fn"] == 1
    assert len(world.requests) == 7  # the broken file is never sent


def test_invalid_extraction_is_scored_as_misses_and_listed(world, monkeypatch):
    from jsonschema import ValidationError

    real = extract.extract

    def extract_one(resume_id, path, **options):
        if resume_id == "bad":
            raise ValidationError("does not match")
        return real(resume_id, path, **options)

    monkeypatch.setattr(extract, "extract", extract_one)
    (world.path / "resumes" / "bad.pdf").write_bytes((world.path / "resumes" / "jane.pdf").read_bytes())
    assert "ValidationError" in world.run()["resumes"]["failed"]["bad"]


def add_extra(world):
    extra = world.path / "labels" / "extra"
    (world.path / "more").mkdir()
    extra.mkdir()
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Jane Doe\nJava developer with a different resume")
        doc.save(world.path / "more" / "new.pdf")
        doc[0].get_pixmap().save(world.path / "more" / "pic.png")
    (extra / "config.json").write_text('{"resumes": "../../more"}', encoding="utf-8")
    (extra / "ie_gold.json").write_text(
        '{"new": {"split": "dev", "name": "Jane Doe", "skills": ["Java"]}, "pic": {"name": "J"}}', encoding="utf-8")


def test_extra_resumes_are_scored_apart_from_the_corpus(world, capsys):
    before = world.run()
    add_extra(world)
    world.requests.clear()
    after = world.run(record=True)
    assert len(world.requests) == 2  # their extractions; no question sees them
    scores = after["scores"].pop("extraction_extra")
    assert after["scores"] == before["scores"] and after["experiments"] == before["experiments"]
    assert after["resumes"] == before["resumes"]
    assert set(after["labels"]) - set(before["labels"]) == {"extra/ie_gold.json"}
    assert {kind: s["n"] for kind, s in scores.items()} == {"text_pdf": 1, "image": 1}
    assert scores["text_pdf"]["strict"]["fields"]["name"]["f1"] == 1.0
    assert scores["text_pdf"]["strict"]["fields"]["skills"]["fn"] == 1
    assert scores["image"]["strict"]["fields"]["name"]["f1"] == 0.0
    usage = after["usage"].pop("extraction_extra")
    assert usage["text_pdf"]["calls"] == usage["image"]["calls"] == 1
    assert after["usage"] == before["usage"]

    for path in (world.path / "cache").iterdir():
        path.unlink()
    world.cfg["GEMINI_API_KEY"] = ""
    capsys.readouterr()
    assert world.run()["scores"]["extraction_extra"] == scores
    assert "9 replayed from recorded API responses, 0 live" in capsys.readouterr().out


@pytest.mark.parametrize("response", [httpx.Response(429, text="PerDay"), httpx.Response(400, text="bad")])
def test_an_api_failure_on_the_extra_resumes_keeps_the_main_scores(world, capsys, response):
    whole = world.run()
    add_extra(world)
    world.handler = lambda request: response
    report = world.run(record=True)
    assert "warning: extra resumes left out" in capsys.readouterr().err
    assert report["scores"] == whole["scores"] and report["usage"] == whole["usage"]
    assert report["experiments"] == whole["experiments"] and report["labels"] == whole["labels"]


def test_an_unusable_extra_resume_is_scored_as_misses_and_listed(world, monkeypatch):
    from jsonschema import ValidationError

    add_extra(world)
    (world.path / "more" / "pic.png").write_bytes(b"not an image")
    real = extract.extract

    def extract_one(resume_id, path, **options):
        if resume_id == "new":
            raise ValidationError("does not match")
        return real(resume_id, path, **options)

    monkeypatch.setattr(extract, "extract", extract_one)
    report = world.run()
    assert set(report["resumes"]["failed"]) == {"new", "pic"} and report["resumes"]["n"] == 1
    scores = report["scores"]["extraction_extra"]
    assert [scores[kind]["strict"]["fields"]["name"]["fn"] for kind in ("text_pdf", "image")] == [1, 1]
    assert len(world.requests) == 7  # the broken file is never sent


def add_holdout(world):
    labels = world.path / "labels"
    (world.path / "later").mkdir()
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Jane Doe\nA resume nobody has seen, with a scribble")
        doc.save(world.path / "later" / "late.pdf")
    (labels / "holdout").mkdir()
    (labels / "holdout" / "config.json").write_text('{"resumes": "../../later"}', encoding="utf-8")
    (labels / "holdout" / "ie_gold.json").write_text(
        '{"late": {"split": "holdout", "name": "Jane Doe", "skills": ["Python", "SQL"]}}', encoding="utf-8")
    question = json.loads((labels / "qa_gold.jsonl").read_text(encoding="utf-8"))
    (labels / "qa_holdout.jsonl").write_text(
        json.dumps(question | {"id": "h1", "split": "holdout", "question": "Which language does Jane Doe use?"}) + "\n",
        encoding="utf-8")


def test_second_round_is_scored_before_and_after(world, capsys):
    plain = world.run()
    add_holdout(world)

    def handler(request):  # the first version misses a row of skills that the current one splits
        response = fake_api(request)
        body = json.loads(request.content)
        if "contents" in body and "inlineData" in body["contents"][0]["parts"][0]:
            current = "technologies" in json.dumps(body["generationConfig"])
            return httpx.Response(200, json=json.loads(response.text.replace(
                '[\\"Python\\"]', '[\\"Python, SQL\\"]' if current else '[\\"Python\\"]')))
        return response

    world.handler = handler
    report = world.run(record=True)
    change = report["extraction_change"]
    assert list(change) == ["main", "holdout"]
    recall = {v: change["holdout"][v]["strict"]["fields"]["skills"]["recall"] for v in ("before", "after")}
    assert recall == {"before": 0.5, "after": 1.0}
    assert change["holdout"]["after"]["usage"]["calls"] == 1
    assert all(r["holdout"]["answer_accuracy"]["value"] == 1.0 and r["tune"]["n"] == 0 for r in report["qa_new"].values())
    assert report["scores"] == plain["scores"] and report["experiments"] == plain["experiments"]

    for path in (world.path / "cache").iterdir():
        path.unlink()
    world.cfg["GEMINI_API_KEY"] = ""
    again = world.run()
    assert (again["extraction_change"], again["qa_new"]) == (change, report["qa_new"])


def test_a_failure_in_the_second_round_keeps_the_main_scores(world, capsys):
    plain = world.run()
    add_holdout(world)
    world.handler = lambda request: httpx.Response(429, text="PerDay")
    report = world.run()
    assert report["scores"] == plain["scores"] and "extraction_change" not in report and "qa_new" not in report
    assert "extraction_change and qa_new left out" in capsys.readouterr().err
