# Unreachable-patient notice (D6)

`unreachable_notice(outcome)` reads an already-recorded outcome (`{"call_id", "patient_ref", "outcome", "recorded_at"}`) and returns a clinician notice "Patient unreachable" for `no_answer`, else `None`.

`level` is always `None` until Jane sets one. No code here places, retries, schedules or transfers calls.
