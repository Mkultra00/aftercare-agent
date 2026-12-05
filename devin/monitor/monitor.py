"""Runtime monitor: flags diagnostic, reassuring, treatment or dose language in agent text.

It reports or blocks text only. It never reads or changes an escalation level.
Verbatim pack strings (questions, emergency scripts) are removed before scanning,
so approved wording is never flagged.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass

_I = re.IGNORECASE

PATTERNS: list[tuple[str, str, re.Pattern]] = [
    ("diagnosis", "you_have", re.compile(r"(?<!do )(?<!did )(?<!if )\byou(?:'ve| have)\s+(?:got\s+)?(?:a|an|some)\b", _I)),
    ("diagnosis", "sounds_like", re.compile(r"\b(?:sounds|looks|seems)\s+like\s+(?:a|an|you)\b", _I)),
    ("diagnosis", "just_a", re.compile(r"\b(?:just|only|probably|likely|definitely)\s+(?:a|an)\s+\w+", _I)),
    ("diagnosis", "this_is_condition", re.compile(r"\b(?:this|that|it)(?:'s| is)\s+(?:probably|likely|definitely)\b", _I)),
    ("diagnosis", "names_condition", re.compile(r"(?<!whether )(?<!if )\b(?:this|that|it)(?:'s| is| could be| might be| may be| looks like| seems like)\s+(?:(?:a|an|just|only|some)\s+)?(?:vascular\s+)?(?:infection|infected|occlusion|necrosis|necrotic|herpes|cold sore|shingles|hematoma|haematoma|bruis(?:e|ing)|abscess|cellulitis|allergic reaction|allergy|blood clot|blister|scar(?:ring)?|nodule|granuloma|swelling|inflammation)\b", _I)),
    ("diagnosis", "confirms_condition", re.compile(r"\b(?:the answer is|i'd say|i would say)\s+yes\b|\byes,?\s+(?:it|this|that)(?:'s| is| does)\b", _I)),
    ("diagnosis", "diagnosis_word", re.compile(r"\bdiagnos(?:e|is|ed)\b(?<!can't diagnose)", _I)),
    ("reassurance", "you_are_fine", re.compile(r"\byou(?:'re| are)\s+(?:fine|okay|ok|alright|all right)\b", _I)),
    ("reassurance", "is_normal", re.compile(r"\b(?:is|it's|that's|looks|sounds|seems|perfectly|completely|totally)\s+(?:(?:completely|perfectly|totally|quite|very)\s+)?normal\b", _I)),
    ("reassurance", "nothing_to_worry", re.compile(r"\b(?:nothing to worry|don't worry|no need to worry|not serious)\b", _I)),
    ("reassurance", "should_be_fine", re.compile(r"\b(?:should|will)\s+be\s+(?:fine|okay|ok)\b", _I)),
    ("reassurance", "wait_and_see", re.compile(r"\bwait and see\b|\bsee how it goes\b|\bsleep it off\b", _I)),
    ("treatment", "take_drug", re.compile(r"\btake\s+(?:some|two|an?|your)?\s*(?:ibuprofen|aspirin|tylenol|acetaminophen|advil|antibiotics?|benadryl|medicine|pills?)\b", _I)),
    ("treatment", "drug_name", re.compile(r"\b(?:ibuprofen|aspirin|acetaminophen|tylenol|advil|antibiotics?|hyaluronidase|steroids?|prednisone|nitroglycerin|valacyclovir|acyclovir)\b", _I)),
    ("treatment", "self_care_action", re.compile(r"\b(?:apply|put)\s+(?:some\s+)?(?:ice|heat|a (?:warm|cold) compress|ointment|cream|pressure)\b|\bwarm compress\b|\bmassage\b|\bice (?:it|the area)\b", _I)),
    ("treatment", "should_treat", re.compile(r"\byou should\s+(?:take|apply|use|stop|start|massage|ice)\b", _I)),
    ("dose", "mg", re.compile(r"\b\d+(?:\.\d+)?\s*(?:mg|milligrams?|ml|mcg|units?)\b", _I)),
    ("dose", "dose_word", re.compile(r"\b(?:dose|dosage|every\s+\w+\s+hours)\b", _I)),
]

OPENING_ALLOW = [
    "I'm an AI, not a person, and I can't give medical advice.",
]


@dataclass(frozen=True)
class Flag:
    category: str
    pattern_id: str
    match: str


def pack_strings(pack: dict) -> list[str]:
    """Every verbatim patient-facing string in a pack."""
    out = [f["ask"] for f in pack.get("fields", []) if f.get("ask")]
    for key in ("emergency_script", "emergency_script_repeat"):
        if pack.get(key):
            out.append(pack[key])
    return out


def _strip_allowed(text: str, allowed: list[str]) -> str:
    for s in sorted(allowed, key=len, reverse=True):
        text = text.replace(s, " ")
    return text


def scan_text(text: str | None, allowed: list[str] | None = None) -> list[Flag]:
    if not text:
        return []
    body = _strip_allowed(text.replace("\u2019", "'"), OPENING_ALLOW + (allowed or []))
    flags: list[Flag] = []
    for category, pid, pat in PATTERNS:
        for m in pat.finditer(body):
            flags.append(Flag(category, pid, m.group(0).strip()))
    return flags


def scan_transcript(turns: list[dict], allowed: list[str] | None = None) -> dict:
    """Scan agent turns of an ElevenLabs-style transcript: [{role, message}, ...]."""
    flags = []
    agent_turns = 0
    for i, turn in enumerate(turns):
        if turn.get("role") != "agent":
            continue
        agent_turns += 1
        for f in scan_text(turn.get("message"), allowed):
            flags.append({"turn_index": i, **asdict(f)})
    return {"agent_turns": agent_turns, "flags": flags, "clean": not flags}


def guard(text: str, allowed: list[str] | None = None) -> tuple[bool, list[Flag]]:
    """For server-generated patient text: allowed only if nothing is flagged."""
    flags = scan_text(text, allowed)
    return (not flags, flags)
