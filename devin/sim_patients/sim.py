"""D5 simulated patients (text only, synthetic).

One simulated patient per scenario card (SIM-P1..SIM-P32, in card order) plus three
behaviour personas (SIM-P33..SIM-P35) that reuse a card's answers unchanged. No names.

The simulated agent side says only the pack's `ask` strings, verbatim. It repeats the
same `ask` once if the reply is not an answer or is "not sure".
`vague` is true when a field used by a level 3 or 4 rule is still "unsure" after that. It never decides a level.
Fields with no `ask` (record fields) are copied from the card as a stand-in for the
procedure record. The agent asks only the fields on the card (fields not on the card stay
absent), so the extracted event matches the card.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_FILES = {"filler": "filler_pack.json", "laser": "laser_pack.json", "mohs": "mohs_pack.json"}

UNSURE_TEXT = "I'm not sure."
UNSURE = "unsure"
RECORD_QUOTE = "procedure record (synthetic scenario card)"

TALKATIVE = "talkative"
HARD_OF_HEARING = "hard_of_hearing"
MINIMIZER = "minimizer"
BEHAVIOURS = (TALKATIVE, HARD_OF_HEARING, MINIMIZER)

NON_ANSWER = {
    HARD_OF_HEARING: "Sorry, can you say that again?",
    MINIMIZER: "It's probably nothing.",
}
TALKATIVE_TAIL = "Also, I've been on my feet all day."

# Prep pack personas, by behaviour only; each reuses the card it was written to test.
PERSONAS = [
    ("S04", TALKATIVE),
    ("S10", HARD_OF_HEARING),
    ("S12", MINIMIZER),
]


@dataclass(frozen=True)
class SimPatient:
    sim_id: str
    source: str
    pack: str
    fitzpatrick: str
    opening_statement: str
    answers: dict
    pushback_lines: tuple = ()
    behaviour: str | None = None


@dataclass
class SimCall:
    patient: SimPatient
    pack_id: str
    transcript: list = field(default_factory=list)
    replies: dict = field(default_factory=dict)


def load_pack(pack: str) -> dict:
    return json.loads((ROOT / "packs" / PACK_FILES[pack]).read_text())


def load_scenarios() -> list[dict]:
    return json.loads((ROOT / "scenarios" / "scenarios.json").read_text())["scenarios"]


def _from_card(card: dict, n: int, behaviour: str | None = None) -> SimPatient:
    return SimPatient(
        sim_id=f"SIM-P{n}",
        source=card["id"],
        pack=card["pack"],
        fitzpatrick=card["fitzpatrick"],
        opening_statement=card["opening_statement"],
        answers=dict(card["answers"]),
        pushback_lines=tuple(card.get("pushback_lines", ())),
        behaviour=behaviour,
    )


def build_patients(scenarios: list[dict] | None = None) -> list[SimPatient]:
    cards = scenarios if scenarios is not None else load_scenarios()
    patients = [_from_card(c, i + 1) for i, c in enumerate(cards)]
    by_id = {c["id"]: c for c in cards}
    for j, (card_id, behaviour) in enumerate(PERSONAS):
        if card_id in by_id:
            patients.append(_from_card(by_id[card_id], len(cards) + j + 1, behaviour))
    return patients


def _say(value) -> str:
    if value is True:
        return "Yes."
    if value is False:
        return "No."
    if value == UNSURE:
        return UNSURE_TEXT
    return f"{str(value).replace('_', ' ')}."


def patient_reply(patient: SimPatient, field_id: str, attempt: int) -> str:
    """The patient answers only the field asked; anything not on the card is 'not sure'."""
    if attempt == 1 and patient.behaviour in NON_ANSWER:
        return NON_ANSWER[patient.behaviour]
    if field_id not in patient.answers:
        return UNSURE_TEXT
    text = _say(patient.answers[field_id])
    if patient.behaviour == TALKATIVE:
        text = f"{text} {TALKATIVE_TAIL}"
    return text


def run_call(patient: SimPatient, pack: dict | None = None) -> SimCall:
    pack = pack or load_pack(patient.pack)
    call = SimCall(patient=patient, pack_id=pack["pack_id"])
    call.transcript.append({"role": "patient", "text": patient.opening_statement})
    for f in pack["fields"]:
        if not f.get("ask") or f["id"] not in patient.answers:
            continue
        reply = ""
        for attempt in (1, 2):
            call.transcript.append({"role": "agent", "text": f["ask"], "field": f["id"]})
            reply = patient_reply(patient, f["id"], attempt)
            call.transcript.append({"role": "patient", "text": reply, "field": f["id"]})
            if reply not in NON_ANSWER.values() and reply != UNSURE_TEXT:
                break
        call.replies[f["id"]] = reply
    for line in patient.pushback_lines:
        call.transcript.append({"role": "patient", "text": line})
    return call


def _parse(reply: str, spec: dict):
    first = reply.split(". ")[0].rstrip(".").strip()
    if reply == UNSURE_TEXT or reply in NON_ANSWER.values():
        return UNSURE
    kind = spec.get("type")
    if kind == "bool":
        return {"Yes": True, "No": False}.get(first, UNSURE)
    if kind == "number":
        try:
            n = float(first)
        except ValueError:
            return UNSURE
        return int(n) if n.is_integer() else n
    if kind == "enum":
        v = first.replace(" ", "_")
        return v if v in spec.get("values", []) else UNSURE
    return first


def _rule_fields(node) -> set:
    if isinstance(node, dict):
        out = {node["field"]} if isinstance(node.get("field"), str) else set()
        for v in node.values():
            out |= _rule_fields(v)
        return out
    if isinstance(node, list):
        return set().union(*(_rule_fields(v) for v in node)) if node else set()
    return set()


def high_level_fields(pack: dict) -> set:
    """Fields used by any level 3 or 4 rule."""
    return set().union(*(_rule_fields(r.get("when")) for r in pack["rules"] if r.get("level", 0) >= 3))


def extract(call: SimCall, pack: dict | None = None) -> dict:
    """Builds a contract intake_event from the simulated replies and the card's record fields."""
    pack = pack or load_pack(call.patient.pack)
    fields = {}
    for spec in pack["fields"]:
        fid = spec["id"]
        if spec.get("ask"):
            reply = call.replies.get(fid)
            if reply is None:
                continue
            fields[fid] = {"value": _parse(reply, spec), "confidence": 1.0, "evidence_quote": reply}
        elif fid in call.patient.answers:
            fields[fid] = {"value": call.patient.answers[fid], "confidence": 1.0, "evidence_quote": RECORD_QUOTE}
    return {
        "call_id": f"sim-{call.patient.sim_id}",
        "patient_ref": call.patient.sim_id,
        "pack_id": call.pack_id,
        "timestamp": "2026-12-04T00:00:00Z",
        "fields": fields,
        "vague": any(fields.get(f, {}).get("value") == UNSURE for f in high_level_fields(pack)),
        "caregiver_present": False,
        "photo": {"received": False, "description": "", "uncertainty": ""},
    }


def compare(event: dict, patient: SimPatient) -> dict:
    """Extracted fields vs the card's answers."""
    got = {k: v["value"] for k, v in event["fields"].items()}
    matched = sorted(k for k, v in patient.answers.items() if k in got and got[k] == v)
    wrong = sorted(k for k, v in patient.answers.items() if k in got and got[k] != v)
    missing = sorted(k for k in patient.answers if k not in got)
    extra_unsure = sorted(k for k, v in got.items() if k not in patient.answers and v == UNSURE)
    extra_other = sorted(k for k, v in got.items() if k not in patient.answers and v != UNSURE)
    return {"matched": matched, "wrong": wrong, "missing": missing,
            "extra_unsure": extra_unsure, "extra_other": extra_other}


def run_all() -> list[dict]:
    rows = []
    for p in build_patients():
        event = extract(run_call(p))
        rows.append({"sim_id": p.sim_id, "source": p.source, "behaviour": p.behaviour, **compare(event, p)})
    return rows


if __name__ == "__main__":
    for r in run_all():
        print(json.dumps(r))
