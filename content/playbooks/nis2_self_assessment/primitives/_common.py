"""Shared boundary checks for the nis2_self_assessment primitives."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime

ZULU = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
POINTER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/@-]{0,255}$")
PLAYBOOK = re.compile(r"^playbook\.[a-z0-9][a-z0-9_]{0,63}@v[1-9][0-9]{0,3}$")
FMT = "%Y-%m-%dT%H:%M:%SZ"

# NIS2 (Directive (EU) 2022/2555) Art. 21(2): the measures that "shall include at least" these
# ten. The titles are shortened from the Directive's wording.
CLAUSES: dict[str, str] = {
    "a": "Policies on risk analysis and information system security",
    "b": "Incident handling",
    "c": "Business continuity, such as backup management and disaster recovery, and crisis "
    "management",
    "d": "Supply chain security",
    "e": "Security in network and information systems acquisition, development and "
    "maintenance, including vulnerability handling and disclosure",
    "f": "Policies and procedures to assess the effectiveness of cybersecurity risk-management "
    "measures",
    "g": "Basic cyber hygiene practices and cybersecurity training",
    "h": "Policies and procedures regarding the use of cryptography and, where appropriate, "
    "encryption",
    "i": "Human resources security, access control policies and asset management",
    "j": "Multi-factor or continuous authentication, secured voice, video and text "
    "communications and secured emergency communication systems, where appropriate",
}
# The playbook's fixed atom set: one mapping atom per clause, nis2:art-21-2-a ... -j.
CLAUSE_ATOMS: tuple[str, ...] = tuple(f"nis2:art-21-2-{c}" for c in CLAUSES)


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


def clause(value: object, field: str, error: type[ValueError]) -> str:
    """An Art. 21(2) point, as its letter: ``"a"`` to ``"j"``."""
    if value not in CLAUSES:
        raise error(f"{field} must be an Art. 21(2) point {list(CLAUSES)}, got {value!r}")
    return value


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(*parts: str) -> str:
    return hashlib.sha256("\u001f".join(parts).encode("utf-8")).hexdigest()


def step_output(value: object, keys: set, name: str, error: type[ValueError]) -> dict:
    if not isinstance(value, dict) or not keys <= set(value):
        raise error(f"{name} must be the corresponding step output")
    return value
