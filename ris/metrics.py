"""Scores for extraction, retrieval and QA. Pure functions: no I/O, deterministic."""
import json
import random
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

from ris.docs import norm

SCALARS = ("name", "email", "phone")
LISTS = {"education": ("institution", "degree", "start_date", "end_date"),
         "experience": ("company", "title", "start_date", "end_date", "description"),
         "projects": ("name", "description"),
         "certifications": ("name", "issuer", "date")}
FIELDS = (*SCALARS, "skills", *(f"{section}.{f}" for section, fs in LISTS.items() for f in fs))
EXACT = ("email", "phone", "date")  # suffixes of fields that relaxed matching leaves strict
KS = (1, 3, 5, 10)
RESAMPLES, SEED = 1000, 0

METRICS = {
    "precision": "Share of predicted field values that match a label value.",
    "recall": "Share of label field values that were predicted.",
    "f1": "Harmonic mean of precision and recall.",
    "micro": "Precision, recall and F1 over the counts of all fields pooled together.",
    "macro": "Unweighted mean of the per-field precision, recall and F1, over fields that have any value.",
    "strict": "Values are equal after Unicode NFKC, case, whitespace, dash, soft-hyphen and curly-quote "
              "normalization, with bullet characters counting as spaces; in "
              "education degree the separators ' · ', ' in ', ',' and ' - ' are equivalent. List entries are "
              "paired by their number of equal fields, in any order; a missing value on both sides scores nothing.",
    "relaxed": "As strict, but text values also match at character similarity 0.8 or more; "
               "dates, email and phone stay strict.",
    "recall@k": "Share of a question's source (resume, page) pairs among the first k distinct pairs retrieved, "
                "averaged over answerable questions; list questions are reported separately.",
    "mrr@10": "1 / rank of the first source (resume, page) among the top 10 distinct pairs, 0 if none, averaged.",
    "answer_accuracy": "Share of answerable non-list questions whose answer contains a string from every "
                       "accept group and no reject string (case-insensitive); a refusal counts as wrong. Other people "
                       "mentioned or cited do not by themselves fail it: a correct comparison may name the loser, and on job "
                       "questions that list candidates extra named people are not penalised.",
    "list_precision": "Share of predicted resumes that are expected candidates, averaged over list questions; "
                      "predicted = resumes cited plus those whose full candidate name is in the answer (ignoring "
                      "case, diacritics and hyphens); 0 if the answer contains a reject string.",
    "list_recall": "Share of expected candidates that are predicted, averaged over list questions.",
    "list_f1": "F1 of list precision and recall per question, then averaged.",
    "citation_precision": "Share of cited (resume, page) pairs that are labelled sources, averaged over "
                          "answerable questions; 0 when the answer cites nothing. Page-level: it does not check "
                          "that the quote supports the answer.",
    "citation_recall": "Counted per person: share of source resumes with at least one of their listed pages "
                       "cited, averaged over answerable questions.",
    "correct_refusal": "Share of unanswerable questions the system declined to answer.",
    "false_refusal": "Share of answerable questions the system declined to answer.",
    "ci": f"95% percentile bootstrap, {RESAMPLES} resamples with a fixed seed, over resumes (extraction) "
          "or questions (retrieval, QA).",
    "n": "Extraction: label values (per field and micro), fields (macro) or resumes. Otherwise questions.",
}


def _norm(value, *, degree: bool = False) -> str | None:
    text = norm(str(value)) if value is not None else ""
    if degree:  # "BSc · Statistics" as printed is "BSc in Statistics" as read
        text = re.sub(r" · | in | - | ?, ?", ", ", text)
    text = re.sub(r" ?- ?", "-", text)
    return text or None


def _same(field: str, gold: str | None, pred: str | None, relaxed: bool) -> bool:
    if gold is None or pred is None:
        return False
    if gold == pred:
        return True
    return relaxed and not field.endswith(EXACT) and SequenceMatcher(None, gold, pred).ratio() >= 0.8


