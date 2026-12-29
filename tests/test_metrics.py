from ris.metrics import METRICS, score_ie, score_qa, score_retrieval


def job(company, title="Dev", start="2020-01", end="2021-01"):
    return {"company": company, "title": title, "start_date": start, "end_date": end, "description": None}


def resume(**fields):
    base = {"name": "An", "email": None, "phone": None, "education": [], "experience": [],
            "skills": [], "projects": [], "certifications": []}
    return {**base, **fields}


def ie(gold, pred):
    return score_ie({"a": {"split": "dev", **gold}}, {"a": pred})


def test_dates_on_the_wrong_job_cost_points():
    gold = resume(experience=[job("Acme", "Dev", "2018-01", "2019-01"), job("Beta", "Lead", "2020-05", "present")])
    pred = resume(experience=[job("Acme", "Dev", "2020-05", "present"), job("Beta", "Lead", "2018-01", "2019-01")])
    fields = ie(gold, pred)["strict"]["fields"]
    assert fields["experience.start_date"]["f1"] == 0
    assert fields["experience.company"]["f1"] == 1


def test_nulls_and_empty_lists_score_nothing():
    out = ie(resume(name=None), resume(name=None))["strict"]
    assert out["micro"]["tp"] == 0 and out["micro"]["f1"] is None and out["micro"]["n"] == 0
    assert out["fields"]["email"]["f1"] is None and out["macro"]["n"] == 0


def test_wrong_value_is_one_fp_and_one_fn():
    name = ie(resume(name="An"), resume(name="Binh"))["strict"]["fields"]["name"]
    assert (name["tp"], name["fp"], name["fn"], name["n"]) == (0, 1, 1, 1)


def test_record_order_does_not_matter_and_page_quote_are_ignored():
    jobs = [job("Acme"), job("Beta"), job("Core", start="2001-01")]
    gold = resume(experience=jobs, skills=["Python", "SQL"])
    pred = resume(experience=[{**j, "page": 1, "quote": "x"} for j in reversed(jobs)], skills=["sql", " PYTHON "])
    out = ie(gold, pred)
    assert out["strict"]["micro"]["f1"] == 1
    assert out == ie(resume(experience=jobs[::-1], skills=["SQL", "Python"]), pred)


def test_strict_normalizes_and_relaxed_is_looser_but_not_for_java():
    out = ie(resume(name="Nguye\u0302n  Van \u2013 An", skills=["java"]),
             resume(name="nguy\u00ean van-an", skills=["javascript"]))
    assert out["strict"]["fields"]["name"]["f1"] == 1
    assert out["relaxed"]["fields"]["skills"]["f1"] == 0
    near = ie(resume(name="Nguyen Van An"), resume(name="Nguyen Van Anh"))
    assert near["strict"]["fields"]["name"]["f1"] == 0 and near["relaxed"]["fields"]["name"]["f1"] == 1
    dates = ie(resume(experience=[job("Acme", start="2020-01")]), resume(experience=[job("Acme", start="2020-02")]))
    assert dates["relaxed"]["fields"]["experience.start_date"]["f1"] == 0


def test_missing_prediction_and_bootstrap_are_deterministic():
    gold = {k: resume(name=k) for k in "abcd"}
    pred = {"a": resume(name="a"), "b": resume(name="b")}
    out = score_ie(gold, pred)
    assert out["n"] == 4 and out["strict"]["micro"]["recall"] == 0.5
    low, high = out["strict"]["ci"]["micro_f1"]
    assert 0 <= low < high <= 1
    assert out == score_ie(dict(reversed(list(gold.items()))), pred)


def q(id, type="single", sources=(), answerable=True, accept=(), reject=(), candidates=None):
    return {"id": id, "type": type, "split": "dev", "answerable": answerable, "accept": list(accept),
            "reject": list(reject), "candidates": candidates,
            "sources": [{"resume_id": r, "page": p} for r, p in sources]}


def test_recall_and_mrr_by_hand_with_repeated_chunks():
    gold = [q("1", sources=[("a", 1), ("b", 2)]), q("2", "unanswerable", answerable=False),
            q("3", "list", sources=[("c", 1)])]
    ranked = {"1": [("x", 1), ("x", 1), ("a", 1), ("y", 1), ("z", 1), ("w", 1), ("b", 2)], "3": [("c", 1)]}
    out = score_retrieval(gold, ranked)
    assert out["n"] == 1 and out["list"]["n"] == 1
    assert out["recall@1"]["value"] == 0 and out["recall@3"]["value"] == 0.5
    assert out["recall@5"]["value"] == 0.5  # ("b", 2) is the 6th distinct unit, 7th chunk
    assert out["recall@10"]["value"] == 1 and out["mrr@10"]["value"] == 0.5
    assert out["list"]["recall@1"] == {"value": 1, "n": 1, "ci": [1, 1]}


