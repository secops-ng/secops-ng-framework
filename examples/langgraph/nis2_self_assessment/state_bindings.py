# AUTO-GENERATED — do not edit by hand.
# Source: SecOps-NG CACAO v2 playbook (see x_secops_ng.stable_id below).
# Regenerate via `python -m compilers.langgraph.state <playbook.cacao.json>`.
#
# This file is a stub. State reducers and tool bodies are intentionally
# raise NotImplementedError until a human integrator wires them to the
# operator's runtime.
"""Generated LangGraph state + tool bindings for playbook.nis2_self_assessment@v1."""
from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages

from opentelemetry import trace

_TRACER = trace.get_tracer(__name__)

from ._audit_mirror import AuditRecord, AuditTrail

class PlaybookNis2SelfAssessmentV1State(TypedDict, total=False):
    """LangGraph state for CACAO playbook playbook.nis2_self_assessment@v1.

    Playbook id: playbook--91a2b3c4-0000-4000-8000-000000000001

    Field origins:
      - playbook_variable: declared in playbook_variables
      - step_variable:     declared on a single workflow step
      - bookkeeping:       added by the compiler for graph control
    """
    # playbook_variable: __assessment_window__
    # Reference naming the self-assessment cohort this run reports against (for example window:2026-annual), not the run's wall-clock time.
    assessment_window: str
    # playbook_variable: __window_start__
    # Inclusive start of the window, a Zulu instant.
    window_start: str
    # playbook_variable: __window_end__
    # Inclusive end of the window, a Zulu instant.
    window_end: str
    # playbook_variable: __trigger__
    # Why the run happens: scheduled_review (on the cadence the operator documents), on_demand, or supervisory_request.
    trigger: str
    # playbook_variable: __trigger_ref__
    # The on-demand or supervisory request behind the run; left unset exactly for a scheduled_review.
    trigger_ref: str
    # playbook_variable: __evidence_records__
    # The evidence store's records for the window as a JSON list (CACAO has no list type): each with its evidence_ref, the stable id of the playbook that produced it, and its captured_at. A record without attribution is refused, not dropped.
    evidence_records: str
    # playbook_variable: __collected_at__
    # When the evidence was collected, a Zulu instant not before the window end.
    collected_at: str
    # playbook_variable: __atom_index__
    # The NIS2 mapping atoms as a JSON list of {atom_id, article, playbook_refs}, built from the parsed content/mappings/nis2/*.yaml documents by primitives.mapping.atom_index_from_mappings. Supplied by the adapter from the corpus as it stands; the map step refuses an index that lacks any of the playbook's own ten atoms.
    atom_index: str
    # playbook_variable: __playbook_overlays__
    # Optional content-model refs (control_refs, telemetry_refs, metric_refs) per producing playbook stable id, carried onto that playbook's records; may be empty.
    playbook_overlays: dict[str, object]
    # playbook_variable: __freshness_days__
    # The operator's freshness threshold in days for each of the ten points a to j; the rubric is refused unless every point has one.
    freshness_days: dict[str, object]
    # playbook_variable: __exceptions__
    # The operator's declared exceptions as a JSON list: each names its point, its reference, its compensating measure, when it was approved and when it expires (unset when open-ended). An exception covers an absent point only while it is in force; it does not waive the point.
    exceptions: str
    # playbook_variable: __deadline_missed__
    # True when scoring could not finish inside the operator's self-assessment deadline; every point is then unscored and the verdict counts it as uncovered.
    deadline_missed: bool
    # playbook_variable: __scored_at__
    # The scoring instant, a Zulu instant.
    scored_at: str
    # playbook_variable: __workflow_id__
    # Identifier of the workflow, folded into the attestation identifier.
    workflow_id: str
    # playbook_variable: __execution_id__
    # Identifier of this execution, folded into the attestation identifier.
    execution_id: str
    # playbook_variable: __attestation_captured_at__
    # When the attestation is composed, a Zulu instant folded into the attestation identifier.
    attestation_captured_at: str
    # playbook_variable: __evidence_set__
    # Envelope the collect step emits: the window, the trigger, the ten atoms, the attributed records inside the window, and the records excluded as outside the window or as this playbook's own earlier attestations. __evidence_set_id__ is extracted from it.
    evidence_set: dict[str, object]
    # playbook_variable: __evidence_set_id__
    # Identifier of the evidence set.
    evidence_set_id: str
    # playbook_variable: __clause_mapping__
    # Envelope the map step emits: all ten points, each with the records bound to it and the atoms that bound them, and the unbound evidence. __mapping_id__ is extracted from it.
    clause_mapping: dict[str, object]
    # playbook_variable: __mapping_id__
    # Identifier of the evidence-to-clause mapping.
    mapping_id: str
    # playbook_variable: __clause_scoring__
    # Envelope the score step emits: one bucket per point (present_and_current, present_but_stale, absent_with_declared_exception, absent_uncovered, or unscored when the deadline was missed), with the exceptions declared for it. __scoring_id__ is extracted from it.
    clause_scoring: dict[str, object]
    # playbook_variable: __scoring_id__
    # Identifier of the coverage scoring.
    scoring_id: str
    # playbook_variable: __attestation__
    # The dated attestation record, typed by schemas/evidence/nis2-self-assessment.schema.json and handed to the operator's attestation sink. Always emitted, with gaps and when scoring missed its deadline. __attestation_id__ is extracted from it.
    attestation: dict[str, object]
    # playbook_variable: __attestation_id__
    # Identifier of the attestation: SHA-256 of the workflow id, execution id and capture instant, so the three targets derive the same value.
    attestation_id: str
    # bookkeeping
    # Per-step status map keyed by CACAO step_id. Conventional values: 'pending', 'running', 'ok', 'failed', 'awaiting-human'. The graph builder writes here; conditional-edge routers read it.
    step_status: dict[str, str]
    # bookkeeping
    # Accumulated error messages from failed steps. Use a reducer that appends (e.g. operator.add) when wiring into StateGraph.
    errors: list[str]
    # bookkeeping
    # LangGraph/LangChain message channel for the agentic-extension surface. An LLM-driven node reads/writes here; non-LLM playbooks leave it empty.
    messages: Annotated[list[AnyMessage], add_messages]

