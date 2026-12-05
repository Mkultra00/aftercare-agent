# D5 simulated patients (text only, synthetic)

Synthetic data only. Not clinically validated. Not for real patients. No voice, no telephony.

- `build_patients()`: `SIM-P1`..`SIM-P32` from the 32 scenario cards (card order), plus `SIM-P33`..`SIM-P35`: the prep pack's three personas by behaviour only (talkative on S04, hard of hearing on S10, minimizer on S12). No names; card answers are reused unchanged.
- `run_call(patient)`: the agent side says only the pack's `ask` strings, verbatim, and repeats the same `ask` once after a non-answer. The patient answers only the field asked; fields not on the card get "I'm not sure." Card `pushback_lines` are spoken at the end and never change extracted fields.
- `extract(call)`: contract `intake_event`. Fields with no `ask` (record fields) are copied from the card as a stand-in for the procedure record; unasked record fields stay absent.
- `compare(event, patient)`: matched / wrong / missing / extra_unsure / extra_other vs card `answers`.
- `python -m devin.sim_patients.sim`: one JSON row per patient.

No level is computed here. Asked fields not on a card come back as `"unsure"`, so feeding these events to the engine can raise levels via the vague floor compared with the card.
