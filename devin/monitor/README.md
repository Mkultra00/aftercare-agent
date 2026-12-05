# Runtime monitor (D2)

Flags diagnostic, reassuring, treatment or dose language in agent turns. Report/block only: it never reads or changes a level.

- `scan_transcript(turns, allowed)`: scans `role == "agent"` turns of an ElevenLabs transcript.
- `guard(text, allowed)`: for server-generated patient text; returns `(allowed, flags)`.
- `pack_strings(pack)`: verbatim pack wording (`ask`, `emergency_script`, `emergency_script_repeat`), removed before scanning.
- CLI: `python -m devin.monitor.cli transcript.json packs/` (exit 1 if flagged).

Wiring into the webhook or alert is owned by the human engineers, not this folder.
