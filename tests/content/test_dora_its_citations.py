"""DORA's two implementing technical standards are not interchangeable.

* Commission Implementing Regulation (EU) 2024/2956 — standard templates for
  the register of information (DORA Art. 28(9)).
* Commission Implementing Regulation (EU) 2025/302 — standard forms, templates
  and procedures for reporting a major ICT-related incident and notifying a
  significant cyber threat (DORA Art. 20(b)).

The incident-reporting lane once cited 2024/2956 throughout. This guard fails
when either number is cited near the other's subject and not its own.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ROOTS = ("content", "docs", "schemas", "compilers", "examples", "patterns", "tools")
TOP_LEVEL = ("ROADMAP.md", "README.md", "AGENTS.md")
SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py"}
WINDOW = 240  # characters either side of the citation

# number -> (its subject, the other instrument's subject)
INSTRUMENTS = {
    "2024/2956": (re.compile(r"register\s+of\s+information|register-of-information", re.I),
                  re.compile(r"incident|notification|submission|\breport"
                             r"|forms,\s+templates\s+and\s+procedures|content\s+shape", re.I)),
    "2025/302": (re.compile(r"incident|cyber\s+threat", re.I),
                 re.compile(r"register\s+of\s+information|register-of-information", re.I)),
}


def _files():
    for name in TOP_LEVEL:
        path = REPO_ROOT / name
        if path.is_file():
            yield path
    for root in ROOTS:
        for path in sorted((REPO_ROOT / root).rglob("*")):
            if path.suffix in SUFFIXES and path.is_file() and "__pycache__" not in path.parts:
                yield path


def _miscitations():
    found = []
    for path in _files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, (own, other) in INSTRUMENTS.items():
            for m in re.finditer(re.escape(number), text):
                window = text[max(0, m.start() - WINDOW):m.end() + WINDOW]
                if other.search(window) and not own.search(window):
                    line = text.count("\n", 0, m.start()) + 1
                    found.append(f"{path.relative_to(REPO_ROOT)}:{line} cites {number}")
    return found


def test_each_dora_its_is_cited_for_its_own_subject():
    found = _miscitations()
    assert not found, "DORA ITS cited for the other instrument's subject:\n" + "\n".join(found)


@pytest.mark.parametrize("text, bad", [
    ("the initial notification's content shape (Implementing Regulation (EU) 2024/2956)", True),
    ("register of information templates per Implementing Regulation (EU) 2024/2956", False),
    ("the incident report forms of Implementing Regulation (EU) 2025/302", False),
    ("Implementing Regulation (EU) 2025/302 fixes the register of information templates", True),
])
def test_the_guard_reads_the_neighbourhood(text, bad, tmp_path, monkeypatch):
    (tmp_path / "content").mkdir()
    (tmp_path / "content" / "x.md").write_text(text, encoding="utf-8")
    monkeypatch.setattr(sys.modules[__name__], "REPO_ROOT", tmp_path)
    assert bool(_miscitations()) is bad
