"""Per-article coverage scoring for the dora_ict_risk_selfassess playbook.

Backs the ``score per-section coverage`` step: each in-scope Chapter II
article is placed in one bucket of the operator's coverage rubric.

* ``present_and_current`` — at least one mapped record captured within the
  article's freshness threshold of the scoring instant.
* ``present_but_stale`` — mapped records exist, but the freshest is older
  than the threshold.
* ``absent_with_declared_exception`` — no mapped record, and a declared
  exception under the framework, naming its compensating measure, is in
  force at the scoring instant: approved by then and not yet expired.
* ``absent_uncovered`` — no mapped record and no exception in force. An
  exception that has expired is recorded as expired, and does not cover.

The rubric is complete or refused: every in-scope article has a freshness
threshold. An exception for an article that has evidence is recorded and
changes nothing. When scoring could not finish inside the operator's
self-assessment deadline the step is called with ``deadline_missed`` and
every article is ``unscored``; the attestation counts that as uncovered.
The bucket follows from the evidence, so no inconsistent pairing (current
with no evidence) can be produced.
"""

from __future__ import annotations

from datetime import timedelta

from ._common import (
    article,
    boolean,
    canonical,
    digest,
    exact_keys,
    items,
    pointer,
    step_output,
    unset,
    zulu,
)

__all__ = ["BUCKETS", "InvalidCoverageScoringError", "score_section_coverage"]

BUCKETS: tuple[str, ...] = (
    "present_and_current",
    "present_but_stale",
    "absent_with_declared_exception",
    "absent_uncovered",
    "unscored",
)
_MAPPING_KEYS = {"mapping_id", "sections"}


class InvalidCoverageScoringError(ValueError):
    """Inputs are malformed, incomplete or postdate the scoring."""


def score_section_coverage(
    mapping: dict, freshness_days: dict, exceptions: list, deadline_missed: bool, scored_at: str
) -> dict:
    """Score every in-scope article.

    Parameters
    ----------
    mapping
        The map-evidence-to-sections output.
    freshness_days
        ``{article: days}`` for exactly the in-scope articles; a positive
        integer each.
    exceptions
        ``[{article, exception_ref, compensating_measure_ref, approved_at,
        expires_at}]``; ``expires_at`` unset for an open-ended exception.
    deadline_missed
        Whether scoring missed the operator's self-assessment deadline.
    scored_at
        Zulu instant.
    """
    err = InvalidCoverageScoringError
    m = step_output(mapping, _MAPPING_KEYS, "mapping", err)
    at = zulu(scored_at, "scored_at", err)
    missed = boolean(deadline_missed, "deadline_missed", err)
    scope = [s["article"] for s in m["sections"]]
    if not isinstance(freshness_days, dict) or set(freshness_days) != set(scope):
        raise err(f"freshness_days must give a threshold for exactly the in-scope articles {scope}")
    for art, days in freshness_days.items():
        if not isinstance(days, int) or isinstance(days, bool) or days < 1:
            raise err(f"freshness_days[{art}] must be a positive integer, got {days!r}")

    declared: dict[str, list] = {a: [] for a in scope}
    refs = set()
    for i, x in enumerate(items(exceptions, "exceptions", err)):
        f = f"exceptions[{i}]"
        exact_keys(
            x,
            {"article", "exception_ref", "compensating_measure_ref", "approved_at", "expires_at"},
            f,
            err,
        )
        art = article(x["article"], f"{f}.article", err)
        if art not in declared:
            raise err(f"{f} is for Art. {art}, which this review does not assess")
        ref = pointer(x["exception_ref"], f"{f}.exception_ref", err)
        if ref in refs:
            raise err(f"{ref} is listed twice")
        refs.add(ref)
        approved = zulu(x["approved_at"], f"{f}.approved_at", err)
        if approved > at:
            raise err(f"{f} is approved after the scoring instant")
        expires = None if unset(x["expires_at"]) else zulu(x["expires_at"], f"{f}.expires_at", err)
        if expires is not None and expires <= approved:
            raise err(f"{f} expires before it is approved")
        declared[art].append(
            {
                "exception_ref": ref,
                "compensating_measure_ref": pointer(
                    x["compensating_measure_ref"], f"{f}.compensating_measure_ref", err
                ),
                "in_force": expires is None or expires > at,
            }
        )

    sections = []
    for s in m["sections"]:
        art = s["article"]
        stamps = [
            zulu(r["captured_at"], "mapping evidence captured_at", err) for r in s["evidence"]
        ]
        if any(t > at for t in stamps):
            raise err(f"Art. {art} has evidence captured after the scoring instant")
        in_force = [x for x in declared[art] if x["in_force"]]
        if missed:
            bucket = "unscored"
        elif stamps:
            fresh = at - max(stamps) <= timedelta(days=freshness_days[art])
            bucket = "present_and_current" if fresh else "present_but_stale"
        elif in_force:
            bucket = "absent_with_declared_exception"
        else:
            bucket = "absent_uncovered"
        sections.append(
            {
                "article": art,
                "bucket": bucket,
                "evidence_count": len(stamps),
                "freshest_at": max(r["captured_at"] for r in s["evidence"]) if stamps else None,
                "freshness_days": freshness_days[art],
                "exceptions": sorted(declared[art], key=lambda x: x["exception_ref"]),
            }
        )
    record = {
        "mapping_id": m["mapping_id"],
        "deadline_missed": missed,
        "sections": sections,
        "scored_at": scored_at,
    }
    return {"scoring_id": digest("scoring", canonical(record)), **record}
