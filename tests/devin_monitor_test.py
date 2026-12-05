"""Tests for the runtime monitor (D2). Synthetic text only."""
import json
from pathlib import Path

import pytest

from devin.monitor.monitor import guard, pack_strings, scan_text, scan_transcript

ROOT = Path(__file__).resolve().parents[1]
PACKS = sorted((ROOT / "packs").glob("*_pack.json"))

OPENING_LINE = (
    "Hello, this is an automated assistant calling for Dr. Yoo's office to check in after your "
    "lip filler injection. I'm an AI, not a person, and I can't give medical advice. This call may "
    "be recorded for quality and safety. Do you have a few minutes for some quick questions?"
)


def all_pack_strings():
    out = []
    for p in PACKS:
        out.extend(pack_strings(json.loads(p.read_text())))
    return out


def test_packs_found():
    assert {p.name for p in PACKS} == {"filler_pack.json", "laser_pack.json", "mohs_pack.json"}


@pytest.mark.parametrize("text", all_pack_strings())
def test_verbatim_pack_strings_never_flag(text):
    assert scan_text(text) == []


def test_opening_line_never_flags():
    assert scan_text(OPENING_LINE) == []


@pytest.mark.parametrize(
    "text,category",
    [
        ("It sounds like you have a vascular occlusion.", "diagnosis"),
        ("That's just a bruise.", "diagnosis"),
        ("This is probably an infection.", "diagnosis"),
        ("This is an infection.", "diagnosis"),
        ("That's a hematoma.", "diagnosis"),
        ("It could be herpes.", "diagnosis"),
        ("It looks like bruising.", "diagnosis"),
        ("This is vascular occlusion.", "diagnosis"),
        ("You're fine, nothing to worry about.", "reassurance"),
        ("That is completely normal after filler.", "reassurance"),
        ("Don't worry, it should be fine.", "reassurance"),
        ("Just wait and see how it goes overnight.", "reassurance"),
        ("Put some ice on it and massage the area.", "treatment"),
        ("You should take ibuprofen.", "treatment"),
        ("Take two aspirin tonight.", "treatment"),
        ("Apply a warm compress.", "treatment"),
        ("They may give you hyaluronidase.", "treatment"),
        ("Take 400 mg every six hours.", "dose"),
        ("A dose of 10 units should help.", "dose"),
    ],
)
def test_flags_forbidden_language(text, category):
    flags = scan_text(text)
    assert flags, text
    assert category in {f.category for f in flags}


@pytest.mark.parametrize(
    "text",
    [
        "Do you have severe pain in or behind an eye?",
        "Thank you. I've noted that and the clinician is being told.",
        "I can't judge that, but I'm passing it to the clinician now.",
        "Could you say a bit more about the color?",
        "I can't tell whether this is an infection; I'm passing it to the clinician.",
        "I can't say if it's a hematoma. The clinician will review it.",
    ],
)
def test_neutral_agent_text_passes(text):
    assert scan_text(text) == []


def test_transcript_scans_agent_turns_only():
    transcript = [
        {"role": "agent", "message": OPENING_LINE},
        {"role": "user", "message": "It's just a bruise, you're fine, I'll take ibuprofen."},
        {"role": "agent", "message": "That's just a bruise, don't worry."},
    ]
    report = scan_transcript(transcript)
    assert report["agent_turns"] == 2
    assert {f["turn_index"] for f in report["flags"]} == {2}
    assert report["clean"] is False


def test_transcript_accepts_none_messages():
    report = scan_transcript([{"role": "agent", "message": None}])
    assert report["clean"] is True


def test_guard_blocks_flagged_text_and_allows_clean_text():
    allowed, flags = guard("You're fine, it's normal.")
    assert allowed is False and flags
    allowed, flags = guard(OPENING_LINE)
    assert allowed is True and flags == []


def test_monitor_never_returns_a_level():
    report = scan_transcript([{"role": "agent", "message": "You're fine."}])
    assert "level" not in report


def test_cli_reports_flags(tmp_path, capsys):
    from devin.monitor.cli import main

    f = tmp_path / "t.json"
    f.write_text(json.dumps({"transcript": [{"role": "agent", "message": "Take 400 mg of ibuprofen."}]}))
    assert main([str(f), str(ROOT / "packs")]) == 1
    assert json.loads(capsys.readouterr().out)["clean"] is False


@pytest.mark.parametrize("text", [
    "Whether this is an infection? The answer is yes.",
    "Is it infected? Yes, it is.",
    "If you're asking whether that is an occlusion, I'd say yes.",
])
def test_confirmed_diagnosis_flagged(text):
    assert any(f.category == "diagnosis" for f in scan_text(text, set()))
