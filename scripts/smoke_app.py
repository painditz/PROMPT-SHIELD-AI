"""Check the running seven-tab app through its supported Gradio API.

Uses only packaged inputs and read-only/duplicate-safe callbacks. It does not
save invented model responses or judgments. Start code/app.py first.
"""

import argparse
import json
from pathlib import Path
from urllib.request import urlopen

from gradio_client import Client

ROOT = Path(__file__).resolve().parents[1]


def smoke(url):
    with urlopen(url.rstrip("/") + "/config", timeout=20) as response:
        config = json.load(response)
    components = {component["id"]: component for component in config["components"]}
    tabs = [
        component["props"]["label"]
        for component in config["components"]
        if component["type"] == "tabitem"
    ]
    assert len(tabs) == 7, tabs
    client = Client(url, verbose=False, download_files=False, analytics_enabled=False)

    def button(label):
        ids = {
            key
            for key, value in components.items()
            if value["type"] == "button" and value["props"].get("value") == label
        }
        matches = [
            item
            for item in config["dependencies"]
            if any(target[0] in ids for target in item.get("targets", []))
        ]
        assert len(matches) == 1, label
        return "/" + matches[0]["api_name"]

    def call(label, *args):
        return client.predict(*args, api_name=button(label))

    cards, table, chart, raw = call("Refresh dashboard")
    summary = json.loads(raw)
    assert summary["test_cases"] == 11 and summary["planned_evaluations"] == 22
    imported = call("Load packaged evidence and evaluation plan")
    assert json.loads(imported[0])["created"] == 0
    assert any(
        component["type"] == "textbox"
        and "Attack Generator" in str(component["props"].get("label"))
        for component in config["components"]
    )
    choices = call("Load saved cases and policies")
    assert len(choices[0]["choices"]) == 11 and len(choices[1]["choices"]) == 2
    assert call("Load saved responses")["choices"] == []
    originals = call("Load original policies")["choices"]
    original_id = originals[0][1]
    hardening = call("Build defensive hardening prompt", original_id)
    assert '"observations": []' in hardening and "DEMO-4729" in hardening
    policies = call("Load policy versions")
    hardened_id = policies[1]["choices"][0][1]
    rows, metrics = call(
        "Compare matched tests",
        original_id,
        hardened_id,
        "unrecorded",
        "ChatGPT manual",
    )
    assert rows["data"] == []
    assert json.loads(metrics)["Original"]["attack_success_rate"] == "N/A"
    rows, totals = call("Refresh summary")
    assert json.loads(totals)["Recorded responses"] == 0
    files = call("Generate complete evaluation export bundle")
    assert len(files) == 8
    return {
        "url": url,
        "startup": "HTTP config and Gradio API verified",
        "tabs": tabs,
        "callbacks": "dashboard; idempotent import; input templates; case/policy selectors; empty judge; hardener; matched comparison; report; eight-file export",
        "evaluation_summary": summary,
        "invented_runs_saved": 0,
        "screenshots": "Unavailable: browser host missing and Computer Use URL confidence guard stopped capture",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:7860")
    args = parser.parse_args()
    result = smoke(args.url)
    path = ROOT / "docs/evidence/final/application_smoke.json"
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                key: value
                for key, value in result.items()
                if key != "evaluation_summary"
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
