"""Проба-свідок: перевірки дієвідміни не падають на консолі Windows.

На Windows stdout кодується в cp1251, а перевірки друкують санскритський IAST
(«ṭ», «ṅ», «ā») і знаки «✓ ✗ → ⚠». Доти три з п'яти verify-скриптів падали
`UnicodeEncodeError` ще до результату, а drift-check (`validate_sync.py`) — на
першому ж рядку звіту.

Тут консоль Windows уподібнена змінною `PYTHONIOENCODING=cp1251`, тож видно
й на Linux. На старому коді проба червона, на новому зелена.
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WINDOWS_CONSOLE = {**os.environ, "PYTHONIOENCODING": "cp1251"}

SCRIPTS = (
    "panini/tests/atma_verify.py",
    "panini/tests/lin_verify.py",
    "panini/tests/lrt_verify.py",
)


class WindowsConsoleTests(unittest.TestCase):
    def test_verify_scripts_survive_a_cp1251_console(self):
        for name in SCRIPTS:
            with self.subTest(script=name):
                proc = subprocess.run(
                    [sys.executable, str(ROOT / name)],
                    cwd=ROOT, capture_output=True, encoding="utf-8",
                    errors="replace", env=WINDOWS_CONSOLE, check=False,
                )
                self.assertEqual(0, proc.returncode, proc.stderr[-500:])

    def test_drift_check_help_survives_a_cp1251_console(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "coordination" / "validate_sync.py"), "--help"],
            cwd=ROOT, capture_output=True, encoding="utf-8",
            errors="replace", env=WINDOWS_CONSOLE, check=False,
        )
        self.assertEqual(0, proc.returncode, proc.stderr[-500:])

    def test_scripts_use_the_shared_console_helper(self):
        for name in SCRIPTS + ("coordination/validate_sync.py",):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("utf8_console()", text, name)


if __name__ == "__main__":
    unittest.main()
