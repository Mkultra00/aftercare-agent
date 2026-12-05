"""D6 unreachable notice: reads a recorded outcome only; never a level; no telephony code."""
import ast
import re
from pathlib import Path

import pytest

from devin.ladder.unreachable import NOTICE, unreachable_notice

ROOT = Path(__file__).resolve().parents[1]


def test_no_answer_gives_notice_without_level():
    n = unreachable_notice({"call_id": "c1", "patient_ref": "SYN-0001", "outcome": "no_answer", "recorded_at": "2026-12-04T22:00:00Z"})
    assert n["notice"] == NOTICE == "Patient unreachable"
    assert n["level"] is None
    assert n["patient_ref"] == "SYN-0001"


@pytest.mark.parametrize("outcome", ["completed", "failed", "", None])
def test_other_outcomes_give_no_notice(outcome):
    assert unreachable_notice({"call_id": "c1", "outcome": outcome}) is None


def _code_without_docstrings(src):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
    return ast.unparse(tree)


@pytest.mark.parametrize("folder", ["ladder", "close_loop"])
def test_no_telephony_code(folder):
    forbidden = re.compile(r"twilio|vonage|plivo|\bdial|retry|retries|schedul|transfer|\b911\b|tel:|sip:|phone_number", re.I)
    for f in (ROOT / "devin" / folder).glob("*.py"):
        code = _code_without_docstrings(f.read_text())
        assert not forbidden.search(code), f"{f.name}: {forbidden.search(code).group(0)}"
