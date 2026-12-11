"""Shared boundary checks for the cra_srp_notify primitives."""

from __future__ import annotations

import calendar
import hashlib
import json
import re
from datetime import UTC, datetime

ZULU = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
POINTER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/@-]{0,255}$")
FMT = "%Y-%m-%dT%H:%M:%SZ"

# The two Art. 14 clocks of Regulation (EU) 2024/2847.
CLOCK_KINDS: tuple[str, ...] = ("actively_exploited_vulnerability", "severe_incident")

# EU Member States, ISO 3166-1 alpha-2 (Greece as GR).
EU_MEMBER_STATES: frozenset[str] = frozenset(
    "AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()
)


def zulu(value: object, field: str, error: type[ValueError]) -> datetime:
    if not isinstance(value, str) or not ZULU.match(value):
        raise error(f"{field} must be a Zulu instant YYYY-MM-DDTHH:MM:SSZ, got {value!r}")
    return datetime.strptime(value, FMT).replace(tzinfo=UTC)


def iso(moment: datetime) -> str:
    return moment.strftime(FMT)


def unset(value: object) -> bool:
    """Unset: ``None``, or ``""`` as n8n supplies an unset variable."""
    return value in (None, "")


def pointer(value: object, field: str, error: type[ValueError]) -> str:
    if not isinstance(value, str) or not POINTER.match(value):
        raise error(f"{field} is not a reference: {value!r}")
    return value


def optional_pointer(value: object, field: str, error: type[ValueError]) -> str | None:
    return None if unset(value) else pointer(value, field, error)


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


def member_state(value: object, field: str, error: type[ValueError]) -> str:
    if value not in EU_MEMBER_STATES:
        raise error(f"{field} must be an EU Member State (ISO 3166-1 alpha-2), got {value!r}")
    return value


def add_month(moment: datetime) -> datetime:
    """The same date and time one calendar month later, or the month's last day.

    One month from 31 January is the last day of February.
    """
    year, month = (moment.year + 1, 1) if moment.month == 12 else (moment.year, moment.month + 1)
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(*parts: str) -> str:
    return hashlib.sha256("\u001f".join(parts).encode("utf-8")).hexdigest()


def step_output(value: object, keys: set, name: str, error: type[ValueError]) -> dict:
    if not isinstance(value, dict) or not keys <= set(value):
        raise error(f"{name} must be the corresponding step output")
    return value
