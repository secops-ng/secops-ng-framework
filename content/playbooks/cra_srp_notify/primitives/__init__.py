"""Shared primitives for the cra_srp_notify playbook.

The single source of truth for the deterministic helpers the per-target
CORE action bodies (n8n, Temporal, LangGraph) bind against, for the
manufacturer's notification cascade under Regulation (EU) 2024/2847,
Art. 14:

* :mod:`.case` — :func:`open_case` (start of ``early_warning``). The clock,
  its basis, the coordinator CSIRT under Art. 14(7), and the 24-hour and
  72-hour deadlines.
* :mod:`.clocks` — :func:`final_report_due` (the two wait steps). The
  final-report deadline from its own anchor, or what it is waiting for.
* :mod:`.submissions` — :func:`compose_submission` and
  :func:`record_receipt` (``early_warning``, ``full_notification``,
  ``final_report``). Each stage's Art. 14 content, in order and to one
  CSIRT, and whether it was received on time.

Pure, offline and LLM-free: JSON-native inputs and outputs, no datetime
objects on the boundary. The single reporting platform, the durable timers
and the upstream classifier stay adapter-bound.
"""

from __future__ import annotations

from ._common import CLOCK_KINDS, EU_MEMBER_STATES
from .case import INCIDENT_GROUNDS, ROUTING_BASES, InvalidCaseError, open_case
from .clocks import ANCHORS, InvalidClockError, final_report_due
from .submissions import (
    ARTICLE,
    CONTENT,
    STAGES,
    InvalidSubmissionError,
    compose_submission,
    record_receipt,
)

__all__ = [
    "ANCHORS",
    "ARTICLE",
    "CLOCK_KINDS",
    "CONTENT",
    "EU_MEMBER_STATES",
    "INCIDENT_GROUNDS",
    "ROUTING_BASES",
    "STAGES",
    "InvalidCaseError",
    "InvalidClockError",
    "InvalidSubmissionError",
    "compose_submission",
    "final_report_due",
    "open_case",
    "record_receipt",
]
