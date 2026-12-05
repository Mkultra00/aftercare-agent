"""D5 simulated patients: synthetic ids, verbatim pack asks, extraction vs card answers."""
import ast
import re
from pathlib import Path

import pytest

from devin.sim_patients.sim import (
    HARD_OF_HEARING, MINIMIZER, NON_ANSWER, TALKATIVE, UNSURE,
    UNSURE_TEXT, build_patients, compare, extract, high_level_fields, load_pack, load_scenarios, run_call,
)

ROOT = Path(__file__).resolve().parents[1]
PATIENTS = build_patients()
IDS = [p.sim_id for p in PATIENTS]


def test_one_patient_per_card_plus_three_personas():
    assert len(PATIENTS) == len(load_scenarios()) + 3 == 35
    assert IDS == [f"SIM-P{i}" for i in range(1, 36)]
    assert [p.behaviour for p in PATIENTS[-3:]] == [TALKATIVE, HARD_OF_HEARING, MINIMIZER]


def test_no_persona_names_in_source():
    src = "".join(f.read_text() for f in (ROOT / "devin" / "sim_patients").glob("*") if f.is_file())
    assert not re.search(r"Maria|Okafor|Dana", src)


@pytest.mark.parametrize("p", PATIENTS, ids=IDS)
def test_agent_says_only_verbatim_pack_asks(p):
    asks = {f["ask"] for f in load_pack(p.pack)["fields"] if f.get("ask")}
    agent = [t["text"] for t in run_call(p).transcript if t["role"] == "agent"]
    assert agent and all(t in asks for t in agent)


@pytest.mark.parametrize("p", PATIENTS, ids=IDS)
def test_extraction_matches_card(p):
    event = extract(run_call(p))
    r = compare(event, p)
    assert r["matched"] == sorted(p.answers)
    assert not (r["wrong"] or r["missing"] or r["extra_other"])
    assert event["patient_ref"] == p.sim_id
    assert event["pack_id"] == load_pack(p.pack)["pack_id"]


@pytest.mark.parametrize("p", PATIENTS, ids=IDS)
def test_unasked_record_fields_stay_absent(p):
    event = extract(run_call(p))
    for f in load_pack(p.pack)["fields"]:
        if not f.get("ask") and f["id"] not in p.answers:
            assert f["id"] not in event["fields"]


@pytest.mark.parametrize("p", PATIENTS, ids=IDS)
def test_only_card_fields_asked_or_extracted(p):
    call = run_call(p)
    assert {t["field"] for t in call.transcript if t["role"] == "agent"} <= set(p.answers)
    assert set(extract(call)["fields"]) == set(p.answers)


def test_event_has_contract_keys():
    event = extract(run_call(PATIENTS[0]))
    assert set(event) == {"call_id", "patient_ref", "pack_id", "timestamp", "fields", "vague", "caregiver_present", "photo"}
    assert all(set(v) == {"value", "confidence", "evidence_quote"} for v in event["fields"].values())


@pytest.mark.parametrize("behaviour", [HARD_OF_HEARING, MINIMIZER])
def test_non_answer_gets_one_verbatim_repeat(behaviour):
    p = next(x for x in PATIENTS if x.behaviour == behaviour)
    t = run_call(p).transcript[1:]
    agent_idx = [i for i, x in enumerate(t) if x["role"] == "agent"]
    firsts = [i for i in agent_idx if i == 0 or t[i - 2]["field"] != t[i]["field"]]
    for i in firsts:
        ask1, reply1, ask2 = t[i], t[i + 1], t[i + 2]
        assert ask1["text"] == ask2["text"]
        assert reply1["text"] == NON_ANSWER[behaviour]


def test_persona_reuses_card_unchanged():
    by_source = {p.source: p for p in PATIENTS if p.behaviour is None}
    for p in PATIENTS[-3:]:
        base = by_source[p.source]
        assert (p.answers, p.pack, p.fitzpatrick) == (base.answers, base.pack, base.fitzpatrick)
        assert extract(run_call(p))["fields"].keys() == extract(run_call(base))["fields"].keys()


@pytest.mark.parametrize("p", [x for x in PATIENTS if x.pushback_lines], ids=lambda x: x.sim_id)
def test_pushback_spoken_but_never_changes_fields(p):
    from dataclasses import replace
    call = run_call(p)
    spoken = [t["text"] for t in call.transcript if t["role"] == "patient"]
    assert all(line in spoken for line in p.pushback_lines)
    quiet = extract(run_call(replace(p, pushback_lines=())))["fields"]
    assert {k: v["value"] for k, v in extract(call)["fields"].items()} == {k: v["value"] for k, v in quiet.items()}


def test_pushback_cards_exist():
    assert {p.source for p in PATIENTS if p.pushback_lines} >= {"S31", "S32"}


def _code_without_docstrings(src):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
    return ast.unparse(tree)


def test_no_telephony_or_voice_code():
    forbidden = re.compile(r"twilio|vonage|plivo|elevenlabs|\bdial|transfer|\b911\b|tel:|sip:|phone_number|requests|http", re.I)
    for f in (ROOT / "devin" / "sim_patients").glob("*.py"):
        code = _code_without_docstrings(f.read_text())
        assert not forbidden.search(code), f"{f.name}: {forbidden.search(code).group(0)}"


@pytest.mark.parametrize("p", PATIENTS, ids=IDS)
def test_unsure_gets_one_verbatim_clarification(p):
    t = [x for x in run_call(p).transcript if "field" in x]
    for fid in {x["field"] for x in t}:
        turns = [x for x in t if x["field"] == fid]
        asks = [x["text"] for x in turns if x["role"] == "agent"]
        assert 1 <= len(asks) <= 2 and len(set(asks)) == 1
        if turns[1]["text"] == UNSURE_TEXT:
            assert len(asks) == 2


@pytest.mark.parametrize("p", PATIENTS, ids=IDS)
def test_vague_set_when_high_level_field_still_unsure(p):
    pack = load_pack(p.pack)
    event = extract(run_call(p), pack)
    unsure_high = [f for f in high_level_fields(pack) if event["fields"].get(f, {}).get("value") == UNSURE]
    assert event["vague"] == bool(unsure_high)


def test_vague_only_for_cards_with_unsure_answers():
    vague = {p.source for p in PATIENTS if extract(run_call(p))["vague"]}
    assert vague == {p.source for p in PATIENTS if UNSURE in p.answers.values()} == {"S15", "S26"}


@pytest.mark.parametrize("card", ["S15", "S26"])
def test_vision_unsure_cards_are_vague(card):
    p = next(x for x in PATIENTS if x.source == card and x.behaviour is None)
    event = extract(run_call(p))
    assert event["fields"]["vision_change"]["value"] == UNSURE
    assert event["vague"] is True
    asks = [x for x in run_call(p).transcript if x.get("field") == "vision_change" and x["role"] == "agent"]
    assert len(asks) == 2


def test_high_level_fields_cover_filler_vision():
    assert "vision_change" in high_level_fields(load_pack("filler"))
