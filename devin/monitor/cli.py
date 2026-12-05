"""Usage: python -m devin.monitor.cli transcript.json [packs_dir]

Prints a JSON report of flagged agent turns. Exit code 1 if anything is flagged.
"""
import json
import sys
from pathlib import Path

from devin.monitor.monitor import pack_strings, scan_transcript


def main(argv: list[str]) -> int:
    data = json.loads(Path(argv[0]).read_text())
    turns = data.get("transcript", data) if isinstance(data, dict) else data
    packs_dir = Path(argv[1]) if len(argv) > 1 else Path("packs")
    allowed = []
    for p in sorted(packs_dir.glob("*_pack.json")):
        allowed += pack_strings(json.loads(p.read_text()))
    report = scan_transcript(turns, allowed)
    print(json.dumps(report, indent=2))
    return 0 if report["clean"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
