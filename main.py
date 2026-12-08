"""Save a houseplant's one-line verdict as a small text entry.

MAKEFUN_OUTPUT_DIR selects the destination folder when it is set. Without
that variable, the entry belongs in /output. The sentence is validated
before replacement and checked again from disk afterwards.
"""

import os
import stat
import tempfile
from pathlib import Path

REVIEW = "He checks my soil with one finger, nods like a doctor, and prescribes nothing."
ENTRY_NAME = "entry.txt"
DEFAULT_FOLDER = Path("/output")
CHARACTER_LIMIT = 199
ENTRY_MODE = 0o644


def entry_path() -> Path:
    """Resolve the file that this run should produce."""
    selected = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    folder = Path(selected).expanduser() if selected else DEFAULT_FOLDER
    return folder / ENTRY_NAME


def encode_review(text: str) -> bytes:
    """Return strict UTF-8 bytes after enforcing the entry rules."""
    if not text.strip():
        raise ValueError("the review must not be blank")
    if "\n" in text or "\r" in text:
        raise ValueError("the review must fit on one line")
    if not 1 <= len(text) <= CHARACTER_LIMIT:
        raise ValueError(f"the review must contain 1-{CHARACTER_LIMIT} characters")
    return text.encode("utf-8", errors="strict")


def replace_entry(target: Path, payload: bytes) -> None:
    """Atomically replace the entry through a neighbouring temp file."""
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=target.parent,
        prefix=f".{target.name}.",
        suffix=".tmp",
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(ENTRY_MODE)
        os.replace(temporary, target)
        target.chmod(ENTRY_MODE)
    finally:
        if temporary.exists():
            temporary.unlink()


def flush_folder(folder: Path) -> None:
    """Flush the directory entry when the filesystem supports it."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    descriptor = os.open(folder, flags)
    try:
        os.fsync(descriptor)
    except OSError:
        pass
    finally:
        os.close(descriptor)


def confirm_entry(target: Path, payload: bytes) -> None:
    """Read the saved entry back and verify content, rules, and mode."""
    stored = target.read_bytes()
    if stored != payload:
        raise RuntimeError("the saved entry differs from the intended bytes")
    decoded = stored.decode("utf-8", errors="strict")
    if encode_review(decoded) != payload:
        raise RuntimeError("the saved entry failed its text checks")
    if stat.S_IMODE(target.stat().st_mode) != ENTRY_MODE:
        raise RuntimeError("the saved entry has unexpected permissions")


def run() -> int:
    """Write the review, then prove that the file on disk is correct."""
    target = entry_path()
    payload = encode_review(REVIEW)
    replace_entry(target, payload)
    flush_folder(target.parent)
    confirm_entry(target, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
