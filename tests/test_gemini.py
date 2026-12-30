import json

import httpx
import pytest

from ris import config, gemini

SCHEMA = {"type": "object", "properties": {"a": {"type": "integer"}}, "required": ["a"]}
KEY = "sekret-key"


def ok(data={"a": 1}):
    text = data if isinstance(data, str) else json.dumps(data)
    return httpx.Response(200, json={
        "candidates": [{"content": {"parts": [{"text": "hmm", "thought": True}, {"text": text}]}}],
        "usageMetadata": {"promptTokenCount": 10}})


def error(status, body=""):
    return httpx.Response(status, json={"error": {"message": body}})


@pytest.fixture
def api(tmp_path, monkeypatch):
    """Fake network, clock, config and cache directories."""
    class Api:
        cfg = {"GEMINI_API_KEY": KEY, **config.DEFAULTS}
        replies, requests, now = [], [], 0.0

        def handle(self, request):
            self.requests.append(request)
            reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
            if isinstance(reply, Exception):
                raise reply
            return reply(request) if callable(reply) else reply

        def sleep(self, secs):
            self.now += secs

    api = Api()
    api.replies, api.requests = [ok()], []
    monkeypatch.setattr(config, "load", lambda: dict(api.cfg))
    monkeypatch.setattr(gemini, "_client", httpx.Client(transport=httpx.MockTransport(api.handle)))
    monkeypatch.setattr(gemini, "_clock", lambda: api.now)
    monkeypatch.setattr(gemini, "_sleep", api.sleep)
    monkeypatch.setattr(gemini, "_windows", {})
    monkeypatch.setattr(gemini, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(gemini, "RECORDINGS", tmp_path / "recordings")
    return api


def test_request_shape_and_result(api, tmp_path):
    pdf = tmp_path / "cv.pdf"
    pdf.write_bytes(b"%PDF")
    result = gemini.generate("hi", SCHEMA, files=[pdf])
    assert result["data"] == {"a": 1} and result["cached"] is False
    assert result["model"] == config.DEFAULTS["RIS_MODEL"] and result["usage"]["promptTokenCount"] == 10
    request = api.requests[0]
    assert request.headers["x-goog-api-key"] == KEY and KEY not in str(request.url)
    body = json.loads(request.content)
    assert body["generationConfig"] == {"responseFormat": {"text": {"mimeType": "APPLICATION_JSON", "schema": SCHEMA}}}
    assert body["contents"][0]["parts"][0]["inlineData"]["mimeType"] == "application/pdf"
    assert body["contents"][0]["parts"][1] == {"text": "hi"}


@pytest.mark.parametrize("failure", [error(503), error(429), error(500), httpx.ReadTimeout("slow")])
def test_retries_then_succeeds(api, failure):
    api.replies = [failure, failure, ok()]
    assert gemini.generate("hi", SCHEMA)["data"] == {"a": 1}
    assert len(api.requests) == 3 and api.now > 0


@pytest.mark.parametrize("failure", [error(503), httpx.ConnectError("down")])
def test_gives_up_after_five_retries(api, failure):
    api.replies = [failure]
    with pytest.raises(gemini.ApiError):
        gemini.generate("hi", SCHEMA)
    assert len(api.requests) == 6


def test_retry_delay_is_honoured(api):
    api.replies = [httpx.Response(429, json={"error": {"details": [{"retryDelay": "40s"}]}}), ok()]
    gemini.generate("hi", SCHEMA)
    assert api.now >= 40


def test_daily_quota_is_not_retried(api):
    api.replies = [httpx.Response(429, json={"error": {"details": [
        {"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel"}]}, {"retryDelay": "1s"}]}})]
    with pytest.raises(gemini.DailyQuota):
        gemini.generate("hi", SCHEMA)
    assert len(api.requests) == 1


@pytest.mark.parametrize("status, body", [(400, "API_KEY_INVALID"), (401, ""), (403, "")])
def test_bad_key(api, status, body):
    api.replies = [error(status, f"{body} {KEY}")]
    with pytest.raises(gemini.ApiError, match=r"\.env") as caught:
        gemini.generate("hi", SCHEMA)
    assert KEY not in str(caught.value) and len(api.requests) == 1


def test_other_400_is_not_retried_or_leaked(api):
    api.replies = [error(400, f"bad field {KEY}")]
    with pytest.raises(gemini.ApiError, match="bad field") as caught:
        gemini.generate("hi", SCHEMA)
    assert KEY not in str(caught.value) and len(api.requests) == 1


def test_missing_key(api):
    api.cfg["GEMINI_API_KEY"] = ""
    with pytest.raises(gemini.ApiError, match=r"\.env"):
        gemini.generate("hi", SCHEMA)
    assert not api.requests


@pytest.mark.parametrize("bad", [
    ok("{not json"), ok({"a": "x"}), httpx.Response(200, json={}), httpx.Response(200, text="<html>"),
    httpx.Response(200, json={"candidates": [{"finishReason": "SAFETY"}]}),
])
def test_invalid_response_is_retried_and_not_cached(api, bad):
    api.replies = [bad]
    with pytest.raises(gemini.ApiError):
        gemini.generate("hi", SCHEMA)
    assert len(api.requests) == 3 and not list(gemini.CACHE.glob("*"))


