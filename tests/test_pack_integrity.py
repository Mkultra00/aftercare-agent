"""Approved clinical files must not change without Jane Yoo's sign-off and a human-edited hash."""
import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

PINNED = {
    "packs/filler_pack.json": "7c01b8a5e281e784e1e4cb02fcd740b9b3716f8598f6c76ac2037df8155b1ca3",
    "packs/laser_pack.json": "6ebdca182ef938fd3acafd79ee9f4392abb7c0560ac3bd0ae016ad0654200256",
    "packs/mohs_pack.json": "7dd30c85106af55abd8eadaff53b638bd6edf6b926943a18f783493b7d5d459f",
    "scenarios/scenarios.json": "f6873fe63d5ed21e3a5b8bc1f46e776f351093d214e72b02af92e53ef55b79e9",
    "contract/interface_contract.json": "bb8e79d245c39a6654faed77084b3455eb8b378bbd566934044fc6a32d4b8092",
}


@pytest.mark.parametrize("path,digest", sorted(PINNED.items()))
def test_approved_file_unchanged(path, digest):
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
