# Photo step (D7)

Clinician-facing photo description with stated uncertainty, for SOAP "O". Mocked: no vision model at the event.

- `describe_photo(photo_input)` → contract `photo` object (`received`, `description`, `uncertainty`).
- `attach_photo(event, photo_input)` → copy of the intake event with only `photo` set.
- `soap_objective(photo)` → SOAP "O" text, or `"none"`.

Never shown to the patient and never changes a level. Takes no rule result. Wiring it into the alert belongs to the human engineers.
