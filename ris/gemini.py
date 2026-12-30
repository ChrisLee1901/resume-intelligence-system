"""Gemini REST client: cache, rate limit, retries, schema check."""
import base64
import copy
import hashlib
import json
import os
import random
import re
import tempfile
import time
from collections import deque
from pathlib import Path

import httpx
import jsonschema

from ris import config

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".ris" / "cache"
RECORDINGS = ROOT / "recordings"  # committed replies for the fake dataset, written only by record()
LIVE = False  # True: ignore both caches when reading
# A list while eval runs: (cache name, response, "recordings" | "cache" | "live", embedded text or None)
LOG = None

BASE = "https://generativelanguage.googleapis.com/v1beta/models"
MIME = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
DIMENSIONS = 768
RETRY_STATUS = {429, 500, 502, 503, 504}

_client = httpx.Client(timeout=60)
_clock = time.monotonic
_sleep = time.sleep
_windows = {}  # "generate" / "embed" -> deque of [time, tokens] sent in the last 60 s


def _clean(text):
    """Replace lone surrogates, which cannot be sent as UTF-8."""
    return text.encode("utf-8", "replace").decode()


class ApiError(RuntimeError):
    pass


class DailyQuota(ApiError):
    pass


def _reserve(kind, tokens, rpm, tpm):
    window = _windows.setdefault(kind, deque())
    while True:
        now = _clock()
        while window and now - window[0][0] >= 60:
            window.popleft()
        # An empty window always passes, so one request larger than the limit cannot wait forever.
        if not window or (len(window) < rpm and sum(n for _, n in window) + tokens <= tpm):
            window.append([now, tokens])
            return window[-1]
        _sleep(window[0][0] + 60 - now)


def _post(url, body, kind, tokens, cfg, tpm):
    """Return (response, seconds, window entry) for a 200; retry transient failures 5 times."""
    key = cfg["GEMINI_API_KEY"]
    if not key:
        raise ApiError("GEMINI_API_KEY is not set: add it to .env (see .env.example)")
    for attempt in range(6):
        entry = _reserve(kind, tokens, cfg["RIS_RPM"], tpm)
        start = _clock()
        delay = 0
        try:
            r = _client.post(url, headers={"x-goog-api-key": key}, json=body)
        except httpx.RequestError as e:  # transport, timeout, decoding
            problem = type(e).__name__
        else:
            if r.status_code == 200:
                return r, _clock() - start, entry
            problem = f"HTTP {r.status_code}: {r.text.replace(key, '***')[:300]}"
            if r.status_code == 429 and "PerDay" in r.text:
                raise DailyQuota(f"daily quota used up ({problem})")
            if r.status_code in (401, 403) or (r.status_code == 400 and "API_KEY_INVALID" in r.text):
                hint = f"HTTP {r.status_code}: the API key was rejected, check GEMINI_API_KEY in .env"
                if r.status_code == 403:  # may also be a permission or region problem
                    hint += " (" + " ".join(problem.split()) + ")"
                raise ApiError(hint)
            if r.status_code not in RETRY_STATUS:
                raise ApiError(" ".join(problem.split()))
            if asked := re.search(r'"retryDelay":\s*"([\d.]+)s"', r.text):
                delay = float(asked[1])
                if delay > 120:
                    raise ApiError(f"server asks to wait {delay:.0f} s, try again later (HTTP {r.status_code})")
        if attempt < 5:
            _sleep(max(delay, 2 ** attempt * random.uniform(0.5, 1.5)))
    raise ApiError(" ".join(f"gave up after 5 retries: {problem}".split()))


def _cache_name(request):
    # No sort_keys: property order in a schema changes what the model writes.
    return hashlib.sha256(json.dumps(request).encode()).hexdigest() + ".json"


def _log(name, value, source, text=None):
    if LOG is not None:
        LOG.append((name, copy.deepcopy(value), source, text))  # callers edit what they get


