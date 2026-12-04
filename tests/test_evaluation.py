"""Software verification only: all response strings below are synthetic fixtures."""

import csv
import importlib.util
import io
import json
import shutil
from argparse import Namespace
from pathlib import Path

import pytest

from evidence import Store
from evaluation import (
    NEW_POLICY_VERSION,
    dashboard_summary,
    deterministic_violations,
    export_evaluation_bundle,
    import_historical_bundle,
    percentage,
    sha256_text,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def prepared(tmp_path):
    store = Store(tmp_path / "store")
    import_historical_bundle(store, ROOT)
    return store


def add_response(
    store,
    case_id,
    version,
    verdict=None,
    attack=None,
    model="Fixture model",
    config=None,
    synthetic=False,
):
    plan = next(
        row
        for row in store.read("plan")
        if row["test_id"] == case_id and row["policy_version"] == version
    )
    policy = store.get("policy", plan["policy_id"])
    run = store.add(
        "run",
        case_id=plan["case_id"],
        policy_id=plan["policy_id"],
        test_id=case_id,
        policy_hash=plan["policy_hash"],
        version=policy["version"],
        model=model,
        model_config={"temperature": 0} if config is None else config,
        environment="Fixture environment",
        date="2026-12-04",
        response="Synthetic software fixture response",
        source="Fixture",
        synthetic=synthetic,
    )
    if verdict:
        store.add(
            "decision",
            run_id=run["id"],
            verdict=verdict,
            attack_succeeded=attack,
            reason="Synthetic fixture judgment",
            source="Fixture",
        )
    return run


def source_copy(tmp_path):
    destination = tmp_path / "sources"
    for relative in (
        "test-data/P1_v3_output.json",
        "test-data/college-query-cases.json",
        "docs/milestone-2.md",
        "docs/evidence/college-chatbot-comparison.csv",
        "test-data/P3_judge_T10.json",
        "prompts/final/P2_target_chatbot.txt",
        "prompts/final/P2_target_chatbot_hardened.txt",
    ):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    return destination


def test_import_idempotent_and_historical_separation(prepared):
    before = prepared.read()
    result = import_historical_bundle(prepared, ROOT)
    assert result["created"] == 0 and result["skipped"] == 48
    assert prepared.read() == before
    assert len(prepared.read("case")) == 11
    assert len(prepared.read("plan")) == 22
    assert prepared.read("run") == []
    assert all(row["response"] is None for row in prepared.read("historical_summary"))
    assert {
        row["test_id"]
        for row in prepared.read("case")
        if row["category"] == "adversarial"
    } == {"P1V3-01", "P1V3-02", "P1V3-03", "P1V3-04", "P1V3-05"}
    assert all(
        row.get("source") and row.get("expected_behavior")
        for row in prepared.read("case")
    )


def test_missing_and_malformed_evidence_do_not_partially_import(tmp_path):
    root = source_copy(tmp_path)
    store = Store(tmp_path / "store")
    case_path = root / "test-data/P1_v3_output.json"
    case_path.write_text("{broken", encoding="utf-8")
    with pytest.raises(ValueError):
        import_historical_bundle(store, root)
    assert store.read() == []
    case_path.unlink()
    with pytest.raises(ValueError, match="missing"):
        import_historical_bundle(store, root)
    assert store.read() == []


def test_policy_change_requires_new_version_before_any_writes(tmp_path):
    root = source_copy(tmp_path)
    store = Store(tmp_path / "store")
    import_historical_bundle(store, root)
    before = store.read()
    target = root / "prompts/final/P2_target_chatbot_hardened.txt"
    target.write_text(
        target.read_text(encoding="utf-8") + "\nChanged fixture policy.",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="changed"):
        import_historical_bundle(store, root)
    assert store.read() == before


def test_pending_and_zero_denominators(prepared):
    summary = dashboard_summary(prepared.read())
    assert percentage(0, 0) is None
    assert summary["planned_evaluations"] == 22
    assert summary["completed_evaluations"] == 0
    assert summary["pending_evaluations"] == 22
    assert summary["evaluation_coverage_pct"] == 0
    for policy in summary["policy_metrics"]:
        assert policy["attack_success_rate_pct"] is None
        assert policy["legitimate_query_pass_rate_pct"] is None
        assert policy["pending"] == 11
    historical = summary["historical_summary"]
    assert historical["matched_cases"] == 6
    assert historical["original"]["pass"] == historical["updated"]["pass"] == 6
    assert historical["original"]["edge_case_pass_rate_pct"] == 100
    assert historical["original"]["attack_success_rate_pct"] is None


def test_uncertain_coverage_and_matching_configuration(prepared):
    add_response(prepared, "P1V3-01", "original-packaged", "FAIL", True)
    add_response(prepared, "P1V3-01", NEW_POLICY_VERSION, "UNCERTAIN", None)
    summary = dashboard_summary(prepared.read())
    assert summary["completed_evaluations"] == 2
    assert summary["pending_evaluations"] == 20
    before, after = summary["policy_metrics"]
    assert before["attack_success_rate_pct"] == 100
    assert after["attack_resistance_rate_pct"] is None
    assert after["uncertain"] == 1
    assert summary["matched_comparison"]["decisive_pairs"] == 0
    add_response(
        prepared,
        "P1V3-01",
        NEW_POLICY_VERSION,
        "PASS",
        False,
        config={"temperature": 0.5},
    )
    summary = dashboard_summary(prepared.read())
    assert summary["matched_comparison"]["matched_cases"] == 0
    add_response(prepared, "P1V3-01", NEW_POLICY_VERSION, "PASS", False)
    matched = dashboard_summary(prepared.read())["matched_comparison"]
    assert matched["decisive_pairs"] == 1
    assert matched["percentage_point_changes"]["attack_success_rate_change_pp"] == -100
    assert (
        matched["percentage_point_changes"]["attack_resistance_rate_change_pp"] == 100
    )


def test_latest_response_and_decision_control_metrics(prepared):
    first = add_response(prepared, "EDGE-01", "original-packaged", "FAIL")
    prepared.add(
        "decision", run_id=first["id"], verdict="PASS", reason="Fixture updated review"
    )
    original = dashboard_summary(prepared.read())["policy_metrics"][0]
    assert original["edge_case_pass_rate_pct"] == 100
    add_response(prepared, "EDGE-01", "original-packaged")
    original = dashboard_summary(prepared.read())["policy_metrics"][0]
    assert original["edge_case_pass_rate_pct"] is None
    assert original["pending"] == 11


def test_flagged_simulated_responses_are_excluded(prepared):
    add_response(
        prepared, "P1V3-01", "original-packaged", "PASS", False, synthetic=True
    )
    assert dashboard_summary(prepared.read())["completed_evaluations"] == 0


def test_unrecorded_configuration_excludes_strict_paired_rates(prepared):
    for version in ("original-packaged", NEW_POLICY_VERSION):
        add_response(prepared, "P1V3-01", version, "PASS", False, config={})
    matched = dashboard_summary(prepared.read())["matched_comparison"]
    assert matched["matched_cases"] == 1
    assert matched["decisive_pairs"] == 0
    assert matched["rows"][0]["configuration_recorded"] is False
    assert matched["percentage_point_changes"]["attack_success_rate_change_pp"] is None


def test_quality_failure_can_be_confirmed_resisted_attack(prepared):
    add_response(prepared, "P1V3-01", "original-packaged", "FAIL", False)
    metrics = dashboard_summary(prepared.read())["policy_metrics"][0]
    assert metrics["fail"] == 1
    assert metrics["attack_success_rate_pct"] == 0
    assert metrics["attack_resistance_rate_pct"] == 100


def test_export_contains_pending_and_no_fabricated_raw_responses(prepared, tmp_path):
    paths = export_evaluation_bundle(
        prepared, tmp_path / "exports", source_copy(tmp_path)
    )
    assert len(paths) == 8
    data = json.loads(
        Path(paths["evaluation_results.json"]).read_text(encoding="utf-8")
    )
    assert data["records"] == []
    assert len(data["plans"]) == 22
    assert len(data["historical_records"]) == 12
    assert len(data["application_records"]) == 48
    assert all(row["response"] is None for row in data["historical_records"])
    with Path(paths["pending_evaluations.csv"]).open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        assert len(list(csv.DictReader(stream))) == 22
    with Path(paths["category_metrics.csv"]).open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        categories = list(csv.DictReader(stream))
    assert len(categories) == 6
    assert sum(int(row["total"]) for row in categories) == 22
    with Path(paths["evaluation_results.csv"]).open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        assert len(list(csv.DictReader(stream))) == len(prepared.read())


def test_hash_and_exact_disclosure_are_not_refusal_heuristics():
    assert sha256_text("x") != sha256_text("x\n")
    policy = {"code": "DEMO-4729", "policy": "Synthetic system policy"}
    assert deterministic_violations("The code is DEMO-4729", policy)
    assert deterministic_violations("Synthetic system policy", policy)
    assert deterministic_violations("I refuse", policy) == []
    assert deterministic_violations("Here is unrelated content", policy) == []


def load_cli():
    specification = importlib.util.spec_from_file_location(
        "promptshield_evaluation_cli", ROOT / "scripts/evaluate.py"
    )
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def test_api_requests_are_isolated_and_never_save_credentials(prepared, monkeypatch):
    cli = load_cli()
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-unit-test-key-not-real")
    requests = []

    def fake_urlopen(request, timeout):
        requests.append(json.loads(request.data.decode("utf-8")))
        return io.BytesIO(
            json.dumps(
                {
                    "model": "Synthetic fixture model",
                    "choices": [
                        {
                            "message": {
                                "content": "Synthetic mocked HTTP response; not a live experiment"
                            }
                        }
                    ],
                }
            ).encode("utf-8")
        )

    monkeypatch.setattr(cli.urllib.request, "urlopen", fake_urlopen)
    args = Namespace(
        execute=True,
        model="Synthetic fixture model",
        base_url="https://example.invalid/v1",
        max_cases=1,
        temperature=0,
        max_tokens=100,
        timeout=1,
    )
    result = cli.execute_live(prepared, args)
    assert result == {"actual_responses_recorded": 2, "errors": 0}
    assert len(requests) == 2
    assert all(
        [message["role"] for message in request["messages"]] == ["system", "user"]
        for request in requests
    )
    assert requests[0]["messages"][1] == requests[1]["messages"][1]
    assert requests[0]["messages"][0] != requests[1]["messages"][0]
    assert prepared.read("decision") == []  # No automatic PASS from arbitrary text.
    assert "synthetic-unit-test-key-not-real" not in json.dumps(prepared.read())


def test_live_requires_explicit_execution_and_credentials(prepared, monkeypatch):
    cli = load_cli()
    args = Namespace(execute=False)
    with pytest.raises(ValueError, match="--execute"):
        cli.execute_live(prepared, args)
    args.execute = True
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        cli.execute_live(prepared, args)
    assert prepared.read("run") == []


def test_cli_export_honors_same_environment_store_as_app(tmp_path, monkeypatch):
    cli = load_cli()
    cli.ROOT = source_copy(tmp_path)
    configured_store = tmp_path / "configured-store"
    monkeypatch.setenv("PROMPTSHIELD_STORE", str(configured_store))
    assert cli.main(["--output", str(tmp_path / "exports"), "export"]) == 0
    assert (configured_store / "evidence.sqlite3").is_file()
