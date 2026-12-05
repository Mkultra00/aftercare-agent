"""Unreachable-patient notice (D6). Reads an already-recorded call outcome only.

Nothing here places, retries, schedules or transfers anything. No level is assigned:
Jane has not set one for an unreachable patient.
"""
from __future__ import annotations

UNREACHABLE_OUTCOMES = ("no_answer",)
NOTICE = "Patient unreachable"


def unreachable_notice(outcome: dict) -> dict | None:
    """Return a clinician notice for a recorded `no_answer` outcome, else None."""
    if outcome.get("outcome") not in UNREACHABLE_OUTCOMES:
        return None
    return {
        "call_id": outcome.get("call_id", ""),
        "patient_ref": outcome.get("patient_ref", ""),
        "recorded_at": outcome.get("recorded_at", ""),
        "notice": NOTICE,
        "level": None,
        "level_note": "No level assigned for an unreachable patient until Dr. Yoo sets one.",
    }
