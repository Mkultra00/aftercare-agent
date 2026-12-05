"""Photo step (D7): a clinician-facing description with stated uncertainty, for SOAP O.

No vision model is provided at the event, so descriptions are mocked. Output is never shown
to the patient and never passed to the rule engine; nothing here reads or changes a level.
"""
from __future__ import annotations

import copy

NO_PHOTO = {"received": False, "description": "", "uncertainty": ""}

MOCK_DESCRIPTION = "Photo received from the patient. Not automatically assessed; clinician to review the image."
MOCK_UNCERTAINTY = (
    "Mocked description: no vision model was used. Color in photos is unreliable across skin tones "
    "and lighting; the image has not been interpreted."
)


def describe_photo(photo_input: dict | None) -> dict:
    if not photo_input:
        return dict(NO_PHOTO)
    return {"received": True, "description": MOCK_DESCRIPTION, "uncertainty": MOCK_UNCERTAINTY}


def attach_photo(event: dict, photo_input: dict | None) -> dict:
    """Return a copy of the intake event with only `photo` filled in."""
    out = copy.deepcopy(event)
    out["photo"] = describe_photo(photo_input)
    return out


def soap_objective(photo: dict) -> str:
    """Text for SOAP "O": photo description plus uncertainty, or "none"."""
    if not photo or not photo.get("received"):
        return "none"
    return f"{photo['description']} Uncertainty: {photo['uncertainty']}"