def _read(name, text=None):
    if LIVE:  # only what this eval run has already fetched, so that equal requests get equal replies
        for logged, value, source, _ in LOG or []:
            if logged == name:
                _log(name, value, source, text)
                return copy.deepcopy(value)
        return None
    for folder, source in ((RECORDINGS, "recordings"), (CACHE, "cache")):
        try:
            value = json.loads((folder / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        _log(name, value, source, text)
        return value
    return None


def _write(name, value, folder=None):
    folder = folder or CACHE
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=folder, suffix=".tmp", delete=False) as f:
        json.dump(value, f)
    os.replace(f.name, folder / name)


def record() -> None:
    """Copy every response in LOG into recordings/."""
    key = config.load()["GEMINI_API_KEY"]
    for name, value, _, _ in LOG:
        if key and key in json.dumps(value):
            raise ApiError("a response contains the API key, not recorded")
        _write(name, value, RECORDINGS)


def _request(prompt, schema, files, model, run, resolution=None):
    """Return (generationConfig, inline file parts, cache file name)."""
    generation = {"responseFormat": {"text": {"mimeType": "APPLICATION_JSON", "schema": schema}}}
    parts, hashes = [], []
    for path in map(Path, files):
        data, mime = path.read_bytes(), MIME[path.suffix.lower()]
        part = {"inlineData": {"mimeType": mime, "data": base64.b64encode(data).decode()}}
        hashes.append([mime, hashlib.sha256(data).hexdigest()])
        if resolution:
            part["mediaResolution"] = {"level": f"MEDIA_RESOLUTION_{resolution}"}
            hashes[-1].append(resolution)
        parts.append(part)
    name = _cache_name({"model": model, "prompt": _clean(prompt), "generationConfig": generation,
                        "files": hashes, "run": run})
    return generation, parts, name


def recorded(prompt: str, schema: dict, *, files: list[Path] = (), model: str, run: int = 0,
             resolution: str | None = None) -> bool:
    """Whether generate() would answer this request from recordings/."""
    return not LIVE and (RECORDINGS / _request(prompt, schema, files, model, run, resolution)[2]).is_file()


def generate(prompt: str, schema: dict, *, files: list[Path] = (), model: str | None = None,
             run: int = 0, resolution: str | None = None) -> dict:
    """Return {"data", "usage", "secs", "model", "cached"}; data matches schema."""
    prompt = _clean(prompt)
    cfg = config.load()
    model = model or cfg["RIS_MODEL"]
    generation, parts, name = _request(prompt, schema, files, model, run, resolution)
    if hit := _read(name):
        return hit | {"cached": True}
    body = {"contents": [{"role": "user", "parts": [*parts, {"text": prompt}]}], "generationConfig": generation}
    # Rough guess, replaced by the real count from the reply.
    tokens = (len(prompt) + len(json.dumps(schema))) // 4 + 1000 * len(parts)
    for _ in range(3):
        r, secs, entry = _post(f"{BASE}/{model}:generateContent", body, "generate", tokens, cfg, cfg["RIS_TPM"])
        reply = None
        try:
            reply = r.json()
            usage = reply.get("usageMetadata", {})
            entry[1] = usage.get("promptTokenCount", tokens)
            answer = reply["candidates"][0]["content"]["parts"]
            data = json.loads("".join(p.get("text", "") for p in answer if not p.get("thought")))
            jsonschema.validate(data, schema)
        except (ValueError, LookupError, TypeError, AttributeError, jsonschema.ValidationError) as e:
            problem = type(e).__name__
            if isinstance(e, jsonschema.ValidationError):
                problem += f" at {e.json_path}"
            try:
                problem += f", finishReason {reply['candidates'][0]['finishReason']}"
            except (LookupError, TypeError):
                pass
            continue
        result = {"data": data, "usage": usage, "secs": secs, "model": model}
        _write(name, result)
        _log(name, result, "live")
        return result | {"cached": False}
    raise ApiError(f"{model} gave no valid JSON in 3 tries ({problem})")


def _estimate(text):
    return len(text) // 3 + 1


def embed(texts: list[str]) -> list[list[float]]:
    """One 768-number vector per text, cached per text."""
    texts = [_clean(t) for t in texts]
    cfg = config.load()
    model = cfg["RIS_EMBED_MODEL"]
    names = {t: _cache_name({"model": model, "dimensions": DIMENSIONS, "text": t}) for t in texts}
    vectors = {t: hit["embedding"] for t, name in names.items() if (hit := _read(name, t))}
    batches, size = [], 0
    for text in (t for t in names if t not in vectors):
        # A batch holds at most 100 texts (API limit) and fits the token window.
        if not batches or len(batches[-1]) == 100 or size + _estimate(text) > cfg["RIS_EMBED_TPM"]:
            batches.append([])
            size = 0
        batches[-1].append(text)
        size += _estimate(text)
    for batch in batches:
        body = {"requests": [{"model": f"models/{model}", "content": {"parts": [{"text": t}]},
                              "embedContentConfig": {"outputDimensionality": DIMENSIONS}} for t in batch]}
        for _ in range(3):
            r = _post(f"{BASE}/{model}:batchEmbedContents", body, "embed", sum(map(_estimate, batch)),
                      cfg, cfg["RIS_EMBED_TPM"])[0]
            try:
                got = [e["values"] for e in r.json()["embeddings"]]
            except (ValueError, LookupError, TypeError):
                continue
            if len(got) == len(batch) and all(len(v) == DIMENSIONS for v in got):
                break
        else:
            raise ApiError(f"{model} gave no valid embeddings in 3 tries")
        for text, vector in zip(batch, got):
            vectors[text] = vector
            _write(names[text], {"embedding": vector})
            _log(names[text], {"embedding": vector}, "live", text)
    return [vectors[t] for t in texts]
