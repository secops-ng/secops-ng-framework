"""Primitives bound by the synthetic playbooks in ``test_reference_run.py``.

They live in a module of their own because a binding names its primitive by
dotted path, exactly as the canonical playbooks do.
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field


class Band(enum.Enum):
    LOW = "low"
    HIGH = "high"


@dataclass(frozen=True)
class Record:
    value: str
    band: Band = Band.LOW
    nested: dict[str, object] = field(default_factory=dict)


def make_record(*, value: str) -> Record:
    return Record(value=value, nested={"inner": f"{value}-inner"})


def echo(*, value: object) -> object:
    return value


def is_high(*, value: str) -> bool:
    return value == "high"


def band_of(*, value: str) -> Band:
    return Band(value)


def join(*, first: str, second: str | None = None) -> str:
    return first if second is None else f"{first}+{second}"


def needs_text(*, text: str) -> str:
    return text.upper()


def boom(*, value: str) -> str:
    raise RuntimeError(f"cannot handle {value}")
