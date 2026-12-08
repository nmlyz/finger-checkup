#!/usr/bin/env python3
"""Write one line to the output directory."""

import os
import sys
from pathlib import Path

LINE = "He checks my soil with one finger, nods like a doctor, and prescribes nothing."


def output_path() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    base = Path(configured) if configured else Path("/output")
    return base / "entry.txt"


def validate(line: str) -> bytes:
    if not line.strip():
        raise ValueError("line must not be blank")
    if any(mark in line for mark in ("\n", "\r", "\t")):
        raise ValueError("line must be a single line")
    if not 1 <= len(line) <= 199:
        raise ValueError("line must be 1 to 199 characters")
    return (line + "\n").encode("utf-8")


def write_entry(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    with open(temporary, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(temporary, 0o644)
    os.replace(temporary, path)
    if path.read_bytes() != payload:
        raise OSError("written entry did not match the expected bytes")


def main() -> int:
    try:
        write_entry(output_path(), validate(LINE))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
