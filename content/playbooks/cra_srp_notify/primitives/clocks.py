"""The final-report deadline for the cra_srp_notify playbook.

Backs the two wait steps. The 72-hour wait reads ``notification_due_at``
from the case; the final-report wait needs this primitive, because neither
final-report deadline runs from awareness:

* **Actively exploited vulnerability.** The final report is due "no later
  than 14 days after a corrective or mitigating measure is available"
  (Regulation (EU) 2024/2847, Art. 14(2)(c)): 14 days after the instant the
  upstream playbook reports the measure available.
* **Severe incident.** The final report is due "within one month after the
  submission of the incident notification" (Art. 14(4)(c)): one calendar
  month after the notification's confirmed submission, on the same date or,
  where the month is shorter, its last day.

Until its anchor event has happened the deadline is ``None`` and the record
says what it is waiting for, so the wait step never sleeps on an invented
date. Exact offsets never fall later than the same periods reckoned under
Regulation (EEC, Euratom) No 1182/71.
"""

from __future__ import annotations

from datetime import timedelta

from ._common import add_month, iso, step_output, unset, zulu

__all__ = ["ANCHORS", "InvalidClockError", "final_report_due"]

ANCHORS: dict[str, str] = {
    "actively_exploited_vulnerability": "corrective_measure_available",
    "severe_incident": "incident_notification_submitted",
}
_CASE_KEYS = {"case_ref", "clock_kind", "awareness_at"}
_RECEIPT_KEYS = {"case_ref", "stage", "submitted_at"}


class InvalidClockError(ValueError):
    """Inputs are malformed or belong to another case or clock."""


def final_report_due(
    case: dict, remedy_available_at: str | None, notification_receipt: dict | None
) -> dict:
    """The final-report deadline, or what it is still waiting for.

    Parameters
    ----------
    case
        The ``open_case`` output.
    remedy_available_at
        For a vulnerability: the Zulu instant a corrective or mitigating
        measure became available, once it has. Unset for an incident.
    notification_receipt
        For a severe incident: the ``record_receipt`` output of the incident
        notification, once submitted. Unset for a vulnerability.
    """
    err = InvalidClockError
    c = step_output(case, _CASE_KEYS, "case", err)
    kind = c["clock_kind"]
    anchor_at = None
    if kind == "actively_exploited_vulnerability":
        if not unset(notification_receipt):
            raise err("a vulnerability's final report does not run from the notification")
        if not unset(remedy_available_at):
            zulu(remedy_available_at, "remedy_available_at", err)
            anchor_at = remedy_available_at
        due = None if anchor_at is None else iso(zulu(anchor_at, "", err) + timedelta(days=14))
    else:
        if not unset(remedy_available_at):
            raise err("a severe incident's final report does not run from a remedy")
        if not unset(notification_receipt):
            r = step_output(notification_receipt, _RECEIPT_KEYS, "notification_receipt", err)
            if r["case_ref"] != c["case_ref"] or r["stage"] != "notification":
                raise err("notification_receipt is not this case's incident notification")
            anchor_at = r["submitted_at"]
        due = None if anchor_at is None else iso(add_month(zulu(anchor_at, "", err)))
    return {
        "case_ref": c["case_ref"],
        "clock_kind": kind,
        "anchor": ANCHORS[kind],
        "anchor_at": anchor_at,
        "final_report_due_at": due,
        "awaiting": due is None,
    }
