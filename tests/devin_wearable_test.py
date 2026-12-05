"""D9 wearable: mocked, deterministic, synthetic ids only, display only (never touches a level)."""
import copy

import pytest

from devin.wearable.wearable import HOURS, NOTE, wearable_for


def test_deterministic_and_mocked():
    a, b = wearable_for("SYN-0001"), wearable_for("SYN-0001")
    assert a == b and a["mocked"] is True and a["note"] == NOTE
    assert len(a["points"]) == HOURS and all(40 <= p <= 120 for p in a["points"])
    assert wearable_for("SYN-0002")["points"] != a["points"]


@pytest.mark.parametrize("ref", ["SIM-P1", "SIM-P35", "SYN-0032"])
def test_synthetic_ids_accepted(ref):
    assert wearable_for(ref)["patient_ref"] == ref


@pytest.mark.parametrize("ref", ["", None, "Jane Doe", "MRN-12345", "SYN-1", "sim-p1"])
def test_other_ids_rejected(ref):
    assert wearable_for(ref) is None


def test_no_level_in_output():
    out = wearable_for("SYN-0001")
    assert not any("level" in k or "escalat" in k for k in out)


def test_dashboard_view_level_unchanged_when_present():
    dash = pytest.importorskip("devin.dashboard.dashboard")
    alerts = dash.placeholder_alerts()
    before = copy.deepcopy(alerts)
    rows = dash.view(alerts)
    assert alerts == before
    assert {r["call_id"]: r["level"] for r in rows} == {a["call_id"]: a["level"] for a in before}
    assert all(r["wearable"]["note"] == NOTE for r in rows)
