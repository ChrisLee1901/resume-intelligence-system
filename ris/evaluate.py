"""`run.py eval`: run the system on the labelled resumes and write every score to one JSON file."""
import hashlib
import json
import re
import shutil
import statistics
import sys
from datetime import date
from pathlib import Path

from PIL import Image

from ris import answer, config, docs, experiments, extract, gemini, metrics, retrieve

WORK = gemini.ROOT / ".ris" / "eval"  # its own index, so the user's is left alone

PRICING_PAGE = "https://ai.google.dev/gemini-api/docs/pricing"
CHECKED = f"paid standard tier, read on 2026-12-29 from {PRICING_PAGE} (served from aistudio.google.com/docs/pricing)"
# USD per 1M tokens: (input, output including thinking)
PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.1-flash-lite": (0.25, 1.50),
          "gemini-embedding-2": (0.20, 0.0)}

DEFINITIONS = {
    **metrics.METRICS,
    "by_file_type": "text_pdf, scanned_pdf (a PDF with any scanned page) or image. A question counts under every "
                    "file type among its source resumes; unanswerable questions have none.",
    "extraction_extra": "Extraction scores of the resumes labelled in labels/extra, by file type. They are not in the "
                        "corpus that retrieval and the questions run on, and not in any other score or count.",
    "extraction_change": "Extraction by the first version of the prompt and post-processing (before) and by the current one "
                         "(after): the resumes in labels, labels/extra and labels/holdout. The holdout was labelled "
                         "before either version had run on it.",
    "qa_new": "Shipped and read_all on questions written later, over the same resumes: labels/qa_tune.jsonl was used to "
              "choose the changes that became shipped, labels/qa_holdout.jsonl was not.",
    "quote_match": "Share of the quotes as the model wrote them, before any repair, found on the page it named "
                   "(on_claimed_page) or on any page of that resume (on_any_page), after the strict text "
                   "normalization. On scanned pages the page text is the model's own transcription.",
    "usage": "Tokens and seconds as recorded with each API response when it was made; failed attempts are not "
             "included. Embedding tokens are estimated (characters / 3) and embedding time is not recorded.",
    "latency_secs": "Model request time per resume (extraction) or per question (QA).",
}


def _try(missing: list, label: str, call):
    """Without a key, note what has no recording and go on, so that all of it gets listed."""
    try:
        return call()
    except gemini.ApiError:
        if config.load()["GEMINI_API_KEY"]:
            raise
        missing.append(label)


def _stop_if(missing: list) -> None:
    if missing:
        raise gemini.ApiError("GEMINI_API_KEY is not set and there is no recorded response for: "
                              f"{', '.join(missing)}. No scores written.")


def _kind(path: Path, pages: list[docs.Page]) -> str:
    if path.suffix.lower() != ".pdf":
        with Image.open(path) as image:
            image.load()  # a broken file must fail here, not at the API
        return "image"
    return "scanned_pdf" if any(p.scanned for p in pages) else "text_pdf"


def _found(quote: str, claimed: int, pages: list[docs.Page]) -> tuple[bool, bool]:
    needle = docs.norm(quote)
    on = [p.number for p in pages if needle and needle in docs.norm(p.text)]
    return claimed in on, bool(on)


def _rate(found: list[tuple[bool, bool]]) -> dict:
    share = lambda i: sum(f[i] for f in found) / len(found) if found else None
    return {"n": len(found), "on_claimed_page": share(0), "on_any_page": share(1)}


