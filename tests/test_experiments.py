import json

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
    assert experiments.CONFIGS["shipped"] == {k: defaults[k] for k in ("hybrid", "mode", "k", "verdicts_first")}


def test_answer_first_changes_only_the_order_of_the_schema(world):  # noqa: F811
    assert answer.ANSWER_FIRST["properties"] == answer.SCHEMA["properties"]
    assert list(answer.ANSWER_FIRST["properties"]) == ["type", "answerable", "answer", "verdicts"]
    report = world.run()
    bodies = [json.loads(r.content) for r in world.requests if r.url.path.endswith("generateContent")]
    asked = [b for b in bodies if "inlineData" not in b["contents"][0]["parts"][0]]
    schema = lambda b: json.dumps(b["generationConfig"])
    assert len({b["contents"][0]["parts"][0]["text"] for b in asked}) == 1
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
