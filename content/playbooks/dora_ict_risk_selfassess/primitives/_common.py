"""Shared boundary checks for the dora_ict_risk_selfassess primitives."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime

ZULU = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
POINTER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/@-]{0,255}$")
PLAYBOOK = re.compile(r"^playbook\.[a-z0-9][a-z0-9_]{0,63}@v[1-9][0-9]{0,3}$")
FMT = "%Y-%m-%dT%H:%M:%SZ"

# DORA (Regulation (EU) 2022/2554) Chapter II: the articles a review of the ICT risk management
# framework answers to. Art. 15 mandates the ESAs' technical standards, and Art. 16 is the
# simplified framework for the entities to which Arts. 5 to 15 do not apply (Art. 16(1)), so
# neither is assessed here.
CHAPTER_II: dict[str, str] = {
    "5": "Governance and organisation",
    "6": "ICT risk management framework",
    "7": "ICT systems, protocols and tools",
    "8": "Identification",
    "9": "Protection and prevention",
    "10": "Detection",
    "11": "Response and recovery",
    "12": "Backup policies and procedures, restoration and recovery procedures and methods",
    "13": "Learning and evolving",
    "14": "Communication",
}
ARTICLE_ORDER = {a: i for i, a in enumerate(CHAPTER_II)}


def zulu(value: object, field: str, error: type[ValueError]) -> datetime:
    if not isinstance(value, str) or not ZULU.match(value):
        raise error(f"{field} must be a Zulu instant YYYY-MM-DDTHH:MM:SSZ, got {value!r}")
    return datetime.strptime(value, FMT).replace(tzinfo=UTC)


def unset(value: object) -> bool:
    """Unset: ``None``, or ``""`` as n8n supplies an unset variable."""
    return value in (None, "")


def pointer(value: object, field: str, error: type[ValueError]) -> str:
    if not isinstance(value, str) or not POINTER.match(value):
        raise error(f"{field} is not a reference: {value!r}")
    return value


def playbook(value: object, field: str, error: type[ValueError]) -> str:
    if not isinstance(value, str) or not PLAYBOOK.match(value):
        raise error(f"{field} must be a playbook stable id playbook.<slug>@v<n>, got {value!r}")
    return value


def boolean(value: object, field: str, error: type[ValueError]) -> bool:
    """A real boolean. The string ``"false"`` is truthy in most runtimes."""
    if not isinstance(value, bool):
        raise error(f"{field} must be a boolean, got {value!r}")
    return value


def exact_keys(value: object, keys: set, field: str, error: type[ValueError]) -> dict:
    if not isinstance(value, dict) or set(value) != keys:
        raise error(f"{field} must be an object with exactly {sorted(keys)}")
    return value


def choice(value: object, allowed: tuple, field: str, error: type[ValueError]) -> str:
    if value not in allowed:
        raise error(f"{field} must be one of {list(allowed)}, got {value!r}")
    return value


def items(value: object, field: str, error: type[ValueError]) -> list:
    if not isinstance(value, list):
        raise error(f"{field} must be a list")
    return value


def article(value: object, field: str, error: type[ValueError]) -> str:
    """A Chapter II article number, as a string: ``"5"`` to ``"14"``."""
    if value not in CHAPTER_II:
        raise error(f"{field} must be a DORA Chapter II article {list(CHAPTER_II)}, got {value!r}")
    return value


def articles(value: object, field: str, error: type[ValueError]) -> list:
    """Distinct Chapter II articles, in the Regulation's order."""
    arts = [article(a, f"{field}[{i}]", error) for i, a in enumerate(items(value, field, error))]
    if not arts:
        raise error(f"{field} must name at least one article")
    if len(set(arts)) != len(arts):
        raise error(f"{field} lists an article twice")
    return sorted(arts, key=ARTICLE_ORDER.__getitem__)


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(*parts: str) -> str:
    return hashlib.sha256("\u001f".join(parts).encode("utf-8")).hexdigest()


def step_output(value: object, keys: set, name: str, error: type[ValueError]) -> dict:
    if not isinstance(value, dict) or not keys <= set(value):
        raise error(f"{name} must be the corresponding step output")
    return value
