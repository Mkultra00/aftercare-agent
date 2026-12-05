"""D8 de-identified export: synthetic ids only, no free text, no photos."""
import csv
import io
import json
from pathlib import Path

import pytest

from devin.export.export import COLUMNS, ExportError, export_row, to_csv, to_json

ROOT = Path(__file__).resolve().parents[1]
SCEN = {s["id"]: s for s in json.loads((ROOT / "scenarios" / "scenarios.json").read_text())["scenarios"]}
PACK_IDS = {"filler": "filler_v0", "laser": "laser_v0", "mohs": "mohs_v0"}


def event_for(s, ref=None):
    return {
        "call_id": f"test-{s['id']}",
        "patient_ref": ref if ref is not None else f"SYN-{s['id'][1:].zfill(4)}",
        "pack_id": PACK_IDS[s["pack"]],
        "timestamp": "2026-12-04T00:00:00Z",
        "fields": {k: {"value": v, "confidence": 1.0, "evidence_quote": "patient words here"} for k, v in s["answers"].items()},
        "vague": False,
        "caregiver_present": False,
        "photo": {"received": True, "description": "free text", "uncertainty": "free text"},
    }


RESULT = {"call_id": "x", "level": 4, "fired_rules": ["M-E1"], "reasons": ["free text reason"],
          "evidence": ["Clinical judgment."], "modifiers_applied": [], "needs_clarification": [],
          "emergency": True, "rule_pack": {"pack_id": "mohs_v0", "version": "v0", "status": "x"}}


def test_row_has_only_allowed_columns_and_values():
    s = SCEN["S09"]
    row = export_row(RESULT, event_for(s), s["fitzpatrick"])
    assert list(row) == COLUMNS
    assert row == {"patient_ref": "SYN-0009", "pack_id": "mohs_v0", "level": 4,
                   "fired_rules": ["M-E1"], "fitzpatrick": "II", "days_since": 0}


def test_no_free_text_or_photo_leaks():
    s = SCEN["S09"]
    out = to_json([export_row(RESULT, event_for(s), s["fitzpatrick"])]) + to_csv([export_row(RESULT, event_for(s), s["fitzpatrick"])])
    for leak in ("patient words here", "free text", "Clinical judgment", s["opening_statement"]):
        assert leak not in out


@pytest.mark.parametrize("ref", ["Jane Doe", "555-0100", "SYN-12", "P-0001", ""])
def test_rejects_non_synthetic_ids(ref):
    with pytest.raises(ExportError):
        export_row(RESULT, event_for(SCEN["S09"], ref=ref))


def test_accepts_sim_patient_ids():
    assert export_row(RESULT, event_for(SCEN["S09"], ref="SIM-P3"))["patient_ref"] == "SIM-P3"


def test_rejects_free_text_in_fired_rules():
    with pytest.raises(ExportError):
        export_row({**RESULT, "fired_rules": ["bleeding is bad"]}, event_for(SCEN["S09"]))


@pytest.mark.parametrize("bad", [5, -1, None, "4"])
def test_rejects_bad_level(bad):
    with pytest.raises(ExportError):
        export_row({**RESULT, "level": bad}, event_for(SCEN["S09"]))


def test_rejects_bad_fitzpatrick():
    with pytest.raises(ExportError):
        export_row(RESULT, event_for(SCEN["S09"]), "dark")


def test_days_since_per_pack_and_absent():
    for sid, s in SCEN.items():
        row = export_row({**RESULT, "fired_rules": []}, event_for(s), s["fitzpatrick"])
        days_key = {"filler": "days_since_injection", "laser": "days_since_treatment", "mohs": "days_since_surgery"}[s["pack"]]
        assert row["days_since"] == (s["answers"].get(days_key) if isinstance(s["answers"].get(days_key), (int, float)) else None), sid


def test_csv_round_trip():
    rows = [export_row(RESULT, event_for(SCEN["S09"]), "II"), export_row({**RESULT, "fired_rules": [], "level": 1}, event_for(SCEN["S11"]))]
    parsed = list(csv.DictReader(io.StringIO(to_csv(rows))))
    assert [list(r) for r in parsed] == [COLUMNS, COLUMNS]
    assert parsed[0]["fired_rules"] == "M-E1" and parsed[1]["fired_rules"] == ""
    assert parsed[1]["fitzpatrick"] == ""


def test_all_pack_rule_ids_are_exportable():
    for n in ("filler", "laser", "mohs"):
        pack = json.loads((ROOT / "packs" / f"{n}_pack.json").read_text())
        ids = [r["id"] for r in pack["rules"]]
        export_row({**RESULT, "fired_rules": ids}, event_for(next(s for s in SCEN.values() if s["pack"] == n)))
