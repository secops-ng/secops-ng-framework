"""The reportable case for the cra_srp_notify playbook.

Backs the start of the ``early_warning`` step: what is being reported, why
it is reportable, which CSIRT receives it, and the two deadlines that run
from awareness, under Regulation (EU) 2024/2847, Art. 14.

* **Two clocks, and the case says which.** An actively exploited
  vulnerability is notified under Art. 14(1), with its stages in Art.
  14(2); a severe incident having an impact on the security of the product
  under Art. 14(3), with its stages in Art. 14(4). The upstream playbook
  classifies; this primitive requires the basis: the exploitation evidence
  for a vulnerability, and for an incident at least one of the two Art.
  14(5) grounds.
* **One CSIRT for the whole case.** Art. 14(7) routes every submission to
  the CSIRT designated as coordinator of the Member State of the
  manufacturer's main establishment: where cybersecurity decisions on its
  products are predominantly taken, failing that its establishment with
  the most employees in the Union, and with no main establishment in the
  Union, through its authorised representative, importer, distributor, or
  where most users are, in that order. The case records the Member State
  and the basis, and the later stages go to the same CSIRT.
* **Deadlines from awareness.** The early warning is due 24 hours after the
  manufacturer became aware, and the vulnerability or incident
  notification 72 hours after, for both clocks (Art. 14(2)(a)-(b),
  14(4)(a)-(b)). They are exact offsets, which never fall later than the
  same periods reckoned under Regulation (EEC, Euratom) No 1182/71. The
  final report runs from a later event and is computed by
  :func:`~.clocks.final_report_due`.

The identifier is a digest of the case record, so a replay recovers it.
"""

from __future__ import annotations

from datetime import timedelta

from ._common import (
    CLOCK_KINDS,
    canonical,
    choice,
    digest,
    iso,
    items,
    member_state,
    pointer,
    unset,
    zulu,
)

__all__ = [
    "INCIDENT_GROUNDS",
    "ROUTING_BASES",
    "InvalidCaseError",
    "open_case",
]

# Art. 14(5)(a) and (b).
INCIDENT_GROUNDS: tuple[str, ...] = ("security_functions_affected", "malicious_code")
# Art. 14(7): the main establishment, its fallback, and the order for a manufacturer without one
# in the Union.
ROUTING_BASES: tuple[str, ...] = (
    "main_establishment",
    "establishment_with_most_employees",
    "authorised_representative",
    "importer",
    "distributor",
    "most_users",
)


class InvalidCaseError(ValueError):
    """Inputs are malformed or do not establish a reportable case."""


def open_case(
    case_id: str,
    clock_kind: str,
    awareness_at: str,
    exploitation_evidence_ref: str | None,
    incident_grounds: list,
    coordinator_member_state: str,
    routing_basis: str,
    opened_at: str,
) -> dict:
    """Open the reportable case and its awareness-anchored deadlines.

    Parameters
    ----------
    case_id
        The upstream playbook's case reference.
    clock_kind
        One of :data:`~._common.CLOCK_KINDS`.
    awareness_at
        Zulu instant the manufacturer became aware.
    exploitation_evidence_ref
        The evidence of active exploitation; set exactly for an actively
        exploited vulnerability.
    incident_grounds
        The Art. 14(5) grounds, from :data:`INCIDENT_GROUNDS`; at least one
        for a severe incident, none for a vulnerability.
    coordinator_member_state
        The Member State whose coordinator CSIRT receives the case.
    routing_basis
        One of :data:`ROUTING_BASES`.
    opened_at
        Zulu instant, not before ``awareness_at``.
    """
    err = InvalidCaseError
    case = pointer(case_id, "case_id", err)
    kind = choice(clock_kind, CLOCK_KINDS, "clock_kind", err)
    aware = zulu(awareness_at, "awareness_at", err)
    if zulu(opened_at, "opened_at", err) < aware:
        raise err("a case cannot be opened before the manufacturer became aware")
    grounds = items(incident_grounds, "incident_grounds", err)
    for i, g in enumerate(grounds):
        choice(g, INCIDENT_GROUNDS, f"incident_grounds[{i}]", err)
    if len(set(grounds)) != len(grounds):
        raise err("incident_grounds lists a ground twice")
    if kind == "actively_exploited_vulnerability":
        evidence = pointer(exploitation_evidence_ref, "exploitation_evidence_ref", err)
        if grounds:
            raise err("a vulnerability case carries no Art. 14(5) incident grounds")
    else:
        if not unset(exploitation_evidence_ref):
            raise err("a severe-incident case carries no exploitation evidence")
        if not grounds:
            raise err("a severe incident needs at least one Art. 14(5) ground")
        evidence = None

    record = {
        "case_id": case,
        "clock_kind": kind,
        "awareness_at": awareness_at,
        "exploitation_evidence_ref": evidence,
        "incident_grounds": [g for g in INCIDENT_GROUNDS if g in grounds],
        "coordinator_member_state": member_state(
            coordinator_member_state, "coordinator_member_state", err
        ),
        "routing_basis": choice(routing_basis, ROUTING_BASES, "routing_basis", err),
        "early_warning_due_at": iso(aware + timedelta(hours=24)),
        "notification_due_at": iso(aware + timedelta(hours=72)),
        "opened_at": opened_at,
    }
    return {"case_ref": digest("case", canonical(record)), **record}
