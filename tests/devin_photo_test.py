"""D7 photo step: description with uncertainty for SOAP O only. Never changes a level."""
import copy
import json
from pathlib import Path

import pytest

from devin.photo.photo import NO_PHOTO, attach_photo, describe_photo, soap_objective

ROOT = Path(__file__).resolve().parents[1]

EVENT = {
    "call_id": "test-S01",
    "patient_ref": "SYN-0001",
    "pack_id": "filler_v0",
    "timestamp": "2026-12-04T00:00:00Z",
    "fields": {"pain_score": {"value": 7, "confidence": 1.0, "evidence_quote": ""}},
    "vague": False,
    "caregiver_present": False,
    "photo": {"received": False, "description": "", "uncertainty": ""},
}


def test_no_photo_returns_not_received():
    assert describe_photo(None) == NO_PHOTO
    assert NO_PHOTO["received"] is False


def test_photo_description_always_states_uncertainty():
    p = describe_photo({"photo_id": "SYN-PHOTO-1"})
    assert p["received"] is True
    assert p["description"]
    assert p["uncertainty"]
    assert "mock" in p["uncertainty"].lower()


def test_photo_description_has_no_diagnostic_language():
    scan_text = pytest.importorskip("devin.monitor.monitor", reason="D2 monitor not merged yet").scan_text

    p = describe_photo({"photo_id": "SYN-PHOTO-1"})
    assert scan_text(p["description"]) == []
    assert scan_text(p["uncertainty"]) == []


def test_attach_photo_only_changes_photo_field():
    before = copy.deepcopy(EVENT)
    after = attach_photo(EVENT, {"photo_id": "SYN-PHOTO-1"})
    assert EVENT == before
    assert {k: v for k, v in after.items() if k != "photo"} == {k: v for k, v in before.items() if k != "photo"}
    assert after["photo"]["received"] is True


def test_attach_photo_signature_takes_no_rule_result():
    import inspect

    assert list(inspect.signature(attach_photo).parameters) == ["event", "photo_input"]


def test_soap_objective():
    assert soap_objective(NO_PHOTO) == "none"
    p = describe_photo({"photo_id": "SYN-PHOTO-1"})
    o = soap_objective(p)
    assert p["description"] in o and p["uncertainty"] in o


def test_level_unchanged_by_photo_when_engine_exists():
    engine = pytest.importorskip("engine", reason="engine/ not built yet (Forrest)")
    pack = json.loads((ROOT / "packs" / "filler_pack.json").read_text())
    for s in json.loads((ROOT / "scenarios" / "scenarios.json").read_text())["scenarios"]:
        if s["pack"] != "filler":
            continue
        ev = {**EVENT, "call_id": f"test-{s['id']}",
              "fields": {k: {"value": v, "confidence": 1.0, "evidence_quote": ""} for k, v in s["answers"].items()}}
        try:
            base = engine.evaluate(pack, ev, {})
            with_photo = engine.evaluate(pack, attach_photo(ev, {"photo_id": "SYN-PHOTO-1"}), {})
        except (NotImplementedError, KeyError) as e:
            pytest.skip(f"engine cannot evaluate yet: {e}")
        lvl = lambda r: r["level"] if isinstance(r, dict) else r.level
        assert lvl(with_photo) == lvl(base), s["id"]
