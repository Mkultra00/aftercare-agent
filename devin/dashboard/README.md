# D3 clinician dashboard (synthetic)

Synthetic data only. Not clinically validated. Not for real patients.

```
python -m devin.dashboard.server 8765   # http://127.0.0.1:8765, stdlib only
```

- Alerts sorted by level (highest first), then oldest first within a level.
- Level shown as word and color (`L4 Emergency`), never color alone. Words come from the pack's level text.
- Status filter: open, acknowledged, closed.
- Mohs L4 shows "No approved emergency script for this pack."
- SOAP and rule-pack provenance banner per alert.

Until the engine exists, `placeholder_alerts()` builds one contract-shaped alert per scenario card from the card's `expected_level`, with no rules fired, labelled "Placeholder ... not engine output". Swap in engine `build_alert` output later; `view()` only adds display fields and never changes level or status. Clinician actions (D4) are not wired in yet.
