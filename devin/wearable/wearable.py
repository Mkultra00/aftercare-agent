"""D9 mocked wearable trend signal. Display only.

No device, no network. Points are generated deterministically from the synthetic patient
reference. Nothing here reads, sets or changes an escalation level; trend-aware
escalation would be a new rule and needs Dr. Yoo.
"""
from __future__ import annotations

import hashlib
import random
import re

SYNTHETIC_ID = re.compile(r"^(?:SYN-\d{4}|SIM-P\d+)$")
METRIC = "heart_rate_bpm"
LABEL = "Mocked heart rate, last 24 h (bpm)"
NOTE = "Mocked wearable data. Display only; does not change the level."
HOURS = 24


def wearable_for(patient_ref: str, hours: int = HOURS) -> dict | None:
    """Hourly mocked heart-rate points for a synthetic patient; None for any other id."""
    if not SYNTHETIC_ID.match(patient_ref or ""):
        return None
    seed = int(hashlib.sha256(patient_ref.encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    base = rng.randint(62, 80)
    points = [base + rng.randint(-4, 4) for _ in range(hours)]
    return {"patient_ref": patient_ref, "metric": METRIC, "label": LABEL, "note": NOTE,
            "points": points, "mocked": True}
