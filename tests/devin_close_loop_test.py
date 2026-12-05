"""D4 close the loop: append-only action log, level never changes, no patient relay."""
import pytest

from devin.close_loop.close_loop import (
    PATIENT_RELAY_ENABLED, ActionError, log_is_append_only, record_action,
)

ALERT = {
    "call_id": "test-S01", "level": 4, "headline": "synthetic", "status": "open",
    "soap": {"S": "", "O": "none", "A": "", "P": ""}, "actions": ["call_patient", "bring_in_today", "dismiss_with_note"],
    "rule_pack": {"pack_id": "filler_v0", "version": "v0", "status": "x"}, "fired_rules": [], "to_confirm": [],
    "clinician_action_log": [],
}


@pytest.mark.parametrize("action,reason,note", [
    ("call_patient", "reached_patient_expected_course", ""),
    ("bring_in_today", "reviewed_photo", ""),
    ("dismiss_with_note", "reached_patient_expected_course", "Reached patient; expected course."),
])
def test_level_unchanged_after_every_action(action, reason, note):
    for level in range(5):
        a = {**ALERT, "level": level}
        out = record_action(a, action, reason, note, by="SIM-CLIN1", at="2026-12-04T22:00:00Z")
        assert out["level"] == level
        assert out["clinician_action_log"][-1]["rule_level_unchanged"] is True
        assert log_is_append_only(a, out)


def test_input_alert_not_mutated():
    before = {**ALERT, "clinician_action_log": []}
    record_action(before, "call_patient", "other", "left note", by="SIM-CLIN1")
    assert before["clinician_action_log"] == [] and before["status"] == "open"


def test_status_transitions():
    a = record_action(ALERT, "call_patient", "reached_patient_expected_course", "", by="SIM-CLIN1")
    assert a["status"] == "acknowledged"
    b = record_action(a, "dismiss_with_note", "other", "done", by="SIM-CLIN1")
    assert b["status"] == "closed" and len(b["clinician_action_log"]) == 2
    assert log_is_append_only(a, b)
    with pytest.raises(ActionError):
        record_action(b, "call_patient", "other", "again", by="SIM-CLIN1")


@pytest.mark.parametrize("kwargs", [
    {"action": "lower_level", "reason": "other", "note": "x", "by": "SIM-CLIN1"},
    {"action": "call_patient", "reason": "felt_fine", "note": "x", "by": "SIM-CLIN1"},
    {"action": "call_patient", "reason": "other", "note": "", "by": "SIM-CLIN1"},
    {"action": "dismiss_with_note", "reason": "reviewed_photo", "note": " ", "by": "SIM-CLIN1"},
    {"action": "call_patient", "reason": "reviewed_photo", "note": "", "by": ""},
])
def test_rejects_invalid_actions(kwargs):
    with pytest.raises(ActionError):
        record_action(ALERT, **kwargs)


def test_detects_edited_log_or_level():
    a = record_action(ALERT, "call_patient", "reviewed_photo", "", by="SIM-CLIN1")
    b = record_action(a, "bring_in_today", "reviewed_photo", "", by="SIM-CLIN1")
    tampered = {**b, "clinician_action_log": [{**b["clinician_action_log"][0], "note": "edited"}] + b["clinician_action_log"][1:]}
    assert not log_is_append_only(a, tampered)
    assert not log_is_append_only(a, {**b, "level": 1})


def test_patient_relay_blocked():
    assert PATIENT_RELAY_ENABLED is False
