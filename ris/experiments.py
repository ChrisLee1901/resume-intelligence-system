"""Task 2: the question set under other retrieval and answering settings, compared with a plain baseline."""
from ris import metrics

_BASELINE = dict(hybrid=False, mode="global", k=10, verdicts_first=False)
_SHIPPED = dict(hybrid=True, mode="per_resume", k=8, verdicts_first=True)  # the defaults of answer.answer
# options of answer.answer; "shipped_run1" is the shipped system asked a second time
CONFIGS = {
    "baseline": _BASELINE,
    "hybrid": _BASELINE | {"hybrid": True},
    "per_resume": _BASELINE | {"mode": "per_resume", "k": 3},
    "verdict": _BASELINE | {"verdicts_first": True},
    "shipped": _SHIPPED,
    "all_pages": _SHIPPED | {"mode": "all"},
    "shipped_run1": _SHIPPED | {"run": 1},
}
DIFFERS = {
    "baseline": "BM25 ranking, the 10 best passages of all resumes, answer written before the per-resume verdicts.",
    "hybrid": "Baseline, but the ranking fuses BM25 with embedding similarity.",
    "per_resume": "Baseline, but the 3 best passages of every resume instead of the 10 best overall.",
    "verdict": "Baseline, but the response schema has the per-resume verdicts before the answer. The prompt is the "
               "same.",
    "shipped": "What `ask` does. Against baseline: hybrid ranking, up to 8 passages of every resume, verdicts "
               "first.",
    "all_pages": "Shipped, but every passage of every resume (no retrieval filter).",
    "shipped_run1": "Shipped, asked a second time (run=1), to see how much results move without any change.",
}
DEFINITIONS = {
    "context_recall": "Share of a question's source (resume, page) pairs among the passages sent to the model, "
                      "averaged over answerable questions, list questions included.",
    "recall@5": "As above, on the ranking before selection; non-list and list questions separately.",
    "outcome": "Per question: list_f1 for list questions, otherwise 1 for a correct answer or a correct refusal and "
               "0 if not. 'changed' lists [baseline outcome, this outcome] where they differ.",
    "settings": "All settings also send every passage of a resume whose candidate is named in the question, add the "
                "job description to job questions, and repeat a request that left out needed verdicts.",
}


def _outcome(row: dict) -> float:
    key = next(k for k in ("list_f1", "correct", "correct_refusal") if k in row)
    return float(row[key])


def changed(before: dict, after: dict) -> dict:
    """before, after: per_question rows of metrics.score_qa."""
    return {qid: [_outcome(before[qid]), _outcome(row)]
            for qid, row in after.items() if _outcome(before[qid]) != _outcome(row)}


def _context_recall(gold: list[dict], sent: dict) -> float | None:
    shares = []
    for q in gold:
        sources = {(s["resume_id"], s["page"]) for s in q.get("sources") or []}
        if q["answerable"] and sources:
            shares.append(len(sources & set(sent[q["id"]])) / len(sources))
    return sum(shares) / len(shares) if shares else None


def _scores(gold: list[dict], result: dict, names: dict) -> dict:
    qa = metrics.score_qa(gold, result["answers"], names)
    retrieval = metrics.score_retrieval(gold, result["ranked"])
    keys = ("list_f1", "answer_accuracy", "citation_precision", "citation_recall", "correct_refusal", "false_refusal")
    return {**{k: qa[k]["value"] for k in keys},
            "recall@5": retrieval["recall@5"]["value"], "list_recall@5": retrieval["list"]["recall@5"]["value"],
            "context_recall": _context_recall(gold, result["sent"])}


def report(gold: list[dict], results: dict, names: dict) -> dict:
    """results: {config name: {"answers", "ranked", "sent": {question id: ...}, "usage"}}."""
    rows = {n: metrics.score_qa(gold, r["answers"], names)["per_question"] for n, r in results.items()}
    out = {}
    for name, result in results.items():
        out[name] = {
            "differs": DIFFERS[name],
            "settings": CONFIGS[name],
            "scores": {s: _scores([q for q in gold if s in ("all", q.get("split"))], result, names)
                       for s in ("all", "dev", "test")},
            "usage": result["usage"],
            "changed": changed(rows["baseline"], rows[name]),
        }
    if "shipped_run1" in out:
        out["shipped_run1"]["changed_vs_shipped"] = changed(rows["shipped"], rows["shipped_run1"])
    return {"definitions": DEFINITIONS, "configs": out}
