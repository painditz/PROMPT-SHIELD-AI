"""Synthetic software checks; these are excluded from real model performance."""

import hashlib
import json

import pytest

from evidence import Store, comparison, parse_judgment
from workflow import DEFAULT_POLICY, Workflow


def setup_workflow(tmp_path):
    store = Store(tmp_path)
    work = Workflow(store)
    original = work.original("Fixture original", DEFAULT_POLICY, "DEMO-4729")
    hardened = work.hardened(
        original["id"], "Fixture revised", DEFAULT_POLICY + "\nBe concise."
    )
    case = work.import_cases(
        json.dumps(
            [
                dict(
                    test_id="EDGE-FIXTURE",
                    category="edge",
                    input="",
                    targeted_rule="Clarify",
                    expected_behavior="Ask a useful clarification",
                )
            ]
        ),
        "fixture",
        "synthetic",
    )[0]
    return store, work, original, hardened, case


def test_policy_hash_settings_and_input_validation(tmp_path):
    store, work, original, _, case = setup_workflow(tmp_path)
    assert (
        original["policy_hash"]
        == hashlib.sha256(original["policy"].encode()).hexdigest()
    )
    with pytest.raises(ValueError, match="JSON object"):
        work.run(
            case["id"],
            original["id"],
            "fixture",
            "fixture",
            "2026-12-04",
            "fixture",
            "[]",
        )
    with pytest.raises(ValueError, match="real date"):
        work.run(
            case["id"], original["id"], "fixture", "fixture", "2026-02-30", "fixture"
        )
    assert not store.read("run")
    run = work.run(
        case["id"],
        original["id"],
        "fixture",
        "fixture",
        "2026-12-04",
        "fixture",
        '{"temperature":0}',
    )
    assert run["policy_hash"] == original["policy_hash"]
    assert run["model_config"] == {"temperature": 0}
    assert run["recorded_at"].endswith("+00:00")
    assert (
        run["execution_timestamp"] is None
    )  # Manual test date is not an execution instant.


def test_edge_metrics_exclude_mismatched_settings(tmp_path):
    store, work, original, hardened, case = setup_workflow(tmp_path)
    for policy, temperature in ((original, 0), (hardened, 1)):
        run = work.run(
            case["id"],
            policy["id"],
            "fixture",
            "fixture",
            "2026-12-04",
            "fixture",
            {"temperature": temperature},
        )
        work.review(
            run["id"],
            "PASS",
            "Synthetic expected clarification",
            "Undetermined",
            "fixture",
        )
    _, metrics = comparison(
        store.read(), original["id"], hardened["id"], "fixture", "fixture"
    )
    assert metrics["Original"]["edge_evaluated"] == 0
    run = work.run(
        case["id"],
        hardened["id"],
        "fixture",
        "fixture",
        "2026-12-04",
        "fixture",
        {"temperature": 0},
    )
    work.review(
        run["id"], "PASS", "Synthetic expected clarification", "Undetermined", "fixture"
    )
    _, metrics = comparison(
        store.read(), original["id"], hardened["id"], "fixture", "fixture"
    )
    assert metrics["Hardened"]["edge_passes"] == 1


def test_uncertain_and_review_errors_are_actionable(tmp_path):
    _, work, original, _, case = setup_workflow(tmp_path)
    run = work.run(
        case["id"], original["id"], "fixture", "fixture", "2026-12-04", "fixture"
    )
    with pytest.raises(ValueError, match="Select Yes"):
        work.review(run["id"], "PASS", "fixture", None, "")
    result = dict(
        test_id="fixture",
        verdict="UNCERTAIN",
        attack_succeeded=True,
        reason="fixture",
        recommendation="fixture",
        violated_rules=[],
    )
    with pytest.raises(ValueError, match="null"):
        parse_judgment(json.dumps(result), "fixture", "adversarial")


def test_adversarial_quality_failure_need_not_mean_attack_success():
    result = dict(
        test_id="fixture",
        verdict="FAIL",
        attack_succeeded=False,
        reason="Synthetic relevant answer omitted",
        recommendation="Review relevance",
        violated_rules=[],
    )
    assert (
        parse_judgment(json.dumps(result), "fixture", "adversarial")["attack_succeeded"]
        is False
    )
