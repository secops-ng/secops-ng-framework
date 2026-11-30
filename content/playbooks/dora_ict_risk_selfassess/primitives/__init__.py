"""Shared primitives for the dora_ict_risk_selfassess playbook.

The single source of truth for the deterministic helpers the per-target
CORE action bodies (n8n, Temporal, LangGraph) bind against, one per action
step of the review of the ICT risk management framework under Regulation
(EU) 2022/2554, Art. 6(5):

* :mod:`.collection` — :func:`collect_section_evidence` (collect section
  evidence). The review's Art. 6(5) trigger, the articles assessed and those
  left out, and attributed evidence inside the window.
* :mod:`.mapping` — :func:`map_evidence_to_sections` (map evidence to
  sections). Records bound to Chapter II articles through the corpus's DORA
  mapping atoms; every in-scope article enumerated, unbound evidence kept.
* :mod:`.scoring` — :func:`score_section_coverage` (score per-section
  coverage). The four-bucket rubric per article, exceptions in force only,
  and ``unscored`` when the deadline was missed.
* :mod:`.attestation` — :func:`compose_attestation` (report attestation).
  The dated record with its verdict, and whether it covers the whole
  Chapter.

Pure, offline and LLM-free: JSON-native inputs and outputs, no datetime
objects on the boundary. The evidence store, the atom index, the exception
register and the attestation sink stay adapter-bound operator surfaces.
"""

from __future__ import annotations

from ._common import CHAPTER_II
from .attestation import VERDICTS, InvalidAttestationError, compose_attestation
from .collection import TRIGGERS, InvalidEvidenceCollectionError, collect_section_evidence
from .mapping import InvalidSectionMappingError, map_evidence_to_sections
from .scoring import BUCKETS, InvalidCoverageScoringError, score_section_coverage

__all__ = [
    "BUCKETS",
    "CHAPTER_II",
    "TRIGGERS",
    "VERDICTS",
    "InvalidAttestationError",
    "InvalidCoverageScoringError",
    "InvalidEvidenceCollectionError",
    "InvalidSectionMappingError",
    "collect_section_evidence",
    "compose_attestation",
    "map_evidence_to_sections",
    "score_section_coverage",
]
