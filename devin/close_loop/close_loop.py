"""Close the loop (D4): append-only clinician action log on a clinician_alert. Log only.

No action changes the alert's level. No message is sent to the patient: no pack has approved
relay text, so patient relay stays blocked until Jane adds verbatim wording to a pack.
"""
from __future__ import annotations

import copy
from datetime import datetime, timezone

ACTIONS = ("call_patient", "bring_in_today", "dismiss_with_note")
REASONS = ("reached_patient_expected_course", "reviewed_photo", "other")
STATUS_AFTER = {"call_patient": "acknowledged", "bring_in_today": "acknowledged", "dismiss_with_note": "closed"}
PATIENT_RELAY_ENABLED = False


class ActionError(ValueError):
    pass


def record_action(alert: dict, action: str, reason: str, note: str, by: str, at: str | None = None) -> dict:
    """Return a copy of the alert with one entry appended to clinician_action_log."""
    if action not in ACTIONS:
        raise ActionError(f"unknown action: {action!r}")
    if reason not in REASONS:
        raise ActionError(f"unknown reason: {reason!r}")
    if not by or not by.strip():
        raise ActionError("by is required")
    if (action == "dismiss_with_note" or reason == "other") and not (note or "").strip():
        raise ActionError("a note is required for dismiss_with_note and for reason 'other'")
    if alert.get("status") == "closed":
        raise ActionError("alert is closed")
    out = copy.deepcopy(alert)
    out.setdefault("clinician_action_log", []).append({
        "action": action,
        "reason": reason,
        "note": note or "",
        "by": by,
        "at": at or datetime.now(timezone.utc).isoformat(),
        "rule_level_unchanged": True,
    })
    out["status"] = STATUS_AFTER[action]
    assert out["level"] == alert["level"]
    return out


def log_is_append_only(before: dict, after: dict) -> bool:
    """True if `after` keeps the level and every earlier log entry unchanged."""
    old = before.get("clinician_action_log", [])
    new = after.get("clinician_action_log", [])
    return after.get("level") == before.get("level") and new[: len(old)] == old and len(new) >= len(old)
