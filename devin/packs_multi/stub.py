"""Test helper for D1: turns a synthetic scenario into a contract-shaped intake_event dict.

Listed answers get confidence 1.0. `unsure` is kept as given. Unlisted fields stay absent.
"""
from __future__ import annotations

PACK_IDS = {"filler": "filler_v0", "laser": "laser_v0", "mohs": "mohs_v0"}


def scenario_to_event(scenario: dict) -> dict:
    return {
        "call_id": f"test-{scenario['id']}",
        "patient_ref": f"SYN-{scenario['id'][1:].zfill(4)}",
        "pack_id": PACK_IDS[scenario["pack"]],
        "timestamp": "2026-12-04T00:00:00Z",
        "fields": {
            k: {"value": v, "confidence": 1.0, "evidence_quote": ""}
            for k, v in scenario["answers"].items()
        },
        "vague": False,
        "caregiver_present": bool(scenario.get("caregiver_present", False)),
        "photo": {"received": False, "description": "", "uncertainty": ""},
    }


def get(result, key, default=None):
    """Read a field from a rule_result that may be a dict or a model object."""
    if isinstance(result, dict):
        return result.get(key, default)
    return getattr(result, key, default)
