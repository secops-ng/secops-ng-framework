"""Shared primitives for the nis2_self_assessment playbook.

The single source of truth for the deterministic helpers the per-target
CORE action bodies (n8n, Temporal, LangGraph) bind against, one per action
step of the operator's self-assessment against Directive (EU) 2022/2555,
Art. 21(2)(a) to (j):

* :mod:`.collection` — :func:`collect_clause_evidence` (collect clause
  evidence). The reason for the run, the fixed ten-atom set, and attributed
  evidence inside the window, the playbook's own earlier attestations
  excluded.
* :mod:`.mapping` — :func:`map_evidence_to_clauses` (map evidence to
  clauses). Records bound to Art. 21(2) points through the corpus's NIS2
  mapping atoms; every point enumerated, unbound evidence kept.
  :func:`atom_index_from_mappings` builds the atom index from the parsed
  ``content/mappings/nis2/`` documents.
* :mod:`.scoring` — :func:`score_clause_coverage` (score per-clause
  coverage). The four-bucket rubric per point, exceptions in force only,
  and ``unscored`` when the deadline was missed.
* :mod:`.attestation` — :func:`compose_attestation` (report attestation).
  The dated record with its whole-Article verdict.

Pure, offline and LLM-free: JSON-native inputs and outputs, no datetime
objects on the boundary. The evidence store, the atom index, the overlay
refs, the exception register and the attestation sink stay adapter-bound
operator surfaces.
"""

from __future__ import annotations

from ._common import CLAUSE_ATOMS, CLAUSES
from .attestation import VERDICTS, InvalidAttestationError, compose_attestation
from .collection import TRIGGERS, InvalidEvidenceCollectionError, collect_clause_evidence
from .mapping import (
    OVERLAY_KEYS,
    InvalidClauseMappingError,
    atom_index_from_mappings,
    map_evidence_to_clauses,
)
from .scoring import BUCKETS, InvalidCoverageScoringError, score_clause_coverage

__all__ = [
    "BUCKETS",
    "CLAUSES",
    "CLAUSE_ATOMS",
    "OVERLAY_KEYS",
    "TRIGGERS",
    "VERDICTS",
    "InvalidAttestationError",
    "InvalidClauseMappingError",
    "InvalidCoverageScoringError",
    "InvalidEvidenceCollectionError",
    "atom_index_from_mappings",
    "collect_clause_evidence",
    "compose_attestation",
    "map_evidence_to_clauses",
    "score_clause_coverage",
]
