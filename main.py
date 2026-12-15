#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""One Line: The Funniest Reason You Are Running Late Today.

Writes the single-line excuse stored in entry.txt next to this file to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt), and prints it.
Stdlib only. The line is validated against the competition gate:
UTF-8 text of 1 to 200 characters, not only white space, one line,
with no leading or trailing whitespace.
"""

import os
import sys
from pathlib import Path

MIN_CHARS = 1
MAX_CHARS = 200

HERE = Path(__file__).resolve().parent
FALLBACK = (
    "Sorry I'm late \u2014 my GPS kept 'recalculating' so calmly "
    "I assumed we were lost together and bought us coffee."
)


def load_entry() -> str:
    """Read the excuse and collapse it to exactly one line."""
    entry = HERE / "entry.txt"
    if not entry.is_file():
        return FALLBACK
    text = entry.read_text(encoding="utf-8")
    line = " ".join(text.split())
    return line or FALLBACK


def validate(line: str) -> None:
    """Enforce the competition gate, with an actionable error."""
    length = len(line)
    if length < MIN_CHARS:
        raise SystemExit(
            f"error: entry is empty ({length} characters); "
            f"the gate requires {MIN_CHARS}-{MAX_CHARS} characters"
        )
    if length > MAX_CHARS:
        raise SystemExit(
            f"error: entry is {length} characters, "
            f"{length - MAX_CHARS} over the {MAX_CHARS}-character limit; "
            "shorten it before submitting"
        )
    if not line.strip():
        raise SystemExit("error: entry is only whitespace; write an actual excuse")
    if "\n" in line or "\r" in line:
        raise SystemExit("error: entry must be exactly one line")
    if line != line.strip():
        raise SystemExit("error: entry must not have leading/trailing whitespace")


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    unknown = [a for a in args if a != "--check"]
    if unknown:
        raise SystemExit(
            f"error: unknown argument(s): {' '.join(unknown)} "
            "(supported: --check)"
        )

    line = load_entry()
    validate(line)

    if "--check" in args:
        # Validation only: report the length, write nothing.
        print(f"ok: {len(line)}/{MAX_CHARS} characters, one line")
        print(line)
        return

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise SystemExit(f"error: cannot create output dir {out_dir}: {exc}")
    out_path = out_dir / "entry.txt"
    try:
        out_path.write_text(line + "\n", encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"error: cannot write {out_path}: {exc}")
    # Read-back verify: what landed on disk must be exactly the entry.
    written = out_path.read_text(encoding="utf-8")
    if written != line + "\n":
        raise SystemExit(
            f"error: read-back mismatch at {out_path}: {written!r} != {line!r}"
        )
    validate(written.rstrip("\n"))
    print(line)


if __name__ == "__main__":
    main()
