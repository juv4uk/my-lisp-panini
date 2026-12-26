#!/usr/bin/env python3
"""Проба: проби не залежать від того, чи є `python3` у PATH.

На Windows у PATH може не бути `python3` (типово там `python` або `py`), і
проба, яка кличе `subprocess.run(["python3", …])`, падає з FileNotFoundError
ще до перевірки. Правильно кликати інтерпретатор, яким уже запущено пробу:
`sys.executable`.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


PANINI = Path(__file__).resolve().parents[1]
SCRIPTS = (
    "tests/test_trace_fixture_validator.py",
    "tests/test_siva_acquisition_record_validator.py",
    "tests/test_registry_provenance.py",
    "tests/test_documentation_languages.py",
)


def run_without_python3(script: str) -> subprocess.CompletedProcess[str]:
    """Запустити пробу з порожнім PATH: жодного `python3` поза sys.executable."""
    empty = tempfile.mkdtemp()
    env = dict(os.environ)
    env["PATH"] = empty
    return subprocess.run(
        [sys.executable, str(PANINI / script)],
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


for script in SCRIPTS:
    result = run_without_python3(script)
    if result.returncode != 0:
        tail = (result.stderr or result.stdout).strip().splitlines()[-3:]
        raise AssertionError(
            f"{script}: проба впала без python3 у PATH (код {result.returncode}): {' | '.join(tail)}"
        )

print("проби не залежать від python3 у PATH: PASS")