def _usage(groups: list[list[dict]]) -> dict:
    """groups: the generate responses of each resume or question."""
    replies = [r for g in groups for r in g]
    tokens_in = [r["usage"].get("promptTokenCount", 0) for r in replies]
    tokens_out = [r["usage"].get("candidatesTokenCount", 0) + r["usage"].get("thoughtsTokenCount", 0)
                  for r in replies]
    usd = None
    if all(r["model"] in PRICES for r in replies):
        usd = sum(i * PRICES[r["model"]][0] + o * PRICES[r["model"]][1]
                  for r, i, o in zip(replies, tokens_in, tokens_out)) / 1e6
    secs = [sum(r["secs"] for r in g) for g in groups]
    latency = {"n": len(secs), "mean": statistics.mean(secs), "median": statistics.median(secs),
               "max": max(secs), "total": sum(secs)} if secs else {"n": 0}
    return {"calls": len(replies), "input_tokens": sum(tokens_in), "output_tokens": sum(tokens_out),
            "usd": usd, "latency_secs": latency}


def _replies(start: int) -> list[dict]:
    """The generate responses used since the log was `start` long."""
    return [value for _, value, _, _ in gemini.LOG[start:] if "data" in value]


def _resume_folder(labels: Path) -> Path:
    path = labels / "config.json"
    try:
        return labels / json.loads(path.read_text(encoding="utf-8-sig"))["resumes"]
    except (OSError, ValueError, LookupError, TypeError):
        raise ValueError(f'{path} is missing or invalid: it must contain {{"resumes": "<folder of resume files, '
                         'relative to the labels folder>"}') from None


def _human_reviewed(labels: Path) -> dict:
    path = labels / "PROVENANCE.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    out = {}
    for section in re.split(r"^## ", text, flags=re.M)[1:]:
        if m := re.search(r"human_reviewed:\s*(true|false)", section):
            out[section.split()[0]] = m[1] == "true"
    return out


def _fail(failed: dict, resume_id: str, path: Path, e: Exception) -> None:
    """List a resume that is scored as all misses."""
    extract._report(resume_id, e)
    failed[resume_id] = " ".join(f"{type(e).__name__}: {e}".replace(str(path), path.name).split())[:200]


def _extra(labels: Path, failed: dict) -> dict:
    """Extraction scores and usage per file type for labels/extra, whose resumes are not in the question corpus."""
    gold_bytes = (labels / "ie_gold.json").read_bytes()
    gold, predicted, golds, calls = json.loads(gold_bytes), {}, {}, {}
    paths = dict(docs.find_resumes(_resume_folder(labels)))
    if unknown := sorted(set(gold) - set(paths)):
        raise ValueError(f"resumes labelled in {labels} not found: {', '.join(unknown)}")
    for resume_id, path in ((i, paths[i]) for i in gold):
        start = len(gemini.LOG)
        kind = "image" if path.suffix.lower() != ".pdf" else "unreadable"
        try:
            kind = _kind(path, docs.load_pages(path))
            predicted[resume_id] = extract.extract(resume_id, path, fallback=False)[0]
        except gemini.ApiError:
            raise
        except Exception as e:
            _fail(failed, resume_id, path, e)
        golds.setdefault(kind, {})[resume_id] = gold[resume_id]
        if replies := _replies(start):
            calls.setdefault(kind, []).append(replies)
    return {"scores": {kind: metrics.score_ie(part, predicted) for kind, part in golds.items()},
            "usage": {kind: _usage(part) for kind, part in calls.items()},
            "sha256": hashlib.sha256(gold_bytes).hexdigest()}


def _change(labels: Path) -> dict:
    """Extraction before and after the second round of changes, per group of resumes."""
    shutil.rmtree(extract.STORE, ignore_errors=True)  # a stored result has no reply to count
    out = {}
    for group, folder in (("main", labels), ("extra", labels / "extra"), ("holdout", labels / "holdout")):
        if not (folder / "ie_gold.json").is_file():
            continue
        gold = json.loads((folder / "ie_gold.json").read_text(encoding="utf-8"))
        paths = dict(docs.find_resumes(_resume_folder(folder)))
        out[group] = {}
        for version in ("before", "after"):
            predicted, calls = {}, []
            for resume_id in gold:
                start = len(gemini.LOG)
                try:
                    predicted[resume_id] = extract.extract(resume_id, paths[resume_id], fallback=False,
                                                           v1=version == "before")[0]
                except gemini.ApiError:
                    raise
                except Exception as e:  # scored as all misses
                    extract._report(f"{resume_id} ({version})", e)
                if replies := _replies(start):
                    calls.append(replies)
            out[group][version] = {**metrics.score_ie(gold, predicted), "usage": _usage(calls)}
    return out