def test_cache(api, tmp_path):
    pdf = tmp_path / "cv.pdf"
    pdf.write_bytes(b"one")
    gemini.generate("hi", SCHEMA, files=[pdf])
    api.cfg.update(RIS_RPM=1, RIS_TPM=5)
    copy = tmp_path / "other.pdf"
    copy.write_bytes(b"one")
    assert gemini.generate("hi", SCHEMA, files=[copy])["cached"] is True
    assert len(api.requests) == 1
    gemini.generate("hi", SCHEMA, files=[pdf], run=1)
    pdf.write_bytes(b"two")
    gemini.generate("hi", SCHEMA, files=[pdf])
    gemini.generate("hi", SCHEMA, files=[pdf], model="other")
    assert len(api.requests) == 4


def test_recordings_first_and_live_bypasses(api, monkeypatch):
    gemini.generate("hi", SCHEMA)
    [cached] = gemini.CACHE.iterdir()
    gemini.RECORDINGS.mkdir()
    record = json.loads(cached.read_text(encoding="utf-8")) | {"data": {"a": 2}}
    (gemini.RECORDINGS / cached.name).write_text(json.dumps(record), encoding="utf-8")
    assert gemini.generate("hi", SCHEMA)["data"] == {"a": 2}
    monkeypatch.setattr(gemini, "LIVE", True)
    assert gemini.generate("hi", SCHEMA)["data"] == {"a": 1}
    assert len(api.requests) == 2


def test_rpm_window(api):
    api.cfg["RIS_RPM"] = 2
    for run in range(3):
        gemini.generate("hi", SCHEMA, run=run)
    assert api.now == 60


def test_tpm_window_and_oversized_request(api):
    api.cfg["RIS_TPM"] = 15  # each reply reports 10 prompt tokens
    gemini.generate("x" * 4000, SCHEMA)  # over the limit on its own: must not hang
    assert api.now == 0
    gemini.generate("hi", SCHEMA)
    assert api.now == 60


def embeddings(request):
    return httpx.Response(200, json={"embeddings": [
        {"values": [float(len(r["content"]["parts"][0]["text"]))] * 768}
        for r in json.loads(request.content)["requests"]]})


def test_embed_batches_caches_and_limits(api):
    api.replies = [embeddings]
    texts = [str(i) * (i % 3 + 1) for i in range(150)]
    vectors = gemini.embed(texts)
    assert [v[0] for v in vectors] == [float(len(t)) for t in texts] and len(vectors[0]) == 768
    assert len(api.requests) == 2
    first = json.loads(api.requests[0].content)["requests"][0]
    assert first["embedContentConfig"] == {"outputDimensionality": 768}
    assert first["model"] == "models/gemini-embedding-2"
    assert gemini.embed(texts) == vectors and len(api.requests) == 2
    assert gemini.embed([]) == []


def test_embed_tpm_has_its_own_window(api):
    api.cfg.update(RIS_EMBED_TPM=100, RIS_RPM=1)
    gemini.generate("hi", SCHEMA)
    api.replies = [embeddings]
    gemini.embed(["a" * 240])  # 80 estimated tokens
    assert api.now == 0
    gemini.embed(["b" * 240])
    assert api.now == 60


def test_embed_wrong_count_is_not_cached(api):
    api.replies = [httpx.Response(200, json={"embeddings": []})]
    with pytest.raises(gemini.ApiError):
        gemini.embed(["a"])
    assert len(api.requests) == 3 and not list(gemini.CACHE.glob("*"))


@pytest.mark.parametrize("name", ["RIS_RPM", "RIS_TPM", "RIS_EMBED_TPM", "RIS_MAX_CONTEXT_TOKENS"])
@pytest.mark.parametrize("value", ["0", "-1"])
def test_numbers_must_be_positive(tmp_path, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        config.load(tmp_path / ".env")


def test_env_values_are_stripped(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", ' "abc"\r')
    assert config.load(tmp_path / ".env")["GEMINI_API_KEY"] == "abc"


def test_lone_surrogate_is_replaced(api):
    assert gemini.generate("a\ud800", SCHEMA)["data"] == {"a": 1}
    api.replies = [embeddings]
    vectors = gemini.embed(["\udfff", "xx"])
    assert [v[0] for v in vectors] == [1.0, 2.0]


def test_long_retry_delay_fails_fast(api):
    api.replies = [httpx.Response(429, json={"error": {"details": [{"retryDelay": "121s"}]}})]
    with pytest.raises(gemini.ApiError, match="121"):
        gemini.generate("hi", SCHEMA)
    assert len(api.requests) == 1 and api.now == 0


def test_403_shows_google_message(api):
    api.replies = [error(403, f"region not supported {KEY}")]
    with pytest.raises(gemini.ApiError, match="region not supported") as caught:
        gemini.generate("hi", SCHEMA)
    assert KEY not in str(caught.value)


def test_give_up_names_path_and_finish_reason(api):
    api.replies = [httpx.Response(200, json={"candidates": [
        {"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": '{"a": "x"}'}]}}]})]
    with pytest.raises(gemini.ApiError, match=r"at \$\.a, finishReason MAX_TOKENS"):
        gemini.generate("hi", SCHEMA)


def test_decoding_error_is_retried(api):
    api.replies = [httpx.DecodingError("bad gzip"), ok()]
    assert gemini.generate("hi", SCHEMA)["data"] == {"a": 1}
    assert len(api.requests) == 2


def test_resolution_is_sent_and_part_of_the_cache_key(api, tmp_path):
    image = tmp_path / "a.png"
    image.write_bytes(b"x")
    api.replies = [ok(), ok()]
    gemini.generate("hi", SCHEMA, files=[image])
    gemini.generate("hi", SCHEMA, files=[image], resolution="HIGH")
    first, second = (json.loads(r.content)["contents"][0]["parts"][0] for r in api.requests)
    assert "mediaResolution" not in first and second["mediaResolution"] == {"level": "MEDIA_RESOLUTION_HIGH"}
