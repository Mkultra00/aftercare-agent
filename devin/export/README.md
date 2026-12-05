# De-identified adverse-event export (D8)

Demo of the data layer. Synthetic ids only (`SYN-####`, `SIM-P#`); no free text, no photos.

- `export_row(rule_result, intake_event, fitzpatrick=None)` → `patient_ref, pack_id, level, fired_rules, fitzpatrick, days_since`. Raises `ExportError` on a non-synthetic id, a non-rule-id string in `fired_rules`, a level outside 0–4, or a Fitzpatrick value outside I–VI.
- `to_json(rows)`, `to_csv(rows)` (`fired_rules` joined with `;`).

Reasons, evidence quotes, transcripts, photo descriptions and opening statements are never exported.
