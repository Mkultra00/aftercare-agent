# D5 simulated patients (text only, synthetic)

Synthetic data only. Not clinically validated. Not for real patients. No voice, no telephony.

- `build_patients()`: `SIM-P1`..`SIM-P32` from the 32 scenario cards (card order), plus `SIM-P33`..`SIM-P35`: the prep pack's three personas by behaviour only (talkative on S04, hard of hearing on S10, minimizer on S12). No names; card answers are reused unchanged.
- `run_call(patient)`: the agent asks only the card's fields, using the pack's `ask` strings verbatim, and repeats the same `ask` once after a non-answer or "not sure". Card `pushback_lines` are spoken at the end and never change extracted fields.
- `extract(call)`: contract `intake_event`; `vague` is true when a field used by a level 3 or 4 rule is still "unsure". Fields with no `ask` (record fields) are copied from the card as a stand-in for the procedure record; unasked record fields stay absent.
- `compare(event, patient)`: matched / wrong / missing / extra_unsure / extra_other vs card `answers`.
- `python -m devin.sim_patients.sim`: one JSON row per patient.

No level is computed here. Fields not on a card are never asked and stay absent (Frank's decision, option B), so the event matches the card.