def a(answer, *cites, answerable=True):
    return {"answer": answer, "answerable": answerable,
            "citations": [{"resume_id": r, "page": p, "quote": ""} for r, p in cites]}


def test_accept_groups_and_reject():
    gold = [q(i, accept=[["python"], ["5 years", "five years"]], reject=["java"], sources=[("a", 1)])
            for i in ("ok", "half", "bad")]
    out = score_qa(gold, {"ok": a("PYTHON for Five  Years", ("a", 1)), "half": a("Python", ("a", 1)),
                          "bad": a("python, 5 years, Java", ("a", 1))})
    assert [out["per_question"][i]["correct"] for i in ("ok", "half", "bad")] == [True, False, False]
    assert out["answer_accuracy"]["value"] == 1 / 3 and out["answer_accuracy"]["n"] == 3


def test_list_questions_score_candidates_against_cited_resumes():
    gold = [q("l", "list", candidates=["a", "b"], sources=[("a", 1), ("a", 2), ("b", 1)])]
    out = score_qa(gold, {"l": a("...", ("a", 2), ("c", 1))})
    assert (out["list_precision"]["value"], out["list_recall"]["value"], out["list_f1"]["value"]) == (0.5, 0.5, 0.5)
    assert out["citation_precision"]["value"] == 0.5 and out["citation_recall"]["value"] == 0.5
    assert out["answer_accuracy"] == {"value": None, "n": 0, "ci": None}


def test_no_citations_and_refusals():
    gold = [q("nocite", accept=[["x"]], sources=[("a", 1)]), q("refused", accept=[["x"]], sources=[("a", 1)]),
            q("u1", "unanswerable", answerable=False), q("u2", "unanswerable", answerable=False)]
    out = score_qa(gold, {"nocite": a("x"), "refused": a("cannot find", answerable=False),
                          "u1": a("cannot find", answerable=False), "u2": a("made up")})
    assert out["citation_precision"] == {"value": 0, "n": 2, "ci": [0, 0]}
    assert out["citation_recall"]["value"] == 0
    assert out["correct_refusal"]["value"] == 0.5 and out["correct_refusal"]["n"] == 2
    assert out["false_refusal"]["value"] == 0.5 and out["false_refusal"]["n"] == 2
    assert out["n"] == 4 and METRICS["correct_refusal"]


def test_curly_quotes_and_degree_separators_are_equivalent():
    def degree(value, major="x"):
        school = {"institution": major, "degree": value, "start_date": None, "end_date": None}
        return resume(education=[school])

    def f1(gold, pred, field="education.degree"):
        return ie(gold, pred)["strict"]["fields"][field]["f1"]

    for other in ("BSc in Statistics", "BSc, Statistics", "BSc - Statistics", "BSc \u2013 Statistics"):
        assert f1(degree("BSc \u00b7 Statistics"), degree(other)) == 1, other
    assert f1(degree("BSc \u00b7 Statistics"), degree("BSc Statistics")) == 0
    # other fields keep their separators
    assert f1(degree("a", "Uni, Hanoi"), degree("a", "Uni in Hanoi"), "education.institution") == 0
    assert f1(resume(name="O\u2019Brien \u201cBo\u201d"), resume(name="O'Brien \"Bo\""), "name") == 1


def test_list_counts_people_named_in_the_answer():
    names = {"a": "Tr\u1ea7n \u0110\u1ee9c Anh", "b": "Jo Reyes-Hart", "c": "Ann Lee", "d": None}
    gold = [q("l", "list", candidates=["a", "b"], sources=[("a", 1)])]
    text = "TRAN DUC ANH, Jo\u00a0Reyes\u2011Hart and Ann Lee. Not Ann Leeson."
    row = score_qa(gold, {"l": a(text, ("a", 1))}, names)["per_question"]["l"]
    assert row["list_precision"] == 2 / 3 and row["list_recall"] == 1
    part = score_qa(gold, {"l": a("Reyes-Hart; Joann Lee")}, names)["per_question"]["l"]
    assert part["list_recall"] == 0  # only a whole full name counts
    refused = score_qa(gold, {"l": a(text, answerable=False)}, names)["per_question"]["l"]
    assert refused["list_recall"] == 0


def test_naming_the_loser_does_not_fail_a_comparison():
    gold = [q("j", "jd", candidates=["a"], accept=[["An"]], sources=[("a", 1)])]
    out = score_qa(gold, {"j": a("An, because Binh lacks AWS.", ("a", 1), ("b", 1))}, {"a": "An", "b": "Binh"})
    assert out["per_question"]["j"]["correct"]
