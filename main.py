#!/usr/bin/env python3
"""Santa's Funniest Excuse for the Wrong Gift — make.fun text entry.

Prints and validates the single-line entry (max 160 characters).
If entry.txt is missing, empty, multi-line, or too long, a built-in
fallback line is used so the program always produces a valid entry
and exits 0.
"""
import argparse
import json
import os
import sys
from pathlib import Path

MAX_CHARS = 160
FALLBACK = (
    "Sorry, kid — Mrs. Claus hid my glasses in the cookie jar again, "
    "so 'pony' looked like 'plunger.' Please don't ride it to school."
)
ENTRY_FILE = Path(__file__).with_name("entry.txt")


def validate(text: str) -> list[str]:
    """Return a list of validation problems (empty means valid)."""
    problems = []
    if not text or not text.strip():
        problems.append("entry is empty")
    if "\n" in text.strip():
        problems.append("entry must be exactly one line")
    if len(text.strip()) > MAX_CHARS:
        problems.append(f"entry is {len(text.strip())} chars, max is {MAX_CHARS}")
    return problems


def load_entry() -> tuple[str, str]:
    """Return (entry, source); fall back to the built-in line if needed."""
    try:
        raw = ENTRY_FILE.read_text(encoding="utf-8")
    except OSError:
        return FALLBACK, "fallback (entry.txt unreadable)"
    candidate = raw.strip()
    if validate(candidate):
        return FALLBACK, "fallback (entry.txt invalid)"
    return candidate, "entry.txt"


def write_outputs(entry: str) -> None:
    """Best-effort copy to $MAKEFUN_OUTPUT_DIR/entry.txt and /output/entry.txt."""
    targets = []
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        targets.append(Path(out_dir))
    targets.append(Path("/output"))
    for target in targets:
        try:
            target.mkdir(parents=True, exist_ok=True)
            (target / "entry.txt").write_text(entry + "\n", encoding="utf-8")
        except OSError:
            pass  # stdout is the real output; files are a courtesy


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON instead of plain text")
    parser.add_argument("--check", action="store_true", help="validate only, still exit 0 on fallback")
    args = parser.parse_args(argv)

    entry, source = load_entry()
    problems = validate(entry)
    ok = not problems

    if args.json:
        print(json.dumps({
            "entry": entry,
            "chars": len(entry),
            "max_chars": MAX_CHARS,
            "lines": 1 if entry else 0,
            "source": source,
            "valid": ok,
            "problems": problems,
        }, ensure_ascii=False, indent=2))
    elif args.check:
        print(f"{'OK' if ok else 'INVALID'}: {len(entry)}/{MAX_CHARS} chars, 1 line, source={source}")
        print(entry)
    else:
        print(entry)
    write_outputs(entry)
    # The fallback guarantees a valid entry, so a run never fails.
    return 0


if __name__ == "__main__":
    sys.exit(main())
