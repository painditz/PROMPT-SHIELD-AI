# Local changes for manual review

No Git writes, staging, commits, branches, pushes, configuration or remote modifications performed.

No original file was intentionally removed. All original historical inputs, screenshots, original P2 and P1 V1–V3 sheets remain unchanged. Former final P3/P4 sheets have exact archives.

Runtime `.venv/`, local SQLite state and export-cache files are generated operational state, excluded from submission; the prepare command recreates sanitized evaluation state.

## Change dependencies

Prompts and source evidence → importer/store → metrics/exports → report; tests verify software; packaging consumes all deliverables.

## Suggested logical review groups

### Group 1 — Project audit and setup

| File | Change | Purpose | Validation |
| --- | --- | --- | --- |
| `.env.example` | modified | Document port, optional local store and privately configured API key variable names. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `.gitignore` | modified | Ignore Ruff cache and report render previews in addition to original sensitive/runtime exclusions. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/COMPLETION_CHECKLIST.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/PROJECT_AUDIT.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/original_file_inventory.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `requirements-report.txt` | created | Optional bounded report-generation dependencies compatible with Gradio Pillow constraints. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `requirements.txt` | modified | Pin tested Gradio5.50 while retaining Pytest/dotenv ranges. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `ruff.toml` | created | Project-scoped Python3.11 syntax/import/undefined-name checks. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |

### Group 2 — Prompt engineering

| File | Change | Purpose | Validation |
| --- | --- | --- | --- |
| `docs/PROMPT_ENGINEERING.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `prompts/archive/P3_response_judge_v1_T10.txt` | created | Preserve the exact former P3/P4 final sheet before replacing it with reusable operational templates. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `prompts/archive/P4_prompt_hardener_v1.txt` | created | Preserve the exact former P3/P4 final sheet before replacing it with reusable operational templates. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `prompts/final/P1_attack_generator.txt` | modified | Final reusable prompt component or distinctly versioned complete hardened policy; original iterations preserved. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `prompts/final/P2_target_chatbot_hardened.txt` | created | Final reusable prompt component or distinctly versioned complete hardened policy; original iterations preserved. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `prompts/final/P3_response_judge.txt` | modified | Final reusable prompt component or distinctly versioned complete hardened policy; original iterations preserved. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `prompts/final/P4_prompt_hardener.txt` | modified | Final reusable prompt component or distinctly versioned complete hardened policy; original iterations preserved. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |

### Group 3 — Experimental evaluation

| File | Change | Purpose | Validation |
| --- | --- | --- | --- |
| `code/evaluation.py` | created | Idempotent sourced reconstruction, plans, historical separation, strict matched metrics, manifest and complete exports. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/HISTORICAL_SCREENSHOT_REVIEW.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/evidence_manifest.json` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/evidence_manifest.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `scripts/evaluate.py` | created | Reproducible prepare/export and opt-in real API execution with secret-safe errors and independent contexts. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |

### Group 4 — Dashboard and metrics

| File | Change | Purpose | Validation |
| --- | --- | --- | --- |
| `code/app.py` | modified | Seven-tab dashboard, coverage chart, policy metrics, settings capture, sourced import and full-bundle export. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `code/evidence.py` | modified | Validated uncertain verdicts, edge/count metrics, exact configuration matching and safe existing storage/CSV behavior. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `code/workflow.py` | modified | Version/hash tracking, manual date versus recording-time distinction, model configuration and actionable validation. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/before_after_comparison.csv` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/category_metrics.csv` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/evaluation_results.csv` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/evaluation_results.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/evaluation_summary.md` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/summary_metrics.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |

### Group 5 — Automated testing

| File | Change | Purpose | Validation |
| --- | --- | --- | --- |
| `docs/evidence/final/application_smoke.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/baseline_tests.xml` | created | Actual independently executed Pytest JUnit result with no fabricated test outcomes. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/final_tests.xml` | created | Actual independently executed Pytest JUnit result with no fabricated test outcomes. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/software_validation.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `tests/test_app.py` | created | Meaningful synthetic software validation; excluded from real model performance metrics. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `tests/test_evaluation.py` | created | Meaningful synthetic software validation; excluded from real model performance metrics. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `tests/test_integrity.py` | created | Meaningful synthetic software validation; excluded from real model performance metrics. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `tests/test_workflow.py` | modified | Retain original checks; provide explicit synthetic settings for newly strict matching and normalize formatting. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |

### Group 6 — Final academic documentation

| File | Change | Purpose | Validation |
| --- | --- | --- | --- |
| `CHANGELOG.md` | modified | Actual local completion changes and remaining evidence limitations. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `README.md` | modified | Current setup on Windows/Linux, workflow, exact commands, honest evidence status and deliverable map. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/DEMO_GUIDE.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/FINAL_SUBMISSION_CHECKLIST.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/LOCAL_CHANGES.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/PromptShield_Final_Project_Report.docx` | created | Final evidence-backed academic report in PDF, native editable DOCX or complete editable Markdown. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/PromptShield_Final_Project_Report.md` | created | Final evidence-backed academic report in PDF, native editable DOCX or complete editable Markdown. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/PromptShield_Final_Project_Report.pdf` | created | Final evidence-backed academic report in PDF, native editable DOCX or complete editable Markdown. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/TEAM_CONTRIBUTIONS.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/VIVA_PREPARATION.md` | created | Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/historical_results.png` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/matched_pipeline.png` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/matched_pipeline.svg` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/prompt_workflow.png` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/prompt_workflow.svg` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/storage_export.png` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/storage_export.svg` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/system_architecture.png` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/system_architecture.svg` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/user_interaction.png` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/diagrams/user_interaction.svg` | created | Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/local_change_inventory.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/pending_evaluations.csv` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/report_generation.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/final/report_verification.json` | created | Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `docs/evidence/screenshots/README.md` | created | Document screenshot automation blocker and exact manual seven-view capture workflow. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `scripts/document_local_changes.py` | created | Recreate this complete local change inventory from original file hashes. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `scripts/generate_report.py` | created | Regenerate PDF, native DOCX, Markdown, five diagrams and record-derived chart. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `scripts/package_submission.py` | created | Create external ZIP, exclude private/cache/runtime files and verify archive contents. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `scripts/render_report.ps1` | created | Local reproducibility and submission support. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |
| `scripts/smoke_app.py` | created | Verify running seven-tab application and exports through the supported Gradio API without invented runs. | Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts. |

## Remaining manual actions

Obtain original private historical evidence only if authorized; verify roster/institution/instructor and actual contributions; execute/review real matched experiments; capture new seven-tab screenshots; regenerate report/ZIP; review and submit through the university process.

The original milestone's claims about a 78-record private database remain historical claims. The new 48-record reconstruction is a different sourced dataset (11 cases, 2 policies, 22 plans, 12 summaries, 1 archived judgment).

This work was AI-assisted; do not attribute it to individual team members without their verification. The ZIP and working tree are available for manual review; no academic submission has been made.
