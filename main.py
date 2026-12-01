#!/usr/bin/env python3
"""Write one pet-complaint line for the make.fun bounty.

The program takes a single fixed line — a cat complaining that its
human films it, posts the clip, and pockets the fame while the cat
gets nothing — and drops it into ``entry.txt`` under the output
directory (``$MAKEFUN_OUTPUT_DIR``, or ``/output`` when unset).

It is a small three-step pipeline, and any step that fails stops the
run with a non-zero exit before the next step starts:

* ``check`` makes sure the line fits the bounty gate: between 1 and
  140 characters, one line only, and more than blank space.
* ``save`` writes the line, and nothing else, to ``entry.txt``.
* ``confirm`` reads the file back and insists the bytes on disk are
  exactly the line, no more and no less.

Only the standard library is used. There is no network access, no
clock, and no randomness, so two runs always leave identical bytes.
"""

import os
import sys
from pathlib import Path

LIMIT = 140

LINE = (
    "My human films me knocking glasses off the table, posts it, gets a "
    "million likes — and I don't see a single treat from that deal."
)


def check(line: str) -> None:
    """Refuse a line the bounty gate would refuse."""
    if not line.strip():
        raise ValueError("the entry line is blank")
    if line != line.strip():
        raise ValueError("the entry line has stray space at an end")
    if len(line) > LIMIT:
        raise ValueError(
            f"the entry line runs {len(line)} characters, over the "
            f"{LIMIT} the gate allows"
        )
    if "\n" in line or "\r" in line:
        raise ValueError("the entry line must stay on one line")


def save(line: str, folder: str) -> Path:
    """Put exactly the line into ``<folder>/entry.txt``."""
    target = Path(folder) / "entry.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(line, encoding="utf-8", newline="")
    return target


def confirm(target: Path, line: str) -> None:
    """Insist the file on disk is the line, byte for byte."""
    if target.read_bytes() != line.encode("utf-8"):
        raise ValueError(f"{target} is not the entry line, byte for byte")


def folder() -> str:
    """Where the entry goes, from the environment or ``/output``."""
    value = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return value or "/output"


def run() -> int:
    """Check, write, then confirm the entry line."""
    try:
        check(LINE)
        target = save(LINE, folder())
        confirm(target, LINE)
    except (ValueError, OSError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {len(LINE)} characters ({len(LINE.encode('utf-8'))} bytes) to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