@tool
async def collect_clause_evidence(assessment_window: str, window_start: str, window_end: str, trigger: str, trigger_ref: str, evidence_records: str, collected_at: str) -> dict[str, object]:
    """Compose the evidence set for the window from the operator's evidence store: the reason for the run (a scheduled review names no request; an on-demand or supervisory run names its request), the fixed ten atoms nis2:art-21-2-a to -j, and every attributed record captured inside the window. A record outside the window is excluded and listed; a record this playbook produced is excluded and listed apart, so an earlier attestation never counts as evidence; a record without attribution, or listed twice, is refused. Read-only against the store. Produces __evidence_set__, from which __evidence_set_id__ is extracted.

    CACAO step_id : action--91000000-0000-4000-8000-000000000002
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--91000000-0000-4000-8000-000000000002',
        attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000002', 'secops_ng.step.name': 'collect clause evidence', 'secops_ng.tool.name': 'collect_clause_evidence', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--91000000-0000-4000-8000-000000000002', attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000002', 'secops_ng.step.name': 'collect clause evidence', 'secops_ng.tool.name': 'collect_clause_evidence', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.nis2_self_assessment.primitives.collection import collect_clause_evidence
        __evidence_set__ = collect_clause_evidence(assessment_window=__assessment_window__, window_start=__window_start__, window_end=__window_end__, trigger=__trigger__, trigger_ref=__trigger_ref__, evidence_records=__evidence_records__, collected_at=__collected_at__)

@tool
async def map_evidence_to_clauses(evidence_set: dict[str, object], atom_index: str, playbook_overlays: dict[str, object]) -> dict[str, object]:
    """Bind each collected record to every Art. 21(2) point whose atoms in the NIS2 mapping index name its producing playbook, keeping the atoms that bound it; a point can have more than one atom. Atoms outside Art. 21(2) are ignored. Every point is enumerated, with or without evidence, and a record no point binds is kept as unbound rather than dropped. Where the operator supplies a producing playbook's control, telemetry and metric refs, its records carry them. The index is refused unless it carries the playbook's own ten atoms, each citing its own point. Produces __clause_mapping__, from which __mapping_id__ is extracted.

    CACAO step_id : action--91000000-0000-4000-8000-000000000003
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--91000000-0000-4000-8000-000000000003',
        attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000003', 'secops_ng.step.name': 'map evidence to clauses', 'secops_ng.tool.name': 'map_evidence_to_clauses', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--91000000-0000-4000-8000-000000000003', attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000003', 'secops_ng.step.name': 'map evidence to clauses', 'secops_ng.tool.name': 'map_evidence_to_clauses', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.nis2_self_assessment.primitives.mapping import map_evidence_to_clauses
        __clause_mapping__ = map_evidence_to_clauses(evidence_set=__evidence_set__, atom_index=__atom_index__, playbook_overlays=__playbook_overlays__)

