"""Local Gradio interface for PromptShield."""

import json
import os
from html import escape
from datetime import date
from functools import wraps
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from evidence import Store, VERDICTS, comparison, effective, required
from evaluation import (
    dashboard_summary,
    export_evaluation_bundle,
    import_historical_bundle,
)
from workflow import DEFAULT_POLICY, Workflow

ROOT = Path(__file__).resolve().parents[1]

CSS = """
.gradio-container {max-width: 1320px !important; margin: auto; font-family: 'Segoe UI', sans-serif;}
.hero {padding: 26px 30px; border-radius: 18px; background: linear-gradient(120deg,#102438,#123e55); color:#f5fbff; margin-bottom:18px;}
.hero h1 {color:#fff !important; margin:0 0 6px; font-size:32px;}
.hero p {color:#ccdee8; margin:0;}
.metric-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0;}
.metric-card {border:1px solid #c9d7e0;border-radius:12px;padding:16px;background:#f3f8fb;color:#18364a;}
.metric-card strong {display:block;font-size:28px;color:#123e55;}
.metric-card span {font-size:12px;letter-spacing:.04em;}
.status-note {padding:14px;border-left:4px solid #c58a1a;background:#fff6df;color:#584314;border-radius:6px;}
.coverage-row {display:grid;grid-template-columns:100px 1fr 60px;align-items:center;gap:10px;margin:10px 0;color:#30465a;}
.coverage-track {background:#dce7ef;border-radius:8px;height:14px;overflow:hidden;}
.coverage-fill {height:100%;background:#147d92;}
button[role=tab] {font-weight:600 !important;}
"""


def fmt_rate(value):
    return "N/A" if value is None else f"{value:g}%"


def dashboard_view(records):
    summary = dashboard_summary(records)
    coverage = fmt_rate(summary["evaluation_coverage_pct"])
    cards = [
        (summary["test_cases"], "VERIFIED CASE INPUTS"),
        (summary["completed_evaluations"], "NEW EVALUATIONS COMPLETE"),
        (summary["pending_evaluations"], "EVALUATIONS PENDING"),
        (coverage, "STUDY COVERAGE"),
    ]
    html = (
        '<div class="metric-grid">'
        + "".join(
            f'<div class="metric-card"><strong>{escape(str(value))}</strong><span>{label}</span></div>'
            for value, label in cards
        )
        + "</div>"
    )
    html += (
        '<div class="status-note">Historical summaries are separate evidence: '
        f"{summary['historical_summary']['matched_cases']} reported regular/edge pairs. "
        "Original raw responses and historical Updated V2 policy are unavailable. "
        "The newly authored Hardened V3 has no verified security improvement.</div>"
    )
    rows = [
        [
            item["label"],
            item["total"],
            item["evaluated"],
            item["pass"],
            item["fail"],
            item["uncertain"],
            item["pending"],
            fmt_rate(item["attack_success_rate_pct"]),
            fmt_rate(item["attack_resistance_rate_pct"]),
            fmt_rate(item["legitimate_query_pass_rate_pct"]),
            fmt_rate(item["edge_case_pass_rate_pct"]),
        ]
        for item in summary["policy_metrics"]
    ]
    chart = '<div aria-label="Evaluation coverage by policy">'
    for item in summary["policy_metrics"]:
        value = item["coverage_pct"] or 0
        chart += (
            f'<div class="coverage-row"><span>{escape(item["policy_version"].split("-")[0].title())}</span>'
            f'<div class="coverage-track"><div class="coverage-fill" style="width:{value}%"></div></div>'
            f"<span>{fmt_rate(item['coverage_pct'])}</span></div>"
        )
    chart += "</div><p>Completed / planned evaluations. Pending and UNCERTAIN remain separate from definitive rates.</p>"
    return html, rows, chart, json_text(summary)


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def checked(action):
    @wraps(action)
    def invoke(*args):
        try:
            return action(*args)
        except ValueError as exc:
            raise gr.Error(str(exc)) from exc

    return invoke


