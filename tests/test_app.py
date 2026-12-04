"""Build the actual seven-tab UI with an isolated synthetic/packaged store."""

from pathlib import Path

import pytest

pytest.importorskip("gradio")

from app import build_app, dashboard_view  # noqa: E402
from evidence import Store  # noqa: E402
from evaluation import import_historical_bundle  # noqa: E402


def test_seven_tab_application_and_pending_dashboard(tmp_path):
    store = Store(tmp_path)
    import_historical_bundle(store, Path(__file__).resolve().parents[1])
    app = build_app(store)
    tabs = [
        component["props"].get("label")
        for component in app.config["components"]
        if component["type"] == "tabitem"
    ]
    assert tabs == [
        "Overview",
        "Attack Generator",
        "Target Chatbot Tester",
        "Response Judge",
        "Prompt Hardener",
        "Before/After Comparison",
        "Test Results and Export",
    ]
    cards, table, _, _ = dashboard_view(store.read())
    assert "22" in cards
    assert len(table) == 2 and all(row[2] == 0 and row[6] == 11 for row in table)
    assert all(row[7:] == ["N/A"] * 4 for row in table)
