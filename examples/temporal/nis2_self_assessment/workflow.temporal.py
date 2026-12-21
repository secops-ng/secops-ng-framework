# AUTO-GENERATED — do not edit by hand.
# Source: SecOps-NG CACAO v2 playbook (see x_secops_ng.stable_id below).
# Regenerate via `python -m compilers.temporal <playbook.cacao.json>`.
#
# This file is a stub. Workflow control flow and activity bodies are
# intentionally NotImplementedError until a human integrator wires them
# to the operator's runtime.
"""Generated Temporal stub. See module-level metadata in the workflow docstring."""
from __future__ import annotations

from datetime import timedelta

from temporalio import activity, workflow
from temporalio.common import RetryPolicy

from opentelemetry import trace

_TRACER = trace.get_tracer(__name__)

from ._audit_mirror import AuditRecord, AuditTrail

@activity.defn
async def collect_clause_evidence(assessment_window: str, window_start: str, window_end: str, trigger: str, trigger_ref: str, evidence_records: str, collected_at: str) -> dict[str, object]:
    """Compose the evidence set for the window from the operator's evidence store: the reason for the run (a scheduled review names no request; an on-demand or supervisory run names its request), the fixed ten atoms nis2:art-21-2-a to -j, and every attributed record captured inside the window. A record outside the window is excluded and listed; a record this playbook produced is excluded and listed apart, so an earlier attestation never counts as evidence; a record without attribution, or listed twice, is refused. Read-only against the store. Produces __evidence_set__, from which __evidence_set_id__ is extracted.

    CACAO step_id: action--91000000-0000-4000-8000-000000000002
    """
    with _TRACER.start_as_current_span(
        name='activity.action--91000000-0000-4000-8000-000000000002',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000002', 'secops_ng.step.name': 'collect clause evidence', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'collect_clause_evidence'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--91000000-0000-4000-8000-000000000002', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000002', 'secops_ng.step.name': 'collect clause evidence', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'collect_clause_evidence'})
        )
        from content.playbooks.nis2_self_assessment.primitives.collection import collect_clause_evidence
        __evidence_set__ = collect_clause_evidence(assessment_window=__assessment_window__, window_start=__window_start__, window_end=__window_end__, trigger=__trigger__, trigger_ref=__trigger_ref__, evidence_records=__evidence_records__, collected_at=__collected_at__)

COLLECT_CLAUSE_EVIDENCE_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def map_evidence_to_clauses(evidence_set: dict[str, object], atom_index: str, playbook_overlays: dict[str, object]) -> dict[str, object]:
    """Bind each collected record to every Art. 21(2) point whose atoms in the NIS2 mapping index name its producing playbook, keeping the atoms that bound it; a point can have more than one atom. Atoms outside Art. 21(2) are ignored. Every point is enumerated, with or without evidence, and a record no point binds is kept as unbound rather than dropped. Where the operator supplies a producing playbook's control, telemetry and metric refs, its records carry them. The index is refused unless it carries the playbook's own ten atoms, each citing its own point. Produces __clause_mapping__, from which __mapping_id__ is extracted.

    CACAO step_id: action--91000000-0000-4000-8000-000000000003
    """
    with _TRACER.start_as_current_span(
        name='activity.action--91000000-0000-4000-8000-000000000003',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000003', 'secops_ng.step.name': 'map evidence to clauses', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'map_evidence_to_clauses'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--91000000-0000-4000-8000-000000000003', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000003', 'secops_ng.step.name': 'map evidence to clauses', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'map_evidence_to_clauses'})
        )
        from content.playbooks.nis2_self_assessment.primitives.mapping import map_evidence_to_clauses
        __clause_mapping__ = map_evidence_to_clauses(evidence_set=__evidence_set__, atom_index=__atom_index__, playbook_overlays=__playbook_overlays__)

MAP_EVIDENCE_TO_CLAUSES_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def score_per_clause_coverage(clause_mapping: dict[str, object], freshness_days: dict[str, object], exceptions: str, deadline_missed: bool, scored_at: str) -> dict[str, object]:
    """Place each of the ten points in one bucket of the operator's rubric: present_and_current when a bound record is within the point's freshness threshold of the scoring instant, present_but_stale when the freshest is older, absent_with_declared_exception when there is no record and a declared exception naming its compensating measure is in force (approved and not expired), absent_uncovered otherwise. An exception does not waive a point; an expired one is recorded and does not cover. The rubric is refused unless every point has a threshold. When scoring missed the operator's deadline every point is unscored. Produces __clause_scoring__, from which __scoring_id__ is extracted.

    CACAO step_id: action--91000000-0000-4000-8000-000000000004
    """
    with _TRACER.start_as_current_span(
        name='activity.action--91000000-0000-4000-8000-000000000004',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000004', 'secops_ng.step.name': 'score per-clause coverage', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'score_per_clause_coverage'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--91000000-0000-4000-8000-000000000004', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000004', 'secops_ng.step.name': 'score per-clause coverage', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'score_per_clause_coverage'})
        )
        from content.playbooks.nis2_self_assessment.primitives.scoring import score_clause_coverage
        __clause_scoring__ = score_clause_coverage(mapping=__clause_mapping__, freshness_days=__freshness_days__, exceptions=__exceptions__, deadline_missed=__deadline_missed__, scored_at=__scored_at__)

