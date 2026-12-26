"""Вивід у консоль: UTF-8, щоб кодова сторінка Windows не валила сценарій.

На Windows stdout кодується в cp1251, і будь-який `print` із санскритським
IAST («ṭ», «ṅ», «ā»), знаком «✓» чи стрілкою «→» валить сценарій:

    UnicodeEncodeError: 'charmap' codec can't encode character '\\u1e6d'

Тут обидва потоки переводяться на UTF-8; `errors="replace"` лишає роботу
навіть там, де консоль UTF-8 не покаже — краще знак питання, ніж обірваний
на півслові звіт перевірки.
"""

from __future__ import annotations

import sys


def utf8_console() -> None:
    """Перевести stdout і stderr на UTF-8, якщо потік це дозволяє."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