def _questions(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").split("\n") if line.strip()]


def _evaluate(labels: Path) -> dict:
    folder = _resume_folder(labels)
    human_reviewed = _human_reviewed(labels)
    ie_bytes, qa_bytes = (labels / "ie_gold.json").read_bytes(), (labels / "qa_gold.jsonl").read_bytes()
    ie = json.loads(ie_bytes)
    qa = [json.loads(line) for line in qa_bytes.decode("utf-8-sig").split("\n") if line.strip()]
    resumes = docs.find_resumes(folder)
    ids = {i for i, _ in resumes}
    named = set(ie) | {s["resume_id"] for q in qa for s in q.get("sources") or []}
    if unknown := sorted(named - ids):
        raise ValueError(f"labelled resumes not in {folder}: {', '.join(unknown)}")

    # a result stored by an earlier run would hide the response that has to be replayed and recorded
    extract.STORE = WORK / "extracted"
    shutil.rmtree(extract.STORE, ignore_errors=True)

    missing, items, predicted, kinds, quotes, extraction_calls = [], [], {}, {}, [], []
    failed = {}
    for resume_id, path in resumes:
        start = len(gemini.LOG)
        kinds[resume_id] = "image" if path.suffix.lower() != ".pdf" else "unreadable"
        try:
            kinds[resume_id] = _kind(path, docs.load_pages(path))
            result = _try(missing, f"extraction of {resume_id}",
                          lambda: extract.extract(resume_id, path, fallback=False))
        except gemini.ApiError:
            raise
        except Exception as e:
            _fail(failed, resume_id, path, e)
            result = None
        replies = _replies(start)
        if replies:
            extraction_calls.append(replies)
        if not result:
            continue
        data, pages = result
        predicted[resume_id] = data
        items.append((data | {"resume_id": resume_id}, pages))
        for reply in replies:
            quotes += [_found(item["quote"], item["page"], pages) for value in reply["data"].values()
                       if isinstance(value, list) for item in value if isinstance(item, dict) and "quote" in item]
    _stop_if(missing)
    if not items:
        raise ValueError(f"no resume in {folder} could be read")
    index = WORK / "index"
    _try(missing, "embeddings of the resume passages", lambda: retrieve.build_index(items, index, strict=True))
    _stop_if(missing)

    pages_of = {data["resume_id"]: pages for data, pages in items}
    raw, results, failed_questions = [], {}, []

    def ask_all(name: str, options: dict, questions: list[dict] = qa) -> dict:
        got, calls = {"answers": {}, "ranked": {}, "sent": {}}, []
        for q in questions:
            def ask():
                sent = []
                line = answer.answer({"id": q["id"], "question": q["question"]}, index, **options, fallback=False,
                                     strict=True, sent=sent, quotes=raw if name == "shipped" else None)
                order = retrieve.rank(answer.query_of(q["question"]), index, hybrid=options["hybrid"], strict=True)
                return line, [(c.resume_id, c.page) for c in order], sent

            start, label = len(gemini.LOG), f"question {q['id']} ({name})"
            try:
                result = ask() if name in (experiments.REPEAT, "new") else _try(missing, label, ask)
            except gemini.DailyQuota:
                raise
            except gemini.ApiError as e:  # go on, so that one run fills the cache with everything else
                if name in (experiments.REPEAT, "new"):
                    raise
                print(f"error: {label}: {e}", file=sys.stderr)
                failed_questions.append(label)
                continue
            if result:
                got["answers"][q["id"]], got["ranked"][q["id"]], got["sent"][q["id"]] = result
                calls.append(_replies(start))
        return got | {"calls": calls}

    results["shipped"] = ask_all("shipped", experiments.CONFIGS["shipped"])
    _stop_if(missing)
    if failed_questions:
        raise gemini.ApiError(f"no answer for: {', '.join(failed_questions)}. No scores written; "
                              "the responses received are cached, so run the same command again.")

    extra, extra_failed, start = None, {}, len(gemini.LOG)
    if (labels / "extra").is_dir():
        try:
            extra = _extra(labels / "extra", extra_failed)
        except gemini.ApiError as e:  # DailyQuota too: they must not cost the main scores
            extra_failed = {}
            del gemini.LOG[start:]
            print(f"warning: extra resumes left out, the other scores are complete: {e}", file=sys.stderr)

    second, start = {}, len(gemini.LOG)
    try:  # what the second round of changes did; as above, it must not cost the main scores
        if (labels / "holdout").is_dir():
            second["extraction_change"] = _change(labels)
        if new := [q for name in ("qa_tune", "qa_holdout") if (labels / f"{name}.jsonl").is_file()
                   for q in _questions(labels / f"{name}.jsonl")]:
            people = {i: d.get("name") or i for i, d in predicted.items()}
            second["qa_new"] = {}
            for name in ("shipped", "read_all"):
                second["qa_new"][name] = {}
                for split in ("tune", "holdout"):
                    part = [q for q in new if q["split"] == split]
                    got = ask_all("new", experiments.CONFIGS[name], part)
                    second["qa_new"][name][split] = {**metrics.score_qa(part, got["answers"], people),
                                                     "usage": _usage(got["calls"])}
    except gemini.ApiError as e:
        second = {}
        del gemini.LOG[start:]
        print(f"warning: extraction_change and qa_new left out, the other scores are complete: {e}", file=sys.stderr)

    # the experiments are a bonus: an API problem in them must not cost the scores of the system itself
    start, problem = len(gemini.LOG), None
    try:
        for name, options in experiments.CONFIGS.items():
            if name not in ("shipped", experiments.REPEAT):
                results[name] = ask_all(name, options)
        if missing or failed_questions:
            problem = f"no answer for: {', '.join(missing + failed_questions)}"
    except gemini.ApiError as e:
        problem = e
    if problem:
        del gemini.LOG[start:]  # incomplete experiments are neither scored nor recorded
        results = {"shipped": results["shipped"]}
        print(f"warning: experiments left out, the other scores are complete: {problem}", file=sys.stderr)
    elif options := experiments.CONFIGS.get(experiments.REPEAT):
        start = len(gemini.LOG)
        try:
            results[experiments.REPEAT] = ask_all(experiments.REPEAT, options)
        except gemini.ApiError as e:  # DailyQuota too: the other results are complete
            del gemini.LOG[start:]  # half a repeat is neither scored nor recorded
            print(f"warning: {experiments.REPEAT} left out, so no variance is reported: {e}", file=sys.stderr)
    results = {name: results[name] for name in experiments.CONFIGS if name in results}  # report order
    answers, ranked, qa_calls = (results["shipped"][k] for k in ("answers", "ranked", "calls"))
    for got in results.values():
        got["usage"] = _usage(got.pop("calls"))

    names = {i: d.get("name") or i for i, d in predicted.items()}
    splits = ("dev", "test")
    file_types = sorted(set(kinds.values()))

    def parts(score, of_split, of_kind):
        return {"all": score(of_split(None)), **{s: score(of_split(s)) for s in splits},
                "by_file_type": {k: score(of_kind(k)) for k in file_types}}

    ie_parts = parts(lambda gold: metrics.score_ie(gold, predicted),
                     lambda s: {i: g for i, g in ie.items() if s in (None, g.get("split"))},
                     lambda k: {i: g for i, g in ie.items() if kinds[i] == k})
    of_split = lambda s: [q for q in qa if s in (None, q.get("split"))]
    of_kind = lambda k: [q for q in qa if any(kinds[s["resume_id"]] == k for s in q.get("sources") or [])]
    qa_parts = parts(lambda gold: metrics.score_qa(gold, answers, names), of_split, of_kind)
    for part in [qa_parts["dev"], qa_parts["test"], *qa_parts["by_file_type"].values()]:
        del part["per_question"]  # already listed under "all"

    embedded = {name: text for name, _, _, text in gemini.LOG if text is not None}
    embed_tokens = sum(map(gemini._estimate, embedded.values()))
    embed_model = config.load()["RIS_EMBED_MODEL"]
    replies = [r for g in [*extraction_calls, *qa_calls] for r in g]
    return {
        "scores": {
            "extraction": ie_parts,
            **({"extraction_extra": extra["scores"]} if extra else {}),
            "retrieval": parts(lambda gold: metrics.score_retrieval(gold, ranked), of_split, of_kind),
            "qa": qa_parts,
            "quote_match": {"extraction": _rate(quotes),
                            "qa": _rate([_found(quote, page, pages_of[i]) for i, page, quote in raw])},
        },
        **({} if problem else {"experiments": experiments.report(qa, results, names)}),
        **second,
        "retrieval_facts": experiments.retrieval_facts(qa, index, results["shipped"]["sent"]),
        "definitions": DEFINITIONS,
        "usage": {
            "extraction": _usage(extraction_calls),
            **({"extraction_extra": extra["usage"]} if extra else {}),
            "qa": _usage(qa_calls),
            "embedding": {"texts": len(embedded), "estimated_tokens": embed_tokens,
                          "usd": embed_tokens * PRICES[embed_model][0] / 1e6 if embed_model in PRICES else None},
        },
        "prices_usd_per_million_tokens": {
            model: {"input": i, "output": o, "source": CHECKED} for model, (i, o) in PRICES.items()},
        "models": {"generate": sorted({r["model"] for r in replies}), "embed": embed_model},
        "labels": {"ie_gold.json": hashlib.sha256(ie_bytes).hexdigest(),
                   "qa_gold.jsonl": hashlib.sha256(qa_bytes).hexdigest(),
                   **({"extra/ie_gold.json": extra["sha256"]} if extra else {})},
        "human_reviewed": human_reviewed,
        "resumes": {"n": len(resumes), "file_types": {k: list(kinds.values()).count(k) for k in file_types},
                    "failed": failed | extra_failed},
    }


def run(labels: Path, output: Path, *, live: bool = False, record: bool = False) -> None:
    """Write `output` only if everything was scored. record=True copies every response used to recordings/."""
    gemini.LIVE, gemini.LOG = live, []
    try:
        report = _evaluate(labels)
        sources = {}
        for name, value, source, _ in gemini.LOG:
            sources.setdefault(name, ("embed" if "embedding" in value else "generate", source))
        counts = {kind: {s: list(sources.values()).count((kind, s)) for s in ("recordings", "cache", "live")}
                  for kind in ("generate", "embed")}
        made = sum(c["live"] for c in counts.values())
        today = date.today().isoformat()
        meta = gemini.RECORDINGS / "meta.json"
        if record:
            new = any(source != "recordings" for _, source in sources.values())
            gemini.record()
            if new or not meta.is_file():
                extract._write(meta, {"recorded_on": today})
        recorded_on = json.loads(meta.read_text(encoding="utf-8"))["recorded_on"] if meta.is_file() else None
        report["run"] = {"scored_on": today, "recorded_on": recorded_on, "responses": counts}
        output.parent.mkdir(parents=True, exist_ok=True)
        extract._write(output, report)
    finally:
        gemini.LIVE, gemini.LOG = False, None
    print(f"{len(sources) - made} replayed from recorded API responses, {made} live")
    print(f"scores written to {output}")