def _entries(data: dict, section: str) -> list[dict]:
    """Normalized entries in a canonical order, so that input order cannot change a score."""
    items = data.get(section) or []
    if section == "skills":
        entries = [{"skills": _norm(s)} for s in items]
    else:
        entries = [{f"{section}.{f}": _norm(e.get(f), degree=f == "degree") for f in LISTS[section]} for e in items]
    return sorted(entries, key=lambda e: json.dumps(e, sort_keys=True))


def _counts(gold: dict, pred: dict, relaxed: bool) -> Counter:
    """(field, 'tp'|'fp'|'fn') counts for one resume."""
    pairs = [({f: _norm(gold.get(f)) for f in SCALARS}, {f: _norm(pred.get(f)) for f in SCALARS})]
    for section in ("skills", *LISTS):
        g, p = _entries(gold, section), _entries(pred, section)
        # shortcut: greedy pairing, not an optimal assignment; switch if entries become hard to tell apart
        scored = sorted((-sum(_same(f, x[f], y[f], relaxed) for f in x),
                         -sum(x[f] == y[f] is not None for f in x), i, j)
                        for i, x in enumerate(g) for j, y in enumerate(p))
        used_g, used_p = set(), set()
        for score, _, i, j in scored:
            if score and i not in used_g and j not in used_p:
                used_g.add(i)
                used_p.add(j)
                pairs.append((g[i], p[j]))
        pairs += [(x, {}) for i, x in enumerate(g) if i not in used_g]
        pairs += [({}, y) for j, y in enumerate(p) if j not in used_p]
    counts = Counter()
    for x, y in pairs:
        for field in x.keys() | y.keys():
            a, b = x.get(field), y.get(field)
            if _same(field, a, b, relaxed):
                counts[field, "tp"] += 1
            else:
                counts[field, "fp"] += b is not None
                counts[field, "fn"] += a is not None
    return counts


def _prf(tp: int, fp: int, fn: int) -> dict:
    some = tp + fp + fn > 0
    return {"precision": (tp / (tp + fp) if tp + fp else 0.0) if some else None,
            "recall": (tp / (tp + fn) if tp + fn else 0.0) if some else None,
            "f1": 2 * tp / (2 * tp + fp + fn) if some else None,
            "tp": tp, "fp": fp, "fn": fn, "n": tp + fn}


def _summary(rows: list[Counter]) -> dict:
    total = Counter()
    for row in rows:
        total.update(row)
    fields = {f: _prf(total[f, "tp"], total[f, "fp"], total[f, "fn"]) for f in FIELDS}
    micro = _prf(*(sum(v[k] for v in fields.values()) for k in ("tp", "fp", "fn")))
    used = [v for v in fields.values() if v["f1"] is not None]
    macro = {k: sum(v[k] for v in used) / len(used) if used else None for k in ("precision", "recall", "f1")}
    return {"fields": fields, "micro": micro, "macro": {**macro, "n": len(used)}}


def _ci(units: list, stat) -> list[float] | None:
    """95% percentile bootstrap of stat over units."""
    if not units:
        return None
    rng = random.Random(SEED)
    values = (stat(rng.choices(units, k=len(units))) for _ in range(RESAMPLES))
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    return [values[int(0.025 * (len(values) - 1))], values[round(0.975 * (len(values) - 1))]]


def _mean(values: list) -> dict:
    stat = lambda xs: sum(xs) / len(xs)
    return {"value": stat(values) if values else None, "n": len(values), "ci": _ci(values, stat)}


def score_ie(gold: dict, pred: dict) -> dict:
    """gold, pred: {resume_id: resume}. A resume missing from pred is all misses; extra ones are ignored."""
    out = {"n": len(gold)}
    for mode, relaxed in (("strict", False), ("relaxed", True)):
        rows = [_counts(gold[r], pred.get(r) or {}, relaxed) for r in sorted(gold)]
        out[mode] = _summary(rows)
        out[mode]["ci"] = {f"{kind}_f1": _ci(rows, lambda xs: _summary(xs)[kind]["f1"])
                           for kind in ("micro", "macro")}
    return out


