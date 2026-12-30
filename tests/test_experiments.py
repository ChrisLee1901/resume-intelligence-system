import json

import httpx
import pytest

from ris import answer, experiments, gemini, retrieve
from tests.test_evaluate import world  # noqa: F401  (fixture)


def test_each_variant_changes_one_thing_from_baseline():
    base = experiments.CONFIGS["baseline"]
    # "selection" is one thing: which passages are sent (mode and its k)
    thing = {"mode": "selection", "k": "selection"}
    for name in ("hybrid", "per_resume", "verdict"):
        assert len({thing.get(k, k) for k, v in experiments.CONFIGS[name].items() if base[k] != v}) == 1, name


def test_shipped_is_the_default_of_answer():
    defaults = answer.answer.__kwdefaults__
    assert experiments.CONFIGS["shipped"] == {k: defaults[k] for k in ("hybrid", "mode", "k", "verdicts_first", "route")}


def test_answer_first_changes_only_the_order_of_the_schema(world):  # noqa: F811
    assert answer.ANSWER_FIRST["properties"] == answer.SCHEMA["properties"]
    assert list(answer.ANSWER_FIRST["properties"]) == ["type", "answerable", "answer", "verdicts"]
    report = world.run()
    bodies = [json.loads(r.content) for r in world.requests if r.url.path.endswith("generateContent")]
    asked = [b for b in bodies if "inlineData" not in b["contents"][0]["parts"][0]]
    schema = lambda b: json.dumps(b["generationConfig"])
    assert len({b["contents"][0]["parts"][0]["text"] for b in asked}) == 2  # read whole by shipped, "selected parts" to the others
    assert [schema(b) for b in asked] != [schema(asked[0])] * len(asked)

    configs = report["experiments"]["configs"]
    assert set(configs) == set(experiments.CONFIGS)
    assert configs["baseline"]["scores"]["test"]["context_recall"] == 1.0
    assert configs["baseline"]["changed"] == {} and configs["shipped_run1"]["changed_vs_shipped"] == {}
    assert configs["all_pages"]["usage"]["calls"] == 1


def test_shipped_sends_what_ask_sends(world):  # noqa: F811
    world.run()
    world.requests.clear()
    answer.answer({"id": "q1", "question": "What does Jane Doe code in?"}, world.path / "work" / "index")
    assert not world.requests  # answered from the cache that eval filled


def test_changed_lists_outcomes_that_differ():
    before = {"a": {"correct": False}, "b": {"list_f1": 0.5}, "c": {"correct_refusal": True}}
    after = {"a": {"correct": True}, "b": {"list_f1": 0.5}, "c": {"correct_refusal": False}}
    assert experiments.changed(before, after) == {"a": [0.0, 1.0], "c": [1.0, 0.0]}


def fails_on(world, matches, response):  # noqa: F811
    """The fake API, except that requests `matches` accepts get `response`."""
    from tests.test_evaluate import fake_api
    world.handler = lambda request: response if matches(json.loads(request.content)) else fake_api(request)


def is_answer(body):
    return "contents" in body and "inlineData" not in body["contents"][0]["parts"][0]


@pytest.mark.parametrize("response", [httpx.Response(429, text="PerDay"), httpx.Response(400, text="bad")])
def test_the_repeat_run_may_fail(world, response):  # noqa: F811
    seen = []
    # the fourth answer request is shipped_run1, after whole resume, answer first and verdicts first
    fails_on(world, lambda b: is_answer(b) and (seen.append(1) or len(seen) > 3), response)
    report = world.run(record=True)
    configs = report["experiments"]["configs"]
    assert set(configs) == set(experiments.CONFIGS) - {experiments.REPEAT}

    for path in (world.path / "cache").iterdir():
        path.unlink()
    world.cfg["GEMINI_API_KEY"] = ""
    world.requests.clear()
    again = world.run()
    assert not world.requests and again["experiments"] == report["experiments"]


def answer_first(body):
    return is_answer(body) and list(
        body["generationConfig"]["responseFormat"]["text"]["schema"]["properties"])[1] == "answerable"


@pytest.mark.parametrize("response, named", [
    (httpx.Response(429, text="PerDay"), "daily quota"),
    (httpx.Response(400, text="bad"), "q1 (baseline), question q1 (hybrid), question q1 (per_resume)")])
def test_a_failed_experiment_keeps_the_task_1_scores(world, monkeypatch, capsys, response, named):  # noqa: F811
    monkeypatch.setattr(gemini, "_clock", lambda: 0.0)  # both runs call the API, so real times would differ
    whole = world.run()
    for path in (world.path / "cache").iterdir():
        path.unlink()
    fails_on(world, answer_first, response)
    report = world.run(record=True)
    err = capsys.readouterr().err
    assert "warning: experiments left out" in err and named in err
    assert "experiments" not in report
    for part in set(whole) - {"experiments", "run"}:
        assert report[part] == whole[part], part

    # and the recordings replay to the same report, still without the experiments
    for path in (world.path / "cache").iterdir():
        path.unlink()
    world.cfg["GEMINI_API_KEY"] = ""
    world.requests.clear()
    again = world.run()
    assert not world.requests and "experiments" not in again and again["scores"] == report["scores"]
    assert "question q1 (baseline)" in capsys.readouterr().err


def test_a_failed_shipped_question_writes_nothing(world):  # noqa: F811
    fails_on(world, is_answer, httpx.Response(400, text="bad"))
    with pytest.raises(gemini.ApiError, match=r"q1 \(shipped\)"):
        world.run(record=True)
    assert not (world.path / "metrics.json").exists() and not (world.path / "recordings").exists()


def test_retrieval_facts(world):  # noqa: F811
    facts = world.run()["retrieval_facts"]
    assert facts["passages_total"] == 1 and facts["shipped_passages_sent"] == {"min": 1, "max": 1}
    assert facts["shipped_context_recall"] == 1.0
    assert facts["baseline"]["test"]["recall@5"] == 1.0 and facts["baseline"]["test"]["context_recall"] == 1.0
    assert facts["baseline"]["all"]["list_recall@5_ceiling"] is None


def test_daily_quota_on_a_question_aborts_at_once(world):  # noqa: F811
    fails_on(world, is_answer, httpx.Response(429, text="PerDay"))
    with pytest.raises(gemini.DailyQuota):
        world.run(record=True)
    assert sum(is_answer(json.loads(r.content)) for r in world.requests if "generate" in r.url.path) == 1
    assert not (world.path / "metrics.json").exists()
