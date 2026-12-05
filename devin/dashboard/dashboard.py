"""D3 clinician dashboard data: alerts sorted by level then time, level shown as word and color.

Until the engine exists, `placeholder_alerts()` builds one contract-shaped clinician_alert per
scenario card from the card's expected level. These are labelled as placeholders, fire no rules
and are replaced by engine output later. Nothing here computes or changes a level.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_FILES = {"filler": "filler_pack.json", "laser": "laser_pack.json", "mohs": "mohs_pack.json"}

LEVEL_WORDS = {0: "Routine", 1: "Monitor", 2: "Callback", 3: "Urgent", 4: "Emergency"}
LEVEL_COLORS = {0: "#166534", 1: "#1D4ED8", 2: "#854D0E", 3: "#B45309", 4: "#B91C1C"}
STATUSES = ("open", "acknowledged", "closed")
NO_SCRIPT = "No approved emergency script for this pack."
PLACEHOLDER = "Placeholder from scenario card expected level, not engine output."

try:
    from devin.wearable.wearable import wearable_for
except ImportError:  # D9 not present
    wearable_for = None


def load_pack(pack: str) -> dict:
    return json.loads((ROOT / "packs" / PACK_FILES[pack]).read_text())


def load_scenarios() -> list[dict]:
    return json.loads((ROOT / "scenarios" / "scenarios.json").read_text())["scenarios"]


def placeholder_alerts(start: str = "2026-12-04T18:00:00+00:00") -> list[dict]:
    t0 = datetime.fromisoformat(start)
    packs = {k: load_pack(k) for k in PACK_FILES}
    alerts = []
    for i, card in enumerate(load_scenarios()):
        pack = packs[card["pack"]]
        level = int(card["expected_level"])
        alerts.append({
            "call_id": f"placeholder-{card['id']}",
            "patient_ref": f"SYN-{card['id'][1:].zfill(4)}",
            "created_at": (t0 + timedelta(minutes=7 * i)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
            "level": level,
            "headline": f"{pack['title']} ({card['id']} placeholder)",
            "soap": {
                "S": card["opening_statement"],
                "O": "none",
                "A": "No rules evaluated. " + PLACEHOLDER,
                "P": pack["engine"]["levels"][str(level)],
            },
            "audio_ref": "",
            "actions": ["call_patient", "bring_in_today", "dismiss_with_note"],
            "status": "open",
            "rule_pack": {"pack_id": pack["pack_id"], "version": pack["pack_id"].rsplit("_", 1)[-1], "status": pack["status"]},
            "fired_rules": [],
            "to_confirm": [],
            "clinician_action_log": [],
            "placeholder": True,
        })
    return alerts


def sort_alerts(alerts: list[dict]) -> list[dict]:
    """Highest level first; within a level, oldest first (longest waiting)."""
    return sorted(alerts, key=lambda a: (-int(a["level"]), a.get("created_at", "")))


def emergency_note(alert: dict, pack: dict) -> str | None:
    if int(alert["level"]) == 4 and not pack.get("emergency_script"):
        return NO_SCRIPT
    return None


def view(alerts: list[dict]) -> list[dict]:
    """Display rows. Adds word, color and notes; never alters level or status."""
    packs = {load_pack(k)["pack_id"]: load_pack(k) for k in PACK_FILES}
    rows = []
    for a in sort_alerts(alerts):
        level = int(a["level"])
        row = dict(a)
        row["level_word"] = LEVEL_WORDS[level]
        row["level_color"] = LEVEL_COLORS[level]
        row["emergency_note"] = emergency_note(a, packs[a["rule_pack"]["pack_id"]])
        if wearable_for is not None:
            row["wearable"] = wearable_for(a.get("patient_ref", ""))
        rows.append(row)
    return rows
