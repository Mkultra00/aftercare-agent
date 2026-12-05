"""D3 dashboard: sort order, word + color per level, placeholders labelled, levels untouched."""
import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from devin.dashboard.dashboard import (
    LEVEL_COLORS, LEVEL_WORDS, NO_SCRIPT, PLACEHOLDER, STATUSES,
    load_pack, load_scenarios, placeholder_alerts, sort_alerts, view,
)
from devin.dashboard.server import Handler

CONTRACT_KEYS = {"call_id", "level", "headline", "soap", "audio_ref", "actions", "status",
                 "rule_pack", "fired_rules", "to_confirm", "clinician_action_log"}


def test_one_placeholder_per_card_with_card_level():
    alerts = placeholder_alerts()
    cards = load_scenarios()
    assert len(alerts) == len(cards) == 32
    for a, c in zip(alerts, cards):
        assert a["level"] == c["expected_level"]
        assert a["placeholder"] is True and a["fired_rules"] == []
        assert PLACEHOLDER in a["soap"]["A"]
        assert CONTRACT_KEYS <= set(a)
        assert a["status"] in STATUSES
        assert a["patient_ref"].startswith("SYN-")


def test_plan_is_verbatim_pack_level_text():
    for a in placeholder_alerts():
        pack = next(load_pack(k) for k in ("filler", "laser", "mohs") if load_pack(k)["pack_id"] == a["rule_pack"]["pack_id"])
        assert a["soap"]["P"] == pack["engine"]["levels"][str(a["level"])]
        assert a["rule_pack"]["status"] == pack["status"]


def test_level_words_come_from_pack_level_text():
    levels = load_pack("filler")["engine"]["levels"]
    for n, word in LEVEL_WORDS.items():
        assert word.lower() in levels[str(n)].lower()
    assert len(set(LEVEL_COLORS.values())) == 5


def test_sorted_by_level_then_oldest_first():
    alerts = [
        {"level": 2, "created_at": "2026-12-04T10:00:00Z", "id": "a"},
        {"level": 4, "created_at": "2026-12-04T12:00:00Z", "id": "b"},
        {"level": 4, "created_at": "2026-12-04T09:00:00Z", "id": "c"},
        {"level": 0, "created_at": "2026-12-04T08:00:00Z", "id": "d"},
    ]
    assert [a["id"] for a in sort_alerts(alerts)] == ["c", "b", "a", "d"]


def test_view_never_changes_level_or_status():
    alerts = placeholder_alerts()
    alerts[0]["status"] = "acknowledged"
    alerts[1]["status"] = "closed"
    rows = view(alerts)
    before = {a["call_id"]: (a["level"], a["status"]) for a in alerts}
    assert {r["call_id"]: (r["level"], r["status"]) for r in rows} == before
    for r in rows:
        assert r["level_word"] == LEVEL_WORDS[r["level"]] and r["level_color"] == LEVEL_COLORS[r["level"]]
    levels = [r["level"] for r in rows]
    assert levels == sorted(levels, reverse=True)


def test_mohs_l4_shows_no_script_note_only_for_mohs():
    rows = {r["call_id"]: r for r in view(placeholder_alerts())}
    assert rows["placeholder-S09"]["level"] == 4
    assert rows["placeholder-S09"]["emergency_note"] == NO_SCRIPT
    assert rows["placeholder-S01"]["emergency_note"] is None
    assert rows["placeholder-S29"]["emergency_note"] is None


@pytest.fixture()
def server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_server_serves_page_and_alerts(server):
    page = urllib.request.urlopen(server + "/").read().decode()
    assert "Synthetic data only" in page
    data = json.loads(urllib.request.urlopen(server + "/api/alerts").read())
    assert len(data) == 32 and data[0]["level"] == 4
