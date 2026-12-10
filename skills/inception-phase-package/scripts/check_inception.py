"""Check an inception.json for consistency and sign-off readiness.

Usage: python3 scripts/check_inception.py --input inception.json --output inception-check.json
Exit code is 0 whenever a report was written (the verdict is inside the report).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from inception_lib import validate

DEFAULT_OUTPUT_NAME = "inception-check.json"  # output file extension hint for the worker


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an inception.json document.")
    parser.add_argument("--input", required=True, help="Path to inception.json")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_NAME, help="Path of the JSON report")
    args = parser.parse_args()

    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        data = None
        print(f"Cannot read input: {type(exc).__name__}", file=sys.stderr)

    report = validate(data)
    Path(args.output).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{report['verdict']}: {report['blocker_count']} blocker(s), {report['warning_count']} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