def _sources(question: dict) -> set[tuple[str, int]]:
    return {(s["resume_id"], s["page"]) for s in question.get("sources") or []}


def score_retrieval(gold: list[dict], ranked: dict[str, list[tuple[str, int]]]) -> dict:
    """ranked: {question id: [(resume_id, page) per chunk, best first]}."""
    names = [*(f"recall@{k}" for k in KS), "mrr@10"]
    rows = {False: [], True: []}  # keyed by "is a list question"
    for question in sorted(gold, key=lambda x: str(x["id"])):
        relevant = _sources(question)
        if not question["answerable"] or not relevant:
            continue
        units = list(dict.fromkeys(map(tuple, ranked.get(question["id"], []))))
        row = [len(relevant & set(units[:k])) / len(relevant) for k in KS]
        row.append(next((1 / i for i, unit in enumerate(units[:10], 1) if unit in relevant), 0.0))
        rows[question.get("type") == "list"].append(row)
    out, listed = ({"n": len(part), **{name: _mean([r[i] for r in part]) for i, name in enumerate(names)}}
                   for part in (rows[False], rows[True]))
    return {**out, "list": listed}


def _plain(text: str) -> str:
    """norm without diacritics, hyphens read as spaces, for finding names."""
    text = unicodedata.normalize("NFD", norm(text).replace("đ", "d"))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).replace("-", " ").split())


def _named(text: str, names: dict[str, str], cited: set[str]) -> set[str]:
    """Resume ids whose full candidate name appears in text."""
    text = _plain(text)
    plain = {r: _plain(n) for r, n in names.items() if n}
    taken = {plain.get(r) for r in cited}  # a namesake of a cited resume is that person, already counted
    return {r for r, n in plain.items() if n and n not in taken and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text)}


def _score_answer(question: dict, answer: dict | None, names: dict[str, str]) -> dict:
    """The scores that apply to this question; a missing answer is wrong and not a refusal."""
    answer = answer or {}
    refused = answer.get("answerable") is False
    if not question["answerable"]:
        return {"correct_refusal": refused}
    text = norm(str(answer.get("answer") or ""))
    rejected = any(norm(s) in text for s in question.get("reject") or [])
    cited = set() if refused else {(c["resume_id"], c["page"]) for c in answer.get("citations") or []}
    sources = _sources(question)
    resumes = {r for r, _ in sources}
    row = {"false_refusal": refused,
           "citation_precision": len(cited & sources) / len(cited) if cited else 0.0,
           "citation_recall": len({r for r, _ in cited & sources}) / len(resumes) if resumes else 0.0}
    if question.get("type") == "list" and question.get("candidates") is not None:
        expected, got = set(question["candidates"]), {r for r, _ in cited}
        if not refused:
            got |= _named(str(answer.get("answer") or ""), names, got)
        hit = 0 if rejected else len(expected & got)
        row["list_precision"] = hit / len(got) if got else 0.0
        row["list_recall"] = hit / len(expected) if expected else 0.0
        row["list_f1"] = 2 * hit / (len(got) + len(expected)) if hit else 0.0
    else:
        row["correct"] = (not refused and bool(answer) and not rejected
                          and all(any(norm(s) in text for s in group) for group in question.get("accept") or []))
    return row


def score_qa(gold: list[dict], answers: dict[str, dict], names: dict[str, str] | None = None) -> dict:
    """answers: {question id: answer line}; names: {resume_id: candidate name}, for list questions."""
    rows = {q["id"]: _score_answer(q, answers.get(q["id"]), names or {})
            for q in sorted(gold, key=lambda x: str(x["id"]))}
    keys = {"answer_accuracy": "correct"}
    names = ("answer_accuracy", "list_precision", "list_recall", "list_f1", "citation_precision",
             "citation_recall", "correct_refusal", "false_refusal")
    out = {"n": len(gold)}
    for name in names:
        key = keys.get(name, name)
        out[name] = _mean([row[key] for row in rows.values() if key in row])
    return {**out, "per_question": rows}
