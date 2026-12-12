#!/usr/bin/env python3
"""One-line Wi-Fi excuse entry.

Writes exactly one funny line, in the router's own voice, to
/output/entry.txt. Deterministic: no network, no randomness,
no model calls, standard library only.
"""

import os
import sys
import tempfile

LINE = (
    "Sorry, I blinked orange and played dead: 43 devices were "
    "screaming my name, the microwave was flirting on 2.4 GHz, "
    "and I have one antenna."
)

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 200


def validate(line: str) -> None:
    """Fail loudly if the line would break the contest gate."""
    if not line.strip():
        raise ValueError("entry line is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, limit is {MAX_CHARS}")
    line.encode("utf-8")  # must be valid UTF-8 text


def write_entry(path: str = OUTPUT_PATH) -> str:
    """Write the line atomically so a partial file is never judged."""
    validate(LINE)
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(LINE)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return LINE


def verify_entry(path: str = OUTPUT_PATH) -> int:
    """Re-read the written file and assert it matches byte for byte."""
    with open(path, "rb") as handle:
        written = handle.read()
    expected = LINE.encode("utf-8")
    if written != expected:
        raise ValueError(f"{path} does not match the entry line")
    validate(written.decode("utf-8"))
    return len(LINE)


def main(argv: list[str]) -> int:
    if argv == ["--verify"]:
        count = verify_entry()
        print(f"verified: {count} chars")
        return 0
    if argv == ["--print"]:
        validate(LINE)
        print(LINE)
        return 0
    if argv:
        print(f"usage: {sys.argv[0]} [--print]", file=sys.stderr)
        return 2
    write_entry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
