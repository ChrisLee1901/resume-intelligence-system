"""Task 2: the question set under other retrieval and answering settings, compared with a plain baseline."""
from ris import answer, metrics, retrieve

REPEAT = "shipped_run1"  # optional: it only measures variance, so it runs last and may be left out

_BASELINE = dict(hybrid=False, mode="global", k=10, verdicts_first=False, route=False)
_SHIPPED = dict(hybrid=True, mode="per_resume", k=8, verdicts_first=True, route=True)  # the defaults of answer.answer
# options of answer.answer; "shipped_run1" is the shipped system asked a second time
CONFIGS = {
    "baseline": _BASELINE,
    "hybrid": _BASELINE | {"hybrid": True},
    "per_resume": _BASELINE | {"mode": "per_resume", "k": 3},
    "verdict": _BASELINE | {"verdicts_first": True},
    "shipped": _SHIPPED,
    "read_all": _SHIPPED | {"route": False},
    "all_pages": _SHIPPED | {"route": False, "mode": "all"},
    "shipped_run1": _SHIPPED | {"run": 1},
}
DIFFERS = {
    "baseline": "BM25 ranking, the 10 best passages of all resumes, answer written before the per-resume verdicts.",
    "hybrid": "Baseline, but the ranking fuses BM25 with embedding similarity.",
    "per_resume": "Baseline, but from every resume its opening passage and its 2 best others, instead of the 10 "
                  "best overall.",
    "verdict": "Baseline, but the response schema has the per-resume verdicts before the answer. The prompt is the "
               "same.",
    "shipped": "What `ask` does: read_all, but only over the resumes a question can be about, each read whole. These are "
               "the people it names, or those that pass the conditions a first model call makes of the question and "
               "code checks.",
    "read_all": "What `ask` did before (v1.1). Against baseline: hybrid ranking, up to 8 passages of every resume, "
                "verdicts first.",
    "all_pages": "read_all, but every passage of every resume (no retrieval filter).",
    "shipped_run1": "Shipped, asked a second time (run=1), to see how much results move without any change.",
}
DEFINITIONS = {
    "context_recall": "Share of a question's source (resume, page) pairs among the passages sent to the model, "
                      "averaged over answerable questions, list questions included.",
    "recall@5": "As above, on the ranking before selection; non-list and list questions separately.",
    "outcome": "Per question: list_f1 for list questions, otherwise 1 for a correct answer or a correct refusal and "
               "0 if not. 'changed' lists [baseline outcome, this outcome] where they differ.",
    "settings": "All settings also send every passage of a resume whose candidate is named in the question, put the "
                "job description in every prompt (only for job questions is it also part of the search query), and "
                "repeat a request that left out needed verdicts.",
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


def retrieval_facts(gold: list[dict], folder, shipped_sent: dict) -> dict:
    """The baseline's retrieval, computed without any model answer. shipped_sent: {question id: passages sent}."""
    index = retrieve.load(folder)
    ranked, sent = {}, {}
    for q in gold:
        order = retrieve.rank(answer.query_of(q["question"]), folder, hybrid=False)
        ranked[q["id"]] = [(c.resume_id, c.page) for c in order]
        sent[q["id"]] = [(c.resume_id, c.page) for c in answer.passages(
            q["question"], order, index["resumes"], mode=_BASELINE["mode"], k=_BASELINE["k"])]
    counts = [len(shipped_sent[q["id"]]) for q in gold if q["answerable"]]

    def split(questions):
        found = metrics.score_retrieval(questions, ranked)
        lists = [q for q in questions if q.get("type") == "list"]
        # distinct source pages per list question: the first 5 pages cannot hold more than 5 of them
        sizes = [len({(s["resume_id"], s["page"]) for s in q["sources"]}) for q in lists
                 if q["answerable"] and q.get("sources")]
        return {"recall@5": found["recall@5"]["value"], "list_recall@5": found["list"]["recall@5"]["value"],
                "list_recall@5_ceiling": sum(min(5, n) / n for n in sizes) / len(sizes) if sizes else None,
                "context_recall": _context_recall([q for q in questions if q.get("type") != "list"], sent),
                "list_context_recall": _context_recall(lists, sent)}

    return {"passages_total": len(index["chunks"]),
            "shipped_passages_sent": {"min": min(counts), "max": max(counts)} if counts else None,
            "shipped_context_recall": _context_recall(gold, shipped_sent),
            "baseline": {s: split([q for q in gold if s in ("all", q.get("split"))]) for s in ("all", "dev", "test")}}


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
