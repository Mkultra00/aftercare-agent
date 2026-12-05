# D9 mocked wearable trend (display only)

Synthetic data only. Not clinically validated. Not for real patients.

`wearable_for(patient_ref)` returns 24 hourly mocked heart-rate points for a synthetic id (`SYN-####` or `SIM-P#`), or `None` for any other id. Points are deterministic per id. No device or network.

The D3 dashboard (`devin/dashboard/`) picks this up automatically when both are present and draws a sparkline labelled "Mocked wearable data. Display only; does not change the level."

Nothing here reads or changes a level. Trend-aware escalation would be a new rule and needs Dr. Yoo.
