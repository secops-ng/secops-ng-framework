"""Evidence collection for the nis2_self_assessment playbook.

Backs the ``collect clause evidence`` step: the per-window view of the
evidence the operator's playbooks produced, keyed on the ten
cybersecurity risk-management measures of Directive (EU) 2022/2555,
Art. 21(2)(a) to (j).

* **The whole Article, always.** Art. 21(2) says the measures "shall
  include at least" all ten points, so the atom set is fixed at
  ``nis2:art-21-2-a`` to ``nis2:art-21-2-j`` and no run assesses a subset.
* **The run has a reason.** NIS2 sets no self-assessment cadence; the
  operator documents one. A run is a ``scheduled_review`` on that cadence,
  an ``on_demand`` attestation, or a ``supervisory_request``: for an
  essential entity a request under Art. 32(2)(e) or (g), for an important
  entity one under Art. 33(2)(d) or (f), which Art. 33(1) makes ex post.
  Every trigger but the scheduled review names the request behind it.
* **Evidence is attributed or refused.** Each record names the playbook
  that produced it and when. A record outside the window is excluded and
  listed, not silently dropped; a record without attribution, or listed
  twice, is refused.
* **An attestation is not its own evidence.** Every Art. 21(2) atom names
  this playbook among those it anchors, so an earlier attestation would
  otherwise count as evidence for every point it attested. A record this
  playbook produced is excluded and listed apart.

Read-only and pure: the evidence store and the producing playbooks stay
adapter-bound. The identifier is a digest of the window and its content,
so a replay recovers it.
"""

from __future__ import annotations

from ._common import (
    CLAUSE_ATOMS,
    canonical,
    choice,
    digest,
    exact_keys,
    items,
    playbook,
    pointer,
    unset,
    zulu,
)

__all__ = ["TRIGGERS", "InvalidEvidenceCollectionError", "collect_clause_evidence"]

SELF = "playbook.nis2_self_assessment@"
TRIGGERS: tuple[str, ...] = ("scheduled_review", "on_demand", "supervisory_request")


class InvalidEvidenceCollectionError(ValueError):
    """Inputs are malformed, unattributed or inconsistent."""


def collect_clause_evidence(
    assessment_window: str,
    window_start: str,
    window_end: str,
    trigger: str,
    trigger_ref: str | None,
    evidence_records: list,
    collected_at: str,
) -> dict:
    """Compose the evidence set for one self-assessment window.

    Parameters
    ----------
    assessment_window
        Reference naming the self-assessment cohort.
    window_start / window_end
        Zulu bounds of the window, inclusive.
    trigger
        One of :data:`TRIGGERS`.
    trigger_ref
        The on-demand or supervisory request behind the run; unset exactly
        for ``scheduled_review``.
    evidence_records
        ``[{evidence_ref, playbook, captured_at}]``; ``playbook`` is the
        producing playbook's stable id.
    collected_at
        Zulu instant, not before ``window_end``.
    """
    err = InvalidEvidenceCollectionError
    window = pointer(assessment_window, "assessment_window", err)
    start, end = zulu(window_start, "window_start", err), zulu(window_end, "window_end", err)
    if end < start:
        raise err("window_end precedes window_start")
    if zulu(collected_at, "collected_at", err) < end:
        raise err("evidence cannot be collected before the window closes")
    why = choice(trigger, TRIGGERS, "trigger", err)
    if why == "scheduled_review":
        if not unset(trigger_ref):
            raise err("a scheduled review names no request")
        ref = None
    else:
        ref = pointer(trigger_ref, "trigger_ref", err)

    records, excluded, own, seen = [], [], [], set()
    for i, r in enumerate(items(evidence_records, "evidence_records", err)):
        f = f"evidence_records[{i}]"
        exact_keys(r, {"evidence_ref", "playbook", "captured_at"}, f, err)
        eref = pointer(r["evidence_ref"], f"{f}.evidence_ref", err)
        if eref in seen:
            raise err(f"{eref} is listed twice")
        seen.add(eref)
        producer = playbook(r["playbook"], f"{f}.playbook", err)
        at = zulu(r["captured_at"], f"{f}.captured_at", err)
        if producer.startswith(SELF):
            own.append(eref)
        elif start <= at <= end:
            records.append(
                {"evidence_ref": eref, "playbook": producer, "captured_at": r["captured_at"]}
            )
        else:
            excluded.append(eref)

    record = {
        "assessment_window": window,
        "window_start": window_start,
        "window_end": window_end,
        "trigger": why,
        "trigger_ref": ref,
        "clause_atoms": list(CLAUSE_ATOMS),
        "records": sorted(records, key=lambda r: r["evidence_ref"]),
        "excluded_outside_window": sorted(excluded),
        "excluded_own_attestations": sorted(own),
        "collected_at": collected_at,
    }
    return {"evidence_set_id": digest("evidence", window, canonical(record)), **record}
