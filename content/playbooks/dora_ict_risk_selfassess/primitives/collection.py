"""Evidence collection for the dora_ict_risk_selfassess playbook.

Backs the ``collect section evidence`` step: the per-window view of the
evidence the operator's playbooks produced, keyed for a review of the ICT
risk management framework under Regulation (EU) 2022/2554, Art. 6(5).

* **The review has a reason.** Art. 6(5) requires the framework to be
  reviewed at least once a year (periodically for a microenterprise), upon
  a major ICT-related incident, and following supervisory instructions or
  conclusions from digital operational resilience testing or audit. The
  trigger is one of those five, and every trigger but the scheduled review
  names the event that caused it.
* **The scope is stated, and so is what it leaves out.** The run assesses
  the Chapter II articles it is given. Every Chapter II article from Art. 5
  to Art. 14 that is not in scope is listed in
  ``articles_not_assessed``, so a partial review cannot read as a
  whole-Chapter one.
* **Evidence is attributed or refused.** Each record names the playbook
  that produced it and when. A record outside the window is excluded and
  listed, not silently dropped; a record without attribution, or listed
  twice, is refused.
* **An attestation is not its own evidence.** The corpus's DORA atoms name
  this playbook among those they anchor, so an earlier attestation would
  otherwise count as evidence for the articles it attested. A record this
  playbook produced is excluded and listed apart.

Read-only and pure: the evidence store and the producing playbooks stay
adapter-bound. The identifier is a digest of the window and its content,
so a replay recovers it.
"""

from __future__ import annotations

from ._common import (
    CHAPTER_II,
    articles,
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

__all__ = ["TRIGGERS", "InvalidEvidenceCollectionError", "collect_section_evidence"]

SELF = "playbook.dora_ict_risk_selfassess@"
TRIGGERS: tuple[str, ...] = (
    "scheduled_review",
    "major_ict_incident",
    "supervisory_instruction",
    "testing_conclusion",
    "audit_conclusion",
)


class InvalidEvidenceCollectionError(ValueError):
    """Inputs are malformed, unattributed or inconsistent."""


def collect_section_evidence(
    assessment_window: str,
    window_start: str,
    window_end: str,
    trigger: str,
    trigger_ref: str | None,
    scope_articles: list,
    evidence_records: list,
    collected_at: str,
) -> dict:
    """Compose the evidence set for one review window.

    Parameters
    ----------
    assessment_window
        Reference naming the review cohort.
    window_start / window_end
        Zulu bounds of the window, inclusive.
    trigger
        One of :data:`TRIGGERS`.
    trigger_ref
        The incident, instruction, test or audit that triggered the review;
        unset exactly for ``scheduled_review``.
    scope_articles
        The Chapter II articles assessed, as strings (``"5"`` to ``"14"``).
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
            raise err("a scheduled review names no triggering event")
        ref = None
    else:
        ref = pointer(trigger_ref, "trigger_ref", err)
    scope = articles(scope_articles, "scope_articles", err)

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
        "scope_articles": scope,
        "articles_not_assessed": [a for a in CHAPTER_II if a not in scope],
        "records": sorted(records, key=lambda r: r["evidence_ref"]),
        "excluded_outside_window": sorted(excluded),
        "excluded_own_attestations": sorted(own),
        "collected_at": collected_at,
    }
    return {"evidence_set_id": digest("evidence", window, canonical(record)), **record}
