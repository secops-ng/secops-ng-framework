"""Self-assessment attestation for the dora_ict_risk_selfassess playbook.

Backs the ``report attestation`` step: the dated record of the review of
the ICT risk management framework that Regulation (EU) 2022/2554,
Art. 6(5), requires the entity to be able to submit to its competent
authority on request.

* **Always emitted.** With every article covered, with gaps, and when
  scoring missed its deadline, so the chain from window to attestation is
  closed whatever happened.
* **The verdict counts what was assessed.** ``all_present_and_current``
  when every in-scope article is; ``mixed_with_declared_exceptions`` when
  the rest are covered by exceptions in force; ``partial_coverage_with_gaps``
  when at least one article has evidence but another is stale or
  uncovered; ``uncovered`` when none has evidence. An ``unscored`` article
  counts as uncovered.
* **A partial scope says so.** ``whole_chapter`` is true only when every
  Chapter II article from Art. 5 to Art. 14 was assessed, and the articles
  left out are on the record beside the verdict.
* **The joins are checked.** The mapping must be of this evidence set and
  the scoring of this mapping.

``attestation_id`` is SHA-256(workflow_id | execution_id | captured_at), so
the three compile targets derive the same identifier.
"""

from __future__ import annotations

from ._common import digest, pointer, step_output, zulu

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
    "scope_articles",
    "articles_not_assessed",
    "window_start",
    "window_end",
}
_MAPPING_KEYS = {"mapping_id", "evidence_set_id", "unbound_evidence"}
_SCORING_KEYS = {"scoring_id", "mapping_id", "deadline_missed", "sections"}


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
    if [s["article"] for s in sc["sections"]] != es["scope_articles"]:
        raise err("the scoring does not cover the articles in scope")
    wid = pointer(workflow_id, "workflow_id", err)
    eid = pointer(execution_id, "execution_id", err)
    zulu(captured_at, "captured_at", err)

    buckets = [s["bucket"] for s in sc["sections"]]
    return {
        "attestation_id": digest(wid, eid, captured_at),
        "assessment_window": es["assessment_window"],
        "window_start": es["window_start"],
        "window_end": es["window_end"],
        "trigger": es["trigger"],
        "trigger_ref": es["trigger_ref"],
        "verdict": _verdict(buckets),
        "scored": not sc["deadline_missed"],
        "whole_chapter": not es["articles_not_assessed"],
        "articles_not_assessed": es["articles_not_assessed"],
        "sections": [
            {
                "article": s["article"],
                "bucket": s["bucket"],
                "evidence_count": s["evidence_count"],
                "freshest_at": s["freshest_at"],
            }
            for s in sc["sections"]
        ],
        "unbound_evidence": mp["unbound_evidence"],
        "evidence_set_id": es["evidence_set_id"],
        "mapping_id": mp["mapping_id"],
        "scoring_id": sc["scoring_id"],
        "workflow_id": wid,
        "execution_id": eid,
        "captured_at": captured_at,
    }
