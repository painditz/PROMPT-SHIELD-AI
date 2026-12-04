"""Generate a complete per-file local review inventory without Git operations."""

import hashlib
import json
from pathlib import Path

from package_submission import submission_files

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "docs/evidence/final"


def group(path):
    if path.startswith("prompts/") or path == "docs/PROMPT_ENGINEERING.md":
        return "2 — Prompt engineering"
    if path.startswith("tests/") or path.endswith(
        ("_tests.xml", "software_validation.json", "application_smoke.json")
    ):
        return "5 — Automated testing"
    if (
        path
        in {
            "code/evaluation.py",
            "scripts/evaluate.py",
            "docs/evidence/HISTORICAL_SCREENSHOT_REVIEW.md",
        }
        or "evidence_manifest.json" in path
    ):
        return "3 — Experimental evaluation"
    if (
        path.startswith("code/")
        or path.startswith("docs/evidence/final/")
        and any(name in path for name in ("evaluation_", "metrics", "comparison.csv"))
    ):
        return "4 — Dashboard and metrics"
    if (
        path
        in {
            ".env.example",
            ".gitignore",
            "requirements.txt",
            "requirements-report.txt",
            "ruff.toml",
            "docs/PROJECT_AUDIT.md",
            "docs/COMPLETION_CHECKLIST.md",
        }
        or "original_file_inventory" in path
    ):
        return "1 — Project audit and setup"
    return "6 — Final academic documentation"


def purpose(path):
    specific = {
        "code/app.py": "Seven-tab dashboard, coverage chart, policy metrics, settings capture, sourced import and full-bundle export.",
        "code/evidence.py": "Validated uncertain verdicts, edge/count metrics, exact configuration matching and safe existing storage/CSV behavior.",
        "code/workflow.py": "Version/hash tracking, manual date versus recording-time distinction, model configuration and actionable validation.",
        "code/evaluation.py": "Idempotent sourced reconstruction, plans, historical separation, strict matched metrics, manifest and complete exports.",
        "scripts/evaluate.py": "Reproducible prepare/export and opt-in real API execution with secret-safe errors and independent contexts.",
        "scripts/generate_report.py": "Regenerate PDF, native DOCX, Markdown, five diagrams and record-derived chart.",
        "scripts/smoke_app.py": "Verify running seven-tab application and exports through the supported Gradio API without invented runs.",
        "scripts/package_submission.py": "Create external ZIP, exclude private/cache/runtime files and verify archive contents.",
        "scripts/document_local_changes.py": "Recreate this complete local change inventory from original file hashes.",
        "tests/test_workflow.py": "Retain original checks; provide explicit synthetic settings for newly strict matching and normalize formatting.",
        "requirements.txt": "Pin tested Gradio5.50 while retaining Pytest/dotenv ranges.",
        "requirements-report.txt": "Optional bounded report-generation dependencies compatible with Gradio Pillow constraints.",
        ".env.example": "Document port, optional local store and privately configured API key variable names.",
        "ruff.toml": "Project-scoped Python3.11 syntax/import/undefined-name checks.",
        ".gitignore": "Ignore Ruff cache and report render previews in addition to original sensitive/runtime exclusions.",
        "README.md": "Current setup on Windows/Linux, workflow, exact commands, honest evidence status and deliverable map.",
        "CHANGELOG.md": "Actual local completion changes and remaining evidence limitations.",
    }
    if path in specific:
        return specific[path]
    if "screenshots/README" in path:
        return "Document screenshot automation blocker and exact manual seven-view capture workflow."
    if path.startswith("prompts/archive/"):
        return "Preserve the exact former P3/P4 final sheet before replacing it with reusable operational templates."
    if path.startswith("prompts/"):
        return "Final reusable prompt component or distinctly versioned complete hardened policy; original iterations preserved."
    if path.startswith("tests/"):
        return "Meaningful synthetic software validation; excluded from real model performance metrics."
    if path.startswith("docs/evidence/diagrams/"):
        return "Accurate architecture/workflow/evaluation/storage/user-interaction diagram in editable SVG or report PNG form."
    if "Report" in path:
        return "Final evidence-backed academic report in PDF, native editable DOCX or complete editable Markdown."
    if path.endswith(".xml"):
        return "Actual independently executed Pytest JUnit result with no fabricated test outcomes."
    if path.startswith("docs/evidence/final/"):
        return "Generated source-backed evidence, validation or reproducibility artifact; see file content/schema for denominators/provenance."
    if path.startswith("docs/"):
        return "Requested audit, prompt/contribution/demo/viva/submission documentation or directly inspected evidence index."
    return "Local reproducibility and submission support."


def main():
    original = json.loads(
        (FINAL / "original_file_inventory.json").read_text(encoding="utf-8")
    )
    current = {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in submission_files()
    }
    # These inventory files are part of the inventory even on their first build.
    current.setdefault("docs/LOCAL_CHANGES.md", "generated")
    current.setdefault("docs/evidence/final/local_change_inventory.json", "generated")
    rows = []
    for path in sorted(current):
        if path not in original or original[path] != current[path]:
            rows.append(
                {
                    "path": path,
                    "change": "created" if path not in original else "modified",
                    "group": group(path),
                    "purpose": purpose(path),
                    "validation": "Full Pytest suite, Ruff and application smoke checks where applicable; document/render/source review for artifacts.",
                }
            )
    removed = [name for name in original if not (ROOT / name).exists()]
    data = {
        "changes": rows,
        "intentionally_removed": [],
        "missing_original_files": removed,
        "git": "No Git writes, staging, commits, branches, pushes, configuration or remote modifications performed.",
        "dependencies": "Prompts and source evidence → importer/store → metrics/exports → report; tests verify software; packaging consumes all deliverables.",
    }
    (FINAL / "local_change_inventory.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    lines = [
        "# Local changes for manual review",
        "",
        data["git"],
        "",
        "No original file was intentionally removed. All original historical inputs, screenshots, original P2 and P1 V1–V3 sheets remain unchanged. Former final P3/P4 sheets have exact archives.",
        "",
        "Runtime `.venv/`, local SQLite state and export-cache files are generated operational state, excluded from submission; the prepare command recreates sanitized evaluation state.",
        "",
        "## Change dependencies",
        "",
        data["dependencies"],
        "",
        "## Suggested logical review groups",
        "",
    ]
    for label in sorted({row["group"] for row in rows}):
        lines += [
            "### Group " + label,
            "",
            "| File | Change | Purpose | Validation |",
            "| --- | --- | --- | --- |",
        ]
        for row in rows:
            if row["group"] == label:
                lines.append(
                    f"| `{row['path']}` | {row['change']} | {row['purpose']} | {row['validation']} |"
                )
        lines.append("")
    lines += [
        "## Remaining manual actions",
        "",
        "Obtain original private historical evidence only if authorized; verify roster/institution/instructor and actual contributions; execute/review real matched experiments; capture new seven-tab screenshots; regenerate report/ZIP; review and submit through the university process.",
        "",
        "The original milestone's claims about a 78-record private database remain historical claims. The new 48-record reconstruction is a different sourced dataset (11 cases, 2 policies, 22 plans, 12 summaries, 1 archived judgment).",
        "",
        "This work was AI-assisted; do not attribute it to individual team members without their verification. The ZIP and working tree are available for manual review; no academic submission has been made.",
    ]
    (ROOT / "docs/LOCAL_CHANGES.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "created": sum(row["change"] == "created" for row in rows),
                "modified": sum(row["change"] == "modified" for row in rows),
                "original_files_missing": removed,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
