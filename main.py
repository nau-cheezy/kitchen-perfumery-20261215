#!/usr/bin/env python3
"""Emit the kitchen-perfumery recipe and guard its arithmetic.

The recipe lives in entry.txt: an original inspired-by perfume
oil built only from the nine public notes, 1.00 g of fragrance
accords in 9.00 g of jojoba, 10.00 g in total, closing with one
patch-test sentence. This script checks that shape for real: it
re-reads every gram amount in the weighing list, sums the nine
accords plus the jojoba, and refuses to emit anything whose
total is not exactly 10.00 g, whose notes are missing, or whose
last sentence is not the patch test. It never edits the wording.

Standard library only, no network, no randomness, no clock, so
two runs always produce exactly the same bytes.
"""

import os
import re
import sys
from decimal import Decimal
from pathlib import Path

MAX_CHARS = 800
# Top, heart and base, in the order the recipe weighs them.
NOTES = (
    "blackcurrant",
    "pear",
    "iris",
    "jasmine",
    "orange blossom",
    "praline",
    "vanilla",
    "patchouli",
    "tonka bean",
)
# Each accord is weighed as "<note> X.XX g" in the recipe, and the
# carrier as "9.00 g jojoba oil". Decimal keeps the sum exact.
ACCORD_RE = re.compile(
    r"(blackcurrant|pear|iris|jasmine|orange blossom|praline|"
    r"vanilla|patchouli|tonka bean) (\d+\.\d\d) g"
)
JOJOBA_RE = re.compile(r"(\d+\.\d\d) g jojoba oil")


def load_entry() -> str:
    """Read entry.txt beside this script, wherever we are run from."""
    here = Path(__file__).resolve().parent
    raw = (here / "entry.txt").read_text(encoding="utf-8")
    # The trailing newline is a file convention, not part of the
    # recipe; drop exactly one and let the checks catch the rest.
    return raw[:-1] if raw.endswith("\n") else raw


def check(entry: str) -> str | None:
    """Return a problem description, or None when the entry is fit."""
    if not entry.strip():
        return "entry.txt is empty"
    if "\n" in entry or "\r" in entry or entry != entry.strip():
        return f"entry must be one unpadded block (got {len(entry)} characters)"
    if len(entry) > MAX_CHARS:
        return f"entry has {len(entry)} characters, limit is {MAX_CHARS}"

    weighed = ACCORD_RE.findall(entry)
    if [note for note, _ in weighed] != list(NOTES):
        return f"weighing list must name the nine notes in order, got {weighed}"
    carrier = JOJOBA_RE.search(entry)
    if carrier is None:
        return "entry never weighs the jojoba oil"
    total = sum(Decimal(amount) for _, amount in weighed)
    total += Decimal(carrier.group(1))
    if total != Decimal("10.00"):
        return f"ingredients total {total} g, not exactly 10.00 g"

    # The safety note closes the recipe: the final sentence has
    # to be the patch test, with nothing after it.
    last_sentence = entry.rsplit(". ", 1)[-1]
    if not last_sentence.startswith("Patch-test"):
        return "entry must end with one patch-test sentence"
    return None


def main() -> int:
    entry = load_entry()
    problem = check(entry)
    if problem is not None:
        print(problem, file=sys.stderr)
        return 1

    # The runner points MAKEFUN_OUTPUT_DIR at its collection
    # folder; local runs fall back to /output.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_text(entry + "\n", encoding="utf-8")
    os.chmod(out_path, 0o644)
    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