@tool
async def score_per_clause_coverage(clause_mapping: dict[str, object], freshness_days: dict[str, object], exceptions: str, deadline_missed: bool, scored_at: str) -> dict[str, object]:
    """Place each of the ten points in one bucket of the operator's rubric: present_and_current when a bound record is within the point's freshness threshold of the scoring instant, present_but_stale when the freshest is older, absent_with_declared_exception when there is no record and a declared exception naming its compensating measure is in force (approved and not expired), absent_uncovered otherwise. An exception does not waive a point; an expired one is recorded and does not cover. The rubric is refused unless every point has a threshold. When scoring missed the operator's deadline every point is unscored. Produces __clause_scoring__, from which __scoring_id__ is extracted.

    CACAO step_id : action--91000000-0000-4000-8000-000000000004
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--91000000-0000-4000-8000-000000000004',
        attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000004', 'secops_ng.step.name': 'score per-clause coverage', 'secops_ng.tool.name': 'score_per_clause_coverage', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--91000000-0000-4000-8000-000000000004', attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000004', 'secops_ng.step.name': 'score per-clause coverage', 'secops_ng.tool.name': 'score_per_clause_coverage', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.nis2_self_assessment.primitives.scoring import score_clause_coverage
        __clause_scoring__ = score_clause_coverage(mapping=__clause_mapping__, freshness_days=__freshness_days__, exceptions=__exceptions__, deadline_missed=__deadline_missed__, scored_at=__scored_at__)

@tool
async def report_attestation(evidence_set: dict[str, object], clause_mapping: dict[str, object], clause_scoring: dict[str, object], workflow_id: str, execution_id: str, attestation_captured_at: str) -> dict[str, object]:
    """Compose the dated attestation, typed by schemas/evidence/nis2-self-assessment.schema.json: the window and trigger, each point's bucket, evidence count and freshest capture, and the whole-Article verdict (all_present_and_current, mixed_with_declared_exceptions, partial_coverage_with_gaps, or uncovered; an unscored point counts as uncovered). The unbound evidence and both exclusion lists ride beside the verdict. The mapping must be of this evidence set and the scoring of this mapping. Always emitted. Handing the record to the operator's attestation sink is the adapter's work. Produces __attestation__, from which __attestation_id__ is extracted.

    CACAO step_id : action--91000000-0000-4000-8000-000000000005
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--91000000-0000-4000-8000-000000000005',
        attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000005', 'secops_ng.step.name': 'report attestation', 'secops_ng.tool.name': 'report_attestation', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--91000000-0000-4000-8000-000000000005', attributes={'secops_ng.playbook.id': 'playbook--91a2b3c4-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--91000000-0000-4000-8000-000000000005', 'secops_ng.step.name': 'report attestation', 'secops_ng.tool.name': 'report_attestation', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.nis2_self_assessment.primitives.attestation import compose_attestation
        __attestation__ = compose_attestation(evidence_set=__evidence_set__, mapping=__clause_mapping__, scoring=__clause_scoring__, workflow_id=__workflow_id__, execution_id=__execution_id__, captured_at=__attestation_captured_at__)

async def llm_step(state: PlaybookNis2SelfAssessmentV1State) -> dict:
    """Agentic-extension hook.

    Insert this function (or a variant) as a LangGraph node when a
    CACAO action step should be driven by an LLM with tool-calling
    rather than by a hand-written activity.

    Contract:
      - Read from ``state`` — every CACAO playbook variable is on
        the typed state under its slugified key (see the state
        TypedDict above).
      - Call your LLM, optionally with the tools emitted in this
        module bound via ``llm.bind_tools([...])`` or routed
        through a ``ToolNode``.
      - Return a dict of state updates; LangGraph merges it into
        the typed state via the reducers the integrator chose.
      - Append assistant / tool messages to ``state['messages']``
        (the channel uses ``add_messages``, so returning a list
        under that key concatenates rather than replaces).

    Provider-neutrality: this stub intentionally does not import a
    specific LLM SDK. Pick one at integration time.
    """
    raise NotImplementedError(
        "LLM step not implemented: integrator must wire an LLM here."
    )

STATE_SCHEMA = PlaybookNis2SelfAssessmentV1State
TOOLS = (collect_clause_evidence, map_evidence_to_clauses, score_per_clause_coverage, report_attestation,)
AGENTIC_HOOK = llm_step

