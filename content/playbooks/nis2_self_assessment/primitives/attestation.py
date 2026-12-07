"""Self-assessment attestation for the nis2_self_assessment playbook.

Backs the ``report attestation`` step: the dated record of the operator's
self-assessment against the ten cybersecurity risk-management measures of
Directive (EU) 2022/2555, Art. 21(2), the kind of documented evidence a
competent authority may request under Art. 32(2)(e) and (g) or, ex post,
Art. 33(2)(d) and (f).

* **Always emitted.** With every point covered, with gaps, and when
  scoring missed its deadline, so the chain from window to attestation is
  closed whatever happened.
* **The verdict counts all ten points.** ``all_present_and_current`` when
  every point is; ``mixed_with_declared_exceptions`` when the rest are
  covered by exceptions in force; ``partial_coverage_with_gaps`` when at
  least one point has evidence but another is stale or uncovered;
  ``uncovered`` when none has evidence. An ``unscored`` point counts as
  uncovered.
* **What was left out is on the record.** Unbound evidence, records
  outside the window and earlier attestations excluded from the evidence
  are all carried, so a reader can see what the verdict did not count.
* **The joins are checked.** The mapping must be of this evidence set and
  the scoring of this mapping.

``attestation_id`` is SHA-256(workflow_id | execution_id | captured_at), so
the three compile targets derive the same identifier.
"""

from __future__ import annotations

from ._common import CLAUSES, digest, pointer, step_output, zulu

__all__ = ["VERDICTS", "InvalidAttestationError", "compose_attestation"]

VERDICTS: tuple[str, ...] = (
    "all_present_and_current",
    "mixed_with_declared_exceptions",
    "partial_coverage_with_gaps",
    "uncovered",
)
_SET_KEYS = {
    "evidence_set_id",
    "assessment_window",
    "trigger",
    "trigger_ref",
    "window_start",
    "window_end",
    "excluded_outside_window",
    "excluded_own_attestations",
}
_MAPPING_KEYS = {"mapping_id", "evidence_set_id", "unbound_evidence"}
_SCORING_KEYS = {"scoring_id", "mapping_id", "deadline_missed", "clauses"}


class InvalidAttestationError(ValueError):
    """Inputs are malformed or the step outputs do not belong together."""


def _verdict(buckets: list) -> str:
    counted = ["absent_uncovered" if b == "unscored" else b for b in buckets]
    if all(b == "present_and_current" for b in counted):
        return VERDICTS[0]
    if all(b in ("present_and_current", "absent_with_declared_exception") for b in counted):
        return VERDICTS[1]
    if any(b.startswith("present_") for b in counted):
        return VERDICTS[2]
    return VERDICTS[3]


def compose_attestation(
    evidence_set: dict,
    mapping: dict,
    scoring: dict,
    workflow_id: str,
    execution_id: str,
    captured_at: str,
) -> dict:
    """Compose the dated self-assessment attestation.

    Parameters
    ----------
    evidence_set / mapping / scoring
        The three earlier step outputs of this run.
    workflow_id / execution_id / captured_at
        Folded into the deterministic ``attestation_id``.
    """
    err = InvalidAttestationError
    es = step_output(evidence_set, _SET_KEYS, "evidence_set", err)
    mp = step_output(mapping, _MAPPING_KEYS, "mapping", err)
    sc = step_output(scoring, _SCORING_KEYS, "scoring", err)
    if mp["evidence_set_id"] != es["evidence_set_id"]:
        raise err("the mapping is not of this evidence set")
    if sc["mapping_id"] != mp["mapping_id"]:
        raise err("the scoring is not of this mapping")
    if [c["clause"] for c in sc["clauses"]] != list(CLAUSES):
        raise err("the scoring does not cover the ten Art. 21(2) points")
    wid = pointer(workflow_id, "workflow_id", err)
    eid = pointer(execution_id, "execution_id", err)
    zulu(captured_at, "captured_at", err)

    return {
        "attestation_id": digest(wid, eid, captured_at),
        "assessment_window": es["assessment_window"],
        "window_start": es["window_start"],
        "window_end": es["window_end"],
        "trigger": es["trigger"],
        "trigger_ref": es["trigger_ref"],
        "verdict": _verdict([c["bucket"] for c in sc["clauses"]]),
        "scored": not sc["deadline_missed"],
        "clauses": [
            {
                "clause": c["clause"],
                "atom_id": f"nis2:art-21-2-{c['clause']}",
                "bucket": c["bucket"],
                "evidence_count": c["evidence_count"],
                "freshest_at": c["freshest_at"],
            }
            for c in sc["clauses"]
        ],
        "unbound_evidence": mp["unbound_evidence"],
        "excluded_outside_window": es["excluded_outside_window"],
        "excluded_own_attestations": es["excluded_own_attestations"],
        "evidence_set_id": es["evidence_set_id"],
        "mapping_id": mp["mapping_id"],
        "scoring_id": sc["scoring_id"],
        "workflow_id": wid,
        "execution_id": eid,
        "captured_at": captured_at,
    }
