#!/usr/bin/env python3
"""Write the Honest Excuse one-line entry for the make.fun competition."""

import os
import sys
from pathlib import Path

ENTRY = (
    "Sorry — I saw your 'urgent' email on Friday, marked it unread so "
    "Future Me would deal with it, and Future Me, in a shocking "
    "betrayal, did exactly the same thing."
)


MAX_LENGTH = 280  # gate: entry.txt is 1-280 characters


def validate(entry: str) -> bytes:
    """Validate the one-line entry and return its exact output bytes."""
    if not entry or entry != entry.strip():
        raise ValueError("entry must be non-empty with no outer whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    # The joke's honesty is the confession itself — the unread-email
    # loop and Future Me's betrayal — so a rewrite that softens it
    # into a generic apology fails loudly here instead of at judging.
    for required in ("marked it unread", "Future Me", "betrayal"):
        if required not in entry:
            raise ValueError(f"entry must keep the confession: {required!r}")
    text = entry + "\n"
    # Gate is in characters, not bytes: the em dash is one character
    # but three UTF-8 bytes, so counting bytes would over-report.
    if not 1 <= len(text) <= MAX_LENGTH:
        raise ValueError(
            f"entry including newline must be 1-{MAX_LENGTH} chars, "
            f"got {len(text)}"
        )
    return text.encode("utf-8")


def write_and_verify(output_path: Path, payload: bytes) -> None:
    """Write payload, then read it back and verify it byte for byte."""
    output_path.write_bytes(payload)
    written = output_path.read_bytes()
    if written != payload:
        raise RuntimeError("entry.txt verification failed: bytes do not match")
    if not written.endswith(b"\n") or written.count(b"\n") != 1:
        raise RuntimeError("entry.txt must end with exactly one newline")
    if written.startswith(b"\xef\xbb\xbf"):
        raise RuntimeError("entry.txt must not start with a UTF-8 BOM")
    if validate(written.decode("utf-8")[:-1]) != written:
        raise RuntimeError("entry.txt verification failed: revalidation mismatch")


def resolve_output_path() -> Path:
    """Return entry.txt in $MAKEFUN_OUTPUT_DIR, else /output, else cwd."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        output_dir = Path(configured)
    elif Path("/output").is_dir() and os.access("/output", os.W_OK):
        output_dir = Path("/output")
    else:
        output_dir = Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / "entry.txt"


def main() -> int:
    payload = validate(ENTRY)
    write_and_verify(resolve_output_path(), payload)
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