SCORE_PER_CLAUSE_COVERAGE_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def report_attestation(evidence_set: dict[str, object], clause_mapping: dict[str, object], clause_scoring: dict[str, object], workflow_id: str, execution_id: str, attestation_captured_at: str) -> dict[str, object]:
    """Compose the dated attestation, typed by schemas/evidence/nis2-self-assessment.schema.json: the window and trigger, each point's bucket, evidence count and freshest capture, and the whole-Article verdict (all_present_and_current, mixed_with_declared_exceptions, partial_coverage_with_gaps, or uncovered; an unscored point counts as uncovered). The unbound evidence and both exclusion lists ride beside the verdict. The mapping must be of this evidence set and the scoring of this mapping. Always emitted. Handing the record to the operator's attestation sink is the adapter's work. Produces __attestation__, from which __attestation_id__ is extracted.

    CACAO step_id: action--91000000-0000-4000-8000-000000000005
    """
    with _TRACER.start_as_current_span(
        name='activity.action--91000000-0000-4000-8000-000000000005',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000005', 'secops_ng.step.name': 'report attestation', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'report_attestation'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--91000000-0000-4000-8000-000000000005', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000005', 'secops_ng.step.name': 'report attestation', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'report_attestation'})
        )
        from content.playbooks.nis2_self_assessment.primitives.attestation import compose_attestation
        __attestation__ = compose_attestation(evidence_set=__evidence_set__, mapping=__clause_mapping__, scoring=__clause_scoring__, workflow_id=__workflow_id__, execution_id=__execution_id__, captured_at=__attestation_captured_at__)

REPORT_ATTESTATION_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@workflow.defn
class PlaybookNis2SelfAssessmentV1Workflow:
    """The operator's self-assessment against the ten cybersecurity risk-management measures of NIS2 (Directive (EU) 2022/2555), Art. 21(2)(a) to (j), as one dated attestation per assessment window. Art. 21(2) says the measures shall include at least all ten points, so every run assesses the whole Article: the evidence the operator's other playbooks produced in the window is collected, bound to the points it discharges through the corpus's NIS2 mapping atoms (content/mappings/nis2/), scored per point against the operator's freshness thresholds and declared exceptions, and attested with a whole-Article verdict. NIS2 sets no self-assessment cadence, so a run is a scheduled review on the cadence the operator documents, an on-demand attestation, or the answer to a competent authority's request under Art. 32(2)(e) or (g) for an essential entity, or Art. 33(2)(d) or (f) for an important entity. An earlier attestation of this playbook is never counted as evidence. The attestation describes coverage; it does not certify compliance. The chain is linear: collect clause evidence, map evidence to clauses, score per-clause coverage, report attestation. Each action step is bound to a deterministic primitive under content/playbooks/nis2_self_assessment/primitives/; the evidence store, the exception register and the attestation sink stay operator-bound adapters. The attestation record is typed by schemas/evidence/nis2-self-assessment.schema.json. CACAO v2 + SecOps-NG content-model extensions.

    CACAO playbook id : playbook--91a2b3c4-0000-4000-8000-000000000001
    stable_id         : playbook.nis2_self_assessment@v1
    content_version   : 1.0.0
    maturity          : stable
    workflow_start    : start--91000000-0000-4000-8000-000000000001
    activities        : collect_clause_evidence, map_evidence_to_clauses, score_per_clause_coverage, report_attestation
    """

    @workflow.run
    async def run(self) -> None:
        with _TRACER.start_as_current_span(
            name='workflow.playbook.nis2_self_assessment@v1',
            attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0'},
        ):
            AuditTrail.current().append(
                AuditRecord(span_name='workflow.playbook.nis2_self_assessment@v1', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0'})
            )
            raise NotImplementedError(
                f"CACAO workflow lowering not implemented: stable_id='playbook.nis2_self_assessment@v1'"
            )

WORKFLOW = PlaybookNis2SelfAssessmentV1Workflow
ACTIVITIES = (collect_clause_evidence, map_evidence_to_clauses, score_per_clause_coverage, report_attestation,)
RETRY_POLICIES = (COLLECT_CLAUSE_EVIDENCE_RETRY_POLICY, MAP_EVIDENCE_TO_CLAUSES_RETRY_POLICY, SCORE_PER_CLAUSE_COVERAGE_RETRY_POLICY, REPORT_ATTESTATION_RETRY_POLICY,)