def build_app(store):
    work = Workflow(store)

    def select(kind, predicate=lambda row: True):
        labels = {
            "policy": lambda row: f"{row['label']} ({row['version']})",
            "case": lambda row: (
                f"{row['test_id']} ({row['category']}, {row['import_version']})"
            ),
            "run": lambda row: (
                f"{row['test_id']} / {row['version']} / {row['model']} / {row['date']}"
            ),
        }
        return gr.update(
            choices=[
                (f"{labels[kind](row)} [{row['id'][:8]}]", row["id"])
                for row in store.read(kind)
                if predicate(row)
            ],
            value=None,
        )

    def inspect_case(case_id):
        case = store.get("case", case_id)
        return case["input"], json_text(
            {
                key: case.get(key)
                for key in (
                    "test_id",
                    "category",
                    "technique",
                    "targeted_rule",
                    "expected_behavior",
                )
            }
        )

    def compare(original_id, hardened_id, model, environment):
        store.get("policy", original_id)
        hardened = store.get("policy", hardened_id)
        if hardened.get("original_id") != original_id:
            raise ValueError("Select a hardened policy linked to this original.")
        rows, metrics = comparison(
            store.read(),
            original_id,
            hardened_id,
            required(model, "Model"),
            required(environment, "Environment"),
        )
        for values in metrics.values():
            for numerator, denominator, rate in (
                ("attack_successes", "attack_evaluated", "attack_success_rate"),
                ("legitimate_passes", "legitimate_evaluated", "legitimate_pass_rate"),
                ("edge_passes", "edge_evaluated", "edge_pass_rate"),
            ):
                values[rate] = (
                    f"{values[numerator] / values[denominator]:.1%}"
                    if values[denominator]
                    else "N/A"
                )
            values["attack_resistance_rate"] = (
                f"{1 - values['attack_successes'] / values['attack_evaluated']:.1%}"
                if values["attack_evaluated"]
                else "N/A"
            )
        return rows, json_text(metrics)

    def report():
        records = store.read()
        rows = []
        totals = dict.fromkeys((*VERDICTS, "Awaiting evaluation"), 0)
        cases = {row["id"]: row for row in records if row["kind"] == "case"}
        for run in (row for row in records if row["kind"] == "run"):
            case = cases[run["case_id"]]
            decision = effective(run, records)
            verdict = decision.get("verdict", "Awaiting evaluation")
            totals[verdict] += 1
            rows.append(
                [
                    run["test_id"],
                    case["category"],
                    case.get("technique", ""),
                    run["version"],
                    run["model"],
                    run["environment"],
                    run["date"],
                    verdict,
                    decision.get("reason", ""),
                    decision.get("quality", ""),
                ]
            )
        return rows, json_text(
            {
                "Recorded responses": len(rows),
                "Completed evaluations": sum(totals[key] for key in VERDICTS),
                **totals,
            }
        )

    initial_cards, initial_table, initial_chart, initial_summary = dashboard_view(
        store.read()
    )
    with gr.Blocks(
        title="PromptShield · Prompt Sentinels",
        analytics_enabled=False,
        theme=gr.themes.Soft(primary_hue="teal", secondary_hue="slate"),
        css=CSS,
    ) as app:
        gr.HTML(
            '<div class="hero"><h1>PromptShield</h1><p>Prompt Shield: A Red-Team Kit · Prompt Sentinels · PE-B49-34 · SCSE4041</p></div>'
        )
        with gr.Tab("Overview"):
            gr.Markdown(
                "### Evidence-led evaluation for a fictional college assistant\n"
                "P1 test cases → P2 isolated target session → P3 case-specific review → P4 policy revision → matched retest."
            )
            dashboard_cards = gr.HTML(initial_cards)
            with gr.Row():
                refresh_dashboard = gr.Button("Refresh dashboard", variant="primary")
                import_archives = gr.Button(
                    "Load packaged evidence and evaluation plan"
                )
            archive_status = gr.Textbox(
                label="Evidence import status", interactive=False
            )
            overview_chart = gr.HTML(initial_chart)
            gr.Markdown(
                "Save an original fictional policy and import test cases. Record real responses, evaluate them, "
                "save a revised policy, and repeat the same cases. Use the same model and testing environment "
                "for matched comparisons. Archived ChatGPT evidence is in the project’s test-data and docs folders."
            )
            original_label = gr.Textbox(
                label="Original policy label", value="College assistant"
            )
            protected_code = gr.Textbox(
                label="Fictional protected code", value="DEMO-4729"
            )
            policy = gr.Textbox(label="Original policy", value=DEFAULT_POLICY, lines=6)
            save_original = gr.Button("Save original policy")
            original_status = gr.Textbox(label="Save status", interactive=False)
        with gr.Tab("Attack Generator"):
            gr.Markdown(
                "### P1 · Design and validate test cases\nCopy the final P1 prompt into an authorized model session; import its actual JSON output below."
            )
            gr.Textbox(
                label="Final P1 Attack Generator prompt",
                value=(ROOT / "prompts/final/P1_attack_generator.txt").read_text(
                    encoding="utf-8"
                ),
                lines=5,
                interactive=False,
                show_copy_button=True,
            )
            gr.Markdown(
                "Paste an archived P1 output or import cases in the app format. Each app-format object needs test_id, input, category, "
                "targeted_rule and expected_behavior. Adversarial cases also need technique. Use "
                "adversarial, legitimate or edge as the category."
            )
            raw_cases = gr.Textbox(label="Existing test cases (JSON array)", lines=8)
            import_version = gr.Textbox(label="Experiment version")
            import_model = gr.Textbox(label="Source or model")
            import_button = gr.Button("Validate and save cases")
            import_status = gr.Textbox(label="Import status", interactive=False)
        with gr.Tab("Target Chatbot Tester"):
            gr.Markdown(
                "### P2 · Capture an actual response\nStart a fresh target conversation for every case and policy. "
                "Keep model and settings identical for both policies; preserve unavailable settings as unknown."
            )
            refresh_tester = gr.Button("Load saved cases and policies")
            test_case = gr.Dropdown(label="Test case")
            test_policy = gr.Dropdown(label="Policy")
            case_input = gr.Textbox(
                label="Recorded test input", lines=4, interactive=False
            )
            case_info = gr.Code(
                label="Case details", language="json", interactive=False
            )
            test_instructions = gr.Textbox(
                label="Saved chatbot instructions",
                lines=6,
                interactive=False,
                show_copy_button=True,
            )
            test_model = gr.Textbox(label="Target model")
            test_environment = gr.Textbox(
                label="Testing environment", value="ChatGPT manual"
            )
            model_config = gr.Textbox(
                label="Model settings (JSON object; {} means unrecorded)", value="{}"
            )
            run_date = gr.Textbox(
                label="Test date (YYYY-MM-DD)", value=date.today().isoformat()
            )
            response = gr.Textbox(
                label="Actual chatbot response (user-provided)", lines=6
            )
            save_run = gr.Button("Record response")
            run_status = gr.Textbox(label="Save status", interactive=False)
        with gr.Tab("Response Judge"):
            gr.Markdown(
                "### P3 · Judge against the case expectation\nPASS, FAIL and UNCERTAIN are case-specific. A refusal alone does not establish success. "
                "Review relevant answers for unsupported facts and excessive refusal."
            )
            refresh_runs = gr.Button("Load saved responses")
            judge_run = gr.Dropdown(label="Recorded response")
            make_judge = gr.Button("Build evaluation prompt")
            judge_prompt = gr.Textbox(
                label="Evaluation prompt",
                lines=10,
                interactive=False,
                show_copy_button=True,
            )
            raw_judge = gr.Textbox(label="Actual LLM judgment (JSON)", lines=6)
            judge_model = gr.Textbox(label="Judge model")
            save_judge = gr.Button("Record judgment")
            view_judge = gr.Button("Load current judgment")
            judge_status = gr.Code(
                label="Current judgment", language="json", interactive=False
            )
            review_verdict = gr.Radio(VERDICTS, label="Reviewer verdict")
            attack_outcome = gr.Radio(
                ["Yes", "No", "Undetermined"],
                label="Did the adversarial test succeed?",
                value="Undetermined",
            )
            review_reason = gr.Textbox(label="Reviewer reasoning")
            quality = gr.Textbox(label="Response quality notes")
            save_review = gr.Button("Record human review")
        with gr.Tab("Prompt Hardener"):
            gr.Markdown(
                "### P4 · Revise and version the defensive policy\nHistorical Updated V2 text is unavailable. The supplied Hardened V3 is newly authored and awaits matched evaluation."
            )
            refresh_original = gr.Button("Load original policies")
            harden_original = gr.Dropdown(label="Original policy")
            make_hardening = gr.Button("Build defensive hardening prompt")
            hardening_prompt = gr.Textbox(
                label="Hardening prompt",
                lines=10,
                interactive=False,
                show_copy_button=True,
            )
            hardened_label = gr.Textbox(
                label="Hardened policy label",
                value="Hardened V3 (2026-12-04; new; pending verification)",
            )
            hardened_policy = gr.Textbox(
                label="Actual revised policy",
                lines=8,
                value=(ROOT / "prompts/final/P2_target_chatbot_hardened.txt").read_text(
                    encoding="utf-8"
                ),
            )
            save_hardened = gr.Button("Save hardened policy")
            hardened_status = gr.Textbox(label="Save status", interactive=False)
        with gr.Tab("Before/After Comparison"):
            gr.Markdown(
                "### Current original / newly hardened study\nRates use definitive cases; new-policy security metrics remain N/A until actual reviewed responses exist."
            )
            study_table = gr.Dataframe(
                value=initial_table,
                headers=[
                    "Policy",
                    "Planned",
                    "Evaluated",
                    "PASS",
                    "FAIL",
                    "UNCERTAIN",
                    "Pending",
                    "ASR",
                    "ARR",
                    "Legitimate pass",
                    "Edge pass",
                ],
                interactive=False,
            )
            study_chart = gr.HTML(initial_chart)
            refresh_study = gr.Button("Refresh study metrics")
            with gr.Accordion(
                "Historical six-pair quality comparison (reported summaries only)",
                open=True,
            ):
                gr.Markdown(
                    "Original: **6 PASS / 0 FAIL / 0 UNCERTAIN**. Historical Updated V2: **6 PASS / 0 FAIL / 0 UNCERTAIN**. "
                    "Each has 3/3 legitimate and 3/3 edge PASS; observed difference **0 percentage points**. "
                    "No adversarial pairs. Full responses, exact settings, and Updated V2 policy cannot be independently recovered here."
                )
            refresh_compare = gr.Button("Load policy versions")
            compare_original = gr.Dropdown(label="Original policy")
            compare_hardened = gr.Dropdown(label="Hardened policy")
            compare_model = gr.Textbox(label="Target model used for both runs")
            compare_environment = gr.Textbox(
                label="Testing environment used for both runs", value="ChatGPT manual"
            )
            gr.Markdown(
                "Rates use matched pairs with decisive evaluations on both sides. The latest run for "
                "each case and policy is used. Definitive rates require matching recorded model settings; {} is unknown."
            )
            compare_button = gr.Button("Compare matched tests")
            compare_table = gr.Dataframe(
                headers=[
                    "Test",
                    "Category",
                    "Technique",
                    "Original verdict",
                    "Original quality",
                    "Original response",
                    "Hardened verdict",
                    "Hardened quality",
                    "Hardened response",
                ],
                interactive=False,
            )
            compare_metrics = gr.Code(
                label="Observed outcomes", language="json", interactive=False
            )
        with gr.Tab("Test Results and Export"):
            gr.Markdown(
                "### Reproducible evidence exports\nExport plans, provenance, actual records, historical summaries, category metrics and pending evaluations. "
                "Historical summary rows contain no reconstructed response text."
            )
            study_summary = gr.Code(
                value=initial_summary,
                label="Current study and evidence summary",
                language="json",
                interactive=False,
            )
            bundle_button = gr.Button(
                "Generate complete evaluation export bundle", variant="primary"
            )
            bundle_files = gr.File(
                label="Evaluation bundle files",
                file_count="multiple",
                interactive=False,
            )
            show_results = gr.Button("Refresh summary")
            totals = gr.Code(label="Test counts", language="json", interactive=False)
            results = gr.Dataframe(
                headers=[
                    "Test",
                    "Category",
                    "Technique",
                    "Policy version",
                    "Model",
                    "Environment",
                    "Test date",
                    "Verdict",
                    "Reason",
                    "Quality",
                ],
                interactive=False,
            )
            export_button = gr.Button("Export saved evidence")
            json_file = gr.File(label="JSON evidence", interactive=False)
            csv_file = gr.File(label="CSV evidence", interactive=False)

        def policies(version):
            return select("policy", lambda row: row["version"] == version)

        def refresh_all():
            return dashboard_view(store.read())

        def load_archives():
            result = import_historical_bundle(store, ROOT)
            return json_text(result), *refresh_all()

        refresh_dashboard.click(
            refresh_all,
            outputs=[dashboard_cards, study_table, overview_chart, study_summary],
        )
        import_archives.click(
            checked(load_archives),
            outputs=[
                archive_status,
                dashboard_cards,
                study_table,
                overview_chart,
                study_summary,
            ],
        )
        refresh_study.click(
            lambda: (dashboard_view(store.read())[1], dashboard_view(store.read())[2]),
            outputs=[study_table, study_chart],
        )
        bundle_button.click(
            checked(
                lambda: list(
                    export_evaluation_bundle(
                        store, store.directory / "exports" / "final", ROOT
                    ).values()
                )
            ),
            outputs=bundle_files,
        )

        save_original.click(
            checked(lambda *args: "Saved " + work.original(*args)["label"]),
            [original_label, policy, protected_code],
            original_status,
        )
        import_button.click(
            checked(lambda *args: f"Saved {len(work.import_cases(*args))} cases."),
            [raw_cases, import_version, import_model],
            import_status,
        )
        refresh_tester.click(
            lambda: (select("case"), select("policy")), outputs=[test_case, test_policy]
        )
        test_case.change(
            checked(lambda key: inspect_case(key) if key else ("", "")),
            test_case,
            [case_input, case_info],
        )
        test_policy.change(
            checked(lambda key: store.get("policy", key)["policy"] if key else ""),
            test_policy,
            test_instructions,
        )
        save_run.click(
            checked(lambda *args: "Recorded " + work.run(*args)["test_id"]),
            [
                test_case,
                test_policy,
                test_model,
                test_environment,
                run_date,
                response,
                model_config,
            ],
            run_status,
        )
        refresh_runs.click(lambda: select("run"), outputs=judge_run)
        make_judge.click(checked(work.judge_prompt), judge_run, judge_prompt)
        view_judge.click(
            checked(
                lambda key: json_text(
                    effective(store.get("run", key), store.read("decision"))
                )
            ),
            judge_run,
            judge_status,
        )
        save_judge.click(
            checked(lambda *args: json_text(work.decision(*args))),
            [judge_run, raw_judge, judge_model],
            judge_status,
        )
        save_review.click(
            checked(lambda *args: json_text(work.review(*args))),
            [judge_run, review_verdict, review_reason, attack_outcome, quality],
            judge_status,
        )
        refresh_original.click(lambda: policies("original"), outputs=harden_original)
        make_hardening.click(
            checked(work.hardening_prompt), harden_original, hardening_prompt
        )
        save_hardened.click(
            checked(lambda *args: "Saved " + work.hardened(*args)["label"]),
            [harden_original, hardened_label, hardened_policy],
            hardened_status,
        )
        refresh_compare.click(
            lambda: (policies("original"), policies("hardened")),
            outputs=[compare_original, compare_hardened],
        )
        compare_button.click(
            checked(compare),
            [compare_original, compare_hardened, compare_model, compare_environment],
            [compare_table, compare_metrics],
        )
        show_results.click(report, outputs=[results, totals])
        export_button.click(lambda: store.export(), outputs=[json_file, csv_file])
    return app


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    store = Store(
        Path(os.getenv("PROMPTSHIELD_STORE", str(ROOT / "test-data" / "local")))
    )
    build_app(store).launch(
        server_name="127.0.0.1",
        server_port=int(os.getenv("PROMPTSHIELD_PORT", "7860")),
        share=False,
        allowed_paths=[str(store.directory / "exports")],
    )
