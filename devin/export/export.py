"""De-identified adverse-event export (D8). Synthetic ids only; no free text, no photos.

Each row: patient_ref, pack_id, level, fired_rules, fitzpatrick, days_since.
"""
from __future__ import annotations

import csv
import io
import json
import re

COLUMNS = ["patient_ref", "pack_id", "level", "fired_rules", "fitzpatrick", "days_since"]
SYNTHETIC_ID = re.compile(r"^(?:SYN-\d{4}|SIM-P\d+)$")
PACK_ID = re.compile(r"^[a-z]+_v\d+$")
RULE_ID = re.compile(r"^[A-Z]{1,3}-[A-Z]{1,3}\d+[a-z]?$")
FITZPATRICK = {"I", "II", "III", "IV", "V", "VI", None}
DAYS_FIELDS = ("days_since_injection", "days_since_treatment", "days_since_surgery")


class ExportError(ValueError):
    pass


def _get(obj, key, default=None):
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


def export_row(rule_result, intake_event: dict, fitzpatrick: str | None = None) -> dict:
    ref = intake_event.get("patient_ref", "")
    if not SYNTHETIC_ID.match(str(ref)):
        raise ExportError(f"patient_ref is not a synthetic id: {ref!r}")
    pack_id = intake_event.get("pack_id", "")
    if not PACK_ID.match(str(pack_id)):
        raise ExportError(f"unexpected pack_id: {pack_id!r}")
    level = _get(rule_result, "level")
    if level not in (0, 1, 2, 3, 4):
        raise ExportError(f"level must be 0-4: {level!r}")
    rules = list(_get(rule_result, "fired_rules", []) or [])
    bad = [r for r in rules if not RULE_ID.match(str(r))]
    if bad:
        raise ExportError(f"fired_rules must be rule ids only: {bad!r}")
    if fitzpatrick not in FITZPATRICK:
        raise ExportError(f"fitzpatrick must be I-VI or None: {fitzpatrick!r}")
    days = None
    for f in DAYS_FIELDS:
        v = intake_event.get("fields", {}).get(f, {}).get("value")
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            days = v
            break
    return {
        "patient_ref": ref,
        "pack_id": pack_id,
        "level": level,
        "fired_rules": rules,
        "fitzpatrick": fitzpatrick,
        "days_since": days,
    }


def to_json(rows: list[dict]) -> str:
    return json.dumps(rows, indent=2)


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({**r, "fired_rules": ";".join(r["fired_rules"]),
                    "fitzpatrick": r["fitzpatrick"] or "", "days_since": "" if r["days_since"] is None else r["days_since"]})
    return buf.getvalue()
