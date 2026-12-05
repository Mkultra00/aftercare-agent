import json
from pathlib import Path

from devin.packs_multi.stub import scenario_to_event

ROOT = Path(__file__).resolve().parents[1]
SCEN = {s["id"]: s for s in json.loads((ROOT / "scenarios" / "scenarios.json").read_text())["scenarios"]}


def test_unlisted_fields_stay_absent():
    ev = scenario_to_event(SCEN["S11"])
    assert set(ev["fields"]) == set(SCEN["S11"]["answers"])


def test_listed_answers_have_full_confidence_and_keep_unsure():
    for s in SCEN.values():
        ev = scenario_to_event(s)
        for k, v in s["answers"].items():
            assert ev["fields"][k] == {"value": v, "confidence": 1.0, "evidence_quote": ""}


def test_ids_are_synthetic_and_pack_ids_match():
    ev = scenario_to_event(SCEN["S09"])
    assert ev["patient_ref"] == "SYN-0009"
    assert ev["pack_id"] == "mohs_v0"
