# Close the loop (D4), log only

- `record_action(alert, action, reason, note, by, at=None)` returns a copy of the `clinician_alert` with one entry appended to `clinician_action_log` (`rule_level_unchanged: true`). Status: `call_patient` and `bring_in_today` set `acknowledged`; `dismiss_with_note` sets `closed`.
- `log_is_append_only(before, after)` checks that the level and earlier entries are unchanged.

The level never changes. No patient message is sent (`PATIENT_RELAY_ENABLED = False`): no pack has approved relay text yet [Jane].
