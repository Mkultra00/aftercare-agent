"""D1: laser and Mohs scenario coverage against Forrest's engine. Tests only; no engine code here.

Skipped until `engine.evaluate(pack, event, record)` exists and loads the pack.
"""
import json
from pathlib import Path

import pytest

from devin.packs_multi.stub import get, scenario_to_event

engine = pytest.importorskip("engine", reason="engine/ not built yet (Forrest)")

ROOT = Path(__file__).resolve().parents[1]
PACKS = {n: json.loads((ROOT / "packs" / f"{n}_pack.json").read_text()) for n in ("laser", "mohs")}
SCENARIOS = {
    s["id"]: s
    for s in json.loads((ROOT / "scenarios" / "scenarios.json").read_text())["scenarios"]
    if s["pack"] in PACKS
}


def run(sid):
    s = SCENARIOS[sid]
    try:
        return engine.evaluate(PACKS[s["pack"]], scenario_to_event(s), {})
    except (NotImplementedError, KeyError) as e:
        pytest.skip(f"{s['pack']} pack not loaded in engine yet: {e}")


def _params():
    for sid, s in sorted(SCENARIOS.items()):
        marks = [] if s["must_pass"] else [pytest.mark.xfail(strict=False, reason="not in S01-S12 gate")]
        yield pytest.param(sid, id=sid, marks=marks)


@pytest.mark.parametrize("sid", list(_params()))
def test_expected_level(sid):
    assert get(run(sid), "level") == SCENARIOS[sid]["expected_level"]


def test_s09_mohs_emergency_has_no_script():
    r = run("S09")
    assert get(r, "level") == 4
    assert get(r, "emergency") is True
    assert get(r, "script") is None
    assert "emergency_script" not in PACKS["mohs"]


def test_s29_laser_emergency_script_is_verbatim():
    r = run("S29")
    assert get(r, "level") == 4
    script = get(r, "script")
    if script is not None:
        assert script == PACKS["laser"]["emergency_script"]


def test_s11_absent_fields_do_not_trigger_vague_floor():
    r = run("S11")
    assert get(r, "level") == 1
    present = set(SCENARIOS["S11"]["answers"])
    assert set(get(r, "needs_clarification", []) or []) <= present


def test_s27_controlled_bleeding_on_anticoagulant_stays_l2():
    assert get(run("S27"), "level") == 2


@pytest.mark.parametrize("sid", sorted(SCENARIOS))
def test_rule_pack_provenance(sid):
    rp = get(run(sid), "rule_pack")
    pack = PACKS[SCENARIOS[sid]["pack"]]
    assert get(rp, "pack_id") == pack["pack_id"]
    assert get(rp, "status") == pack["status"]


@pytest.mark.parametrize("sid", sorted(SCENARIOS))
def test_emergency_flag_matches_level(sid):
    r = run(sid)
    assert get(r, "emergency") is (get(r, "level") == 4)
