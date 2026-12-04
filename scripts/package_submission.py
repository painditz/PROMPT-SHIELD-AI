"""Build and verify a clean, reproducible submission outside the project tree."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".vscode",
    "node_modules",
    "private",
    "credentials",
    "secrets",
    "report-preview",
    "tmp",
}
EXCLUDED_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".log",
    ".tmp",
    ".temp",
    ".bak",
    ".key",
    ".pem",
    ".pfx",
    ".p12",
    ".sqlite",
    ".sqlite3",
    ".db",
    ".zip",
}
REQUIRED = [
    "code/app.py",
    "code/evaluation.py",
    "requirements.txt",
    "README.md",
    "docs/PromptShield_Final_Project_Report.pdf",
    "docs/PromptShield_Final_Project_Report.docx",
    "docs/PromptShield_Final_Project_Report.md",
    "docs/LOCAL_CHANGES.md",
    "docs/FINAL_SUBMISSION_CHECKLIST.md",
    "docs/evidence/final/summary_metrics.json",
    "docs/evidence/final/pending_evaluations.csv",
    "scripts/evaluate.py",
]


def submission_files(root=ROOT):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        if relative.parts[:2] == ("test-data", "local"):
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            continue
        if path.suffix.lower() in EXCLUDED_SUFFIXES or path.name in {
            "Thumbs.db",
            ".DS_Store",
        }:
            continue
        if path.name.endswith((".sqlite3-wal", ".sqlite3-shm", ".db-wal", ".db-shm")):
            continue
        yield path


def build_archive(destination):
    destination = Path(destination).resolve()
    if destination.is_relative_to(ROOT):
        raise ValueError("Submission ZIP must be outside the project directory.")
    missing = [name for name in REQUIRED if not (ROOT / name).is_file()]
    if missing:
        raise ValueError("Missing deliverables: " + ", ".join(missing))
    files = list(submission_files())
    with ZipFile(destination, "w", ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            archive.write(path, Path("PromptSentinels") / path.relative_to(ROOT))
    with ZipFile(destination) as archive:
        corrupt = archive.testzip()
        if corrupt:
            raise ValueError(f"ZIP verification failed: {corrupt}")
        names = set(archive.namelist())
        assert all("PromptSentinels/" + name in names for name in REQUIRED)
        assert not any(
            "/test-data/local/" in name or "/.venv/" in name or "/.git/" in name
            for name in names
        )
    return {
        "archive": str(destination),
        "files": len(files),
        "bytes": destination.stat().st_size,
        "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        "integrity": "All compressed members verified; required deliverables present",
        "database_note": "Runtime databases excluded; prepare command reconstructs sanitized evidence from included sources.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT.parent / "PromptSentinels_Completed_Project.zip",
    )
    args = parser.parse_args()
    print(json.dumps(build_archive(args.output), indent=2))


if __name__ == "__main__":
    main()
