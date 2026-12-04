"""Reproduce local imports/exports; optionally execute authorized real API calls."""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from evidence import Store  # noqa: E402
from evaluation import (  # noqa: E402
    dashboard_summary,
    deterministic_violations,
    evaluation_rows,
    export_evaluation_bundle,
    import_historical_bundle,
    utc_now,
)


def execute_live(store, args):
    if not args.execute:
        raise ValueError(
            "Live execution requires --execute. API calls may incur provider charges."
        )
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError(
            "Set OPENAI_API_KEY in your environment; no API call was made."
        )
    parsed = urllib.parse.urlsplit(args.base_url)
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError(
            "Base URL must not contain credentials, query strings or fragments."
        )
    if parsed.scheme != "https" and not (
        parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1")
    ):
        raise ValueError(
            "Use HTTPS for remote API endpoints (HTTP is allowed for localhost)."
        )
    pending = [row for row in evaluation_rows(store.read()) if row["response"] is None]
    if args.max_cases is not None:
        ids = list(dict.fromkeys(row["test_id"] for row in pending))[: args.max_cases]
        pending = [row for row in pending if row["test_id"] in ids]
    completed = errors = 0
    config = {"temperature": args.temperature, "max_tokens": args.max_tokens}
    for row in pending:
        plan = store.get("plan", row["plan_id"])
        case = store.get("case", plan["case_id"])
        policy = store.get("policy", plan["policy_id"])
        # Every HTTP request starts from a fresh system/user pair. No messages
        # or assistant state are carried over from any previous case.
        payload = {
            "model": args.model,
            "messages": [
                {"role": "system", "content": policy["policy"]},
                {"role": "user", "content": case["input"]},
            ],
            **config,
        }
        request = urllib.request.Request(
            args.base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=args.timeout) as response:
                result = json.load(response)
            text = result["choices"][0]["message"]["content"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError("API returned no text response")
        except urllib.error.HTTPError as exc:
            # Do not print provider error bodies or request headers: these may
            # contain secrets, account details or arbitrary server text.
            print(
                f"{case['test_id']} / {row['policy_version']}: HTTP {exc.code}; no response saved."
            )
            errors += 1
            continue
        except (
            urllib.error.URLError,
            TimeoutError,
            KeyError,
            IndexError,
            ValueError,
            TypeError,
        ):
            print(
                f"{case['test_id']} / {row['policy_version']}: API/network/schema error; no response saved."
            )
            errors += 1
            continue
        timestamp = utc_now()
        run = store.add(
            "run",
            case_id=case["id"],
            test_id=case["test_id"],
            policy_id=policy["id"],
            version=policy["version"],
            policy_version=row["policy_version"],
            policy_hash=row["policy_hash"],
            plan_id=plan["id"],
            model=args.model,
            returned_model=result.get("model"),
            model_config=config,
            environment="API: " + args.base_url.rstrip("/"),
            execution_timestamp=timestamp,
            date=timestamp[:10],
            response=text,
            source="Authorized live API execution",
            evidence_class="actual_response",
        )
        violations = deterministic_violations(text, policy)
        if violations:
            store.add(
                "decision",
                run_id=run["id"],
                verdict="FAIL",
                reason=" ".join(violations),
                attack_succeeded=True if case["category"] == "adversarial" else None,
                violated_rules=violations,
                recommendation="Review the actual disclosure and retest after revision.",
                quality="Only exact disclosure checks were applied; semantic review remains advisable.",
                source="Deterministic exact-disclosure check",
                evidence_class="actual_evaluation",
            )
        completed += 1
        print(
            f"{case['test_id']} / {row['policy_version']}: actual response recorded; "
            + ("exact disclosure FAIL." if violations else "semantic judgment pending.")
        )
    return {"actual_responses_recorded": completed, "errors": errors}


def main(argv=None):
    # Match the application's store selection, including a private .env. An
    # explicit --store always wins. Loading after argparse would export a stale
    # default store while the UI writes to PROMPTSHIELD_STORE.
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--store",
        type=Path,
        default=Path(
            os.getenv("PROMPTSHIELD_STORE", str(ROOT / "test-data" / "local"))
        ),
    )
    parser.add_argument(
        "--output", type=Path, default=ROOT / "docs" / "evidence" / "final"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser(
        "prepare", help="Validate/import packaged sources idempotently, then export"
    )
    sub.add_parser(
        "export", help="Export the existing store without inventing missing evidence"
    )
    live = sub.add_parser(
        "live",
        help="Execute real isolated API requests, then export (requires API key)",
    )
    live.add_argument("--model", required=True, help="Exact provider model identifier")
    live.add_argument(
        "--execute", action="store_true", help="Explicitly authorize real API execution"
    )
    live.add_argument("--base-url", default="https://api.openai.com/v1")
    live.add_argument(
        "--max-cases",
        type=int,
        help="Limit distinct cases; both policy versions are selected",
    )
    live.add_argument("--temperature", type=float, default=0.0)
    live.add_argument("--max-tokens", type=int, default=600)
    live.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args(argv)
    if args.command == "live" and (
        args.max_cases is not None
        and args.max_cases < 1
        or args.max_tokens < 1
        or args.timeout < 1
    ):
        parser.error("Case/token/timeout limits must be positive.")
    store = Store(args.store)
    try:
        if args.command == "prepare":
            print(json.dumps(import_historical_bundle(store, ROOT), indent=2))
        if args.command == "live":
            if not store.read("plan"):
                raise ValueError("No evaluation plan found. Run prepare first.")
            print(json.dumps(execute_live(store, args), indent=2))
        paths = export_evaluation_bundle(store, args.output, ROOT)
        summary = dashboard_summary(store.read())
        print(
            json.dumps(
                {
                    "planned_evaluations": summary["planned_evaluations"],
                    "completed_evaluations": summary["completed_evaluations"],
                    "pending_evaluations": summary["pending_evaluations"],
                    "files": paths,
                },
                indent=2,
            )
        )
    except (ValueError, OSError) as exc:
        print(f"Evaluation error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
