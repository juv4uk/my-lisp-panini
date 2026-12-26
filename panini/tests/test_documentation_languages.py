#!/usr/bin/env python3
"""Probe for the documentation language scanner: a broken UTF-8 file is a line, not a traceback."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


PANINI = Path(__file__).resolve().parents[1]
SCANNER = PANINI / "tools" / "check_documentation_languages.py"
SUMMARY = re.compile(
    r"SUMMARY markdown=(\d+) complete=(\d+) incomplete=(\d+) out_of_order=(\d+) unreadable=(\d+)"
)
COMPLETE = "# Приклад\n\n## English\n\nText.\n\n## Українська\n\nТекст.\n\n## Deutsch\n\nText.\n"


def scan(files: dict[str, bytes]) -> subprocess.CompletedProcess[str]:
    """Run a copy of the scanner over a throwaway tree, so the repository itself is untouched."""
    root = Path(tempfile.mkdtemp())
    try:
        tool = root / "panini" / "tools" / SCANNER.name
        tool.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SCANNER, tool)
        for name, data in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return subprocess.run([sys.executable, str(tool)], text=True, capture_output=True, check=False)
    finally:
        shutil.rmtree(root)


def counts(result: subprocess.CompletedProcess[str]) -> dict[str, int]:
    found = SUMMARY.search(result.stdout)
    if not found:
        raise AssertionError(f"no SUMMARY line in output: {result.stdout!r}")
    names = ("markdown", "complete", "incomplete", "out_of_order", "unreadable")
    return dict(zip(names, map(int, found.groups())))


broken = scan(
    {
        "docs/complete.md": COMPLETE.encode("utf-8"),
        "docs/broken.md": b"# \xff\xfe broken\n",
    }
)
if broken.returncode != 0:
    raise AssertionError(f"scanner exited {broken.returncode} on a broken UTF-8 file: {broken.stderr}")
if "Traceback" in broken.stderr or "Traceback" in broken.stdout:
    raise AssertionError("scanner crashed with a traceback on a broken UTF-8 file")
if "UNREADABLE not-utf8 docs/broken.md" not in broken.stdout:
    raise AssertionError(f"no UNREADABLE line for the broken file: {broken.stdout!r}")
got = counts(broken)
if (got["markdown"], got["incomplete"], got["unreadable"]) != (2, 0, 1):
    raise AssertionError(f"unexpected counts for a tree with one broken file: {got}")
if got["complete"] != 1:
    raise AssertionError(f"broken UTF-8 file counted as complete: {got}")

clean = scan({"docs/complete.md": COMPLETE.encode("utf-8")})
expected_clean = {"markdown": 1, "complete": 1, "incomplete": 0, "out_of_order": 0, "unreadable": 0}
if clean.returncode != 0 or counts(clean) != expected_clean:
    raise AssertionError(f"clean tree misreported: {clean.stdout!r} {clean.stderr!r}")

print("documentation language scanner broken UTF-8 probe: PASS")
