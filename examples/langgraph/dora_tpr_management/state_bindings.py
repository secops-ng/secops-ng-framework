# AUTO-GENERATED — do not edit by hand.
# Source: SecOps-NG CACAO v2 playbook (see x_secops_ng.stable_id below).
# Regenerate via `python -m compilers.langgraph.state <playbook.cacao.json>`.
#
# This file is a stub. State reducers and tool bodies are intentionally
# raise NotImplementedError until a human integrator wires them to the
# operator's runtime.
"""Generated LangGraph state + tool bindings for playbook.dora_tpr_management@v1."""
from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages

from opentelemetry import trace

_TRACER = trace.get_tracer(__name__)

from ._audit_mirror import AuditRecord, AuditTrail

class PlaybookDoraTprManagementV1State(TypedDict, total=False):
    """LangGraph state for CACAO playbook playbook.dora_tpr_management@v1.

    Playbook id: playbook--d07a7970-0000-4000-8000-000000000001

    Field origins:
      - playbook_variable: declared in playbook_variables
      - step_variable:     declared on a single workflow step
      - bookkeeping:       added by the compiler for graph control
    """
    # playbook_variable: __provider_handle__
    # Stable operator-side identifier of the ICT third-party service provider, in provider.<id>@v<n> shape, the key the register row and the runtime supply-chain stream join on. Personal names and contact-shaped strings are refused at the assessment.
    provider_handle: str
    # playbook_variable: __function_supported__
    # Operator token naming the function the ICT services support (for example payments_settlement). It must be listed in __function_register__; an unlisted function is refused, not defaulted.
    function_supported: str
    # playbook_variable: __function_register__
    # The operator's register of functions as a JSON list (CACAO has no list type): each entry with its function token and whether it is a critical or important function (Art. 3(22)). Read by the assessment and again by the periodic review.
    function_register: str
    # playbook_variable: __provider_profile__
    # The provider as the entity knows it: where it is established, the service and data locations (country codes, as Art. 30(2)(b) asks the contract to state them), whether it is easily substitutable, the providers closely connected to it, whether subcontracting is permitted, and the subcontracting chain with each subcontractor's establishment and tier.
    provider_profile: dict[str, object]
    # playbook_variable: __existing_arrangements__
    # The entity's other ICT arrangements as a JSON list, each with its provider handle, function and whether that function is critical or important. Read for Art. 29(1)(b) concentration.
    existing_arrangements: str
    # playbook_variable: __supervisory_conditions_met__
    # The entity's determination that the supervisory conditions for contracting are met (Art. 28(4)(b)). A real boolean.
    supervisory_conditions_met: bool
    # playbook_variable: __due_diligence_ref__
    # Reference to the due-diligence record on the provider (Art. 28(4)(d)); unset when none was undertaken, which blocks the preconditions.
    due_diligence_ref: str
    # playbook_variable: __conflicts_of_interest__
    # Whether conflicts of interest were assessed (Art. 28(4)(e)) and references to any identified.
    conflicts_of_interest: dict[str, object]
    # playbook_variable: __information_security_standards__
    # References to the information security standards the provider complies with, as a JSON list (Art. 28(5)). An empty list blocks the preconditions.
    information_security_standards: str
    # playbook_variable: __assessed_at__
    # Zulu instant (YYYY-MM-DDTHH:MM:SSZ) of the pre-contractual assessment.
    assessed_at: str
    # playbook_variable: __risk_assessment__
    # Envelope the onboarding risk assessment emits: the criticality, locations, subcontracting chain, the blocking preconditions, the Art. 29 concentration findings and the considerations owed. __risk_assessment_ref__ and __criticality_determination__ are extracted from it.
    risk_assessment: dict[str, object]
    # playbook_variable: __risk_assessment_ref__
    # Identifier of the pre-contractual assessment, extracted from __risk_assessment__. It replays for the same inputs.
    risk_assessment_ref: str
    # playbook_variable: __criticality_determination__
    # critical_or_important or not_critical_or_important, extracted from __risk_assessment__. DORA's distinction is binary; it is read from __function_register__, never scored.
    criticality_determination: str
    # playbook_variable: __contract_ref__
    # Reference to the negotiated contract instance the provisions check reads and the register row carries.
    contract_ref: str
    # playbook_variable: __contract_clauses__
    # The contract read against Art. 30, keyed by clause id (30(1), 30(2)(a) to (i), and for a critical or important function 30(3)(a) to (f) with the four rights of point (e)): each with its status, present, present_with_deviation, absent or delegated, and the deviation reference exactly when it deviates.
    contract_clauses: dict[str, object]
    # playbook_variable: __microenterprise__
    # Whether the financial entity is a microenterprise (Art. 3(60)). Only a microenterprise may delegate the Art. 30(3)(e)(i) access, inspection and audit rights. A real boolean.
    microenterprise: bool
    # playbook_variable: __provisions_checked_at__
    # Zulu instant (YYYY-MM-DDTHH:MM:SSZ) of the provisions check.
    provisions_checked_at: str
    # playbook_variable: __provisions_check__
    # Envelope the contractual provisions check emits: each clause with whether it is required and its status, the absent and deviating clauses, and whether the contract is compliant. __clause_check_ref__ is extracted from it.
    provisions_check: dict[str, object]
    # playbook_variable: __clause_check_ref__
    # Identifier of the provisions check, extracted from __provisions_check__.
    clause_check_ref: str
    # playbook_variable: __workflow_id__
    # Identifier of the workflow, folded into the register row and exit attestation identifiers.
    workflow_id: str
    # playbook_variable: __execution_id__
    # Identifier of this execution, folded into the register row and exit attestation identifiers.
    execution_id: str
    # playbook_variable: __register_captured_at__
    # Zulu instant (YYYY-MM-DDTHH:MM:SSZ) the register row is captured; folded into its identifier.
    register_captured_at: str
    # playbook_variable: __register_row__
    # Envelope the register entry emits: the row for this arrangement, compliant or not, with its criticality, contract, locations, subcontracting chain, the assessment and check it was composed from, and the duty to inform the competent authority. __register_row_id__ is extracted from it.
    register_row: dict[str, object]
    # playbook_variable: __register_row_id__
    # Identifier of the register row, extracted from __register_row__: SHA-256(workflow_id | execution_id | captured_at).
    register_row_id: str
    # playbook_variable: __review_window__
    # Reference to the periodic-review window this run discharges, on the operator's documented review cadence.
    review_window: str
    # playbook_variable: __runtime_supply_chain_evidence__
    # The verdicts playbook.supply_chain_security@v1 emitted on this provider since the last review, as a JSON list: each with its evidence reference, provider handle, verdict (no_impact, watch or confirmed_compromise) and observation instant. May be empty; an empty stream is recorded.
    runtime_supply_chain_evidence: str
    # playbook_variable: __material_changes__
    # Material changes since the last review as a JSON list: each with its reference, its kind (contract, locations, subcontracting, function or provider_situation), whether the entity deems it capable of altering the performance of the function, and when it happened.
    material_changes: str
    # playbook_variable: __provider_breaches__
    # Breaches of law, regulation or contract by the provider as a JSON list, each with its reference and whether it is significant.
    provider_breaches: str
    # playbook_variable: __supervision_impeded__
    # Whether the competent authority can no longer effectively supervise the entity because of this arrangement (Art. 28(7)(d)). A real boolean.
    supervision_impeded: bool
    # playbook_variable: __reviewed_at__
    # Zulu instant (YYYY-MM-DDTHH:MM:SSZ) of the review, not before the register row was captured.
    reviewed_at: str
    # playbook_variable: __periodic_review__
    # Envelope the periodic review emits: re-read criticality and whether it changed, the worst runtime verdict, the material changes, whether the register row needs an update, and any Art. 28(7) termination grounds with exit_decision_due. __periodic_review_ref__ is extracted from it.
    periodic_review: dict[str, object]
    # playbook_variable: __periodic_review_ref__
    # Identifier of the periodic review, extracted from __periodic_review__.
    periodic_review_ref: str
    # playbook_variable: __exit_strategy__
    # The entity's exit strategy for this arrangement: its plan reference, when it was last tested and last reviewed, the declared testing and review period in days, the alternative providers or in-house solutions, and the transition plan and contingency references. Unset when the entity has none, which is a gap for a critical or important function.
    exit_strategy: dict[str, object]
    # playbook_variable: __exit_trigger__
    # Set only when the entity invokes an exit: one of significant_breach, material_change, ict_risk_weakness, supervision_impeded (the Art. 28(7) grounds), provider_failure, service_deterioration (Art. 28(8)) or operator_election. Unset on a readiness-only cycle. The framework ships no exit policy; exit is the entity's decision.
    exit_trigger: str
    # playbook_variable: __exit_captured_at__
    # Zulu instant (YYYY-MM-DDTHH:MM:SSZ) the exit attestation is captured; folded into its identifier, so it must differ from __register_captured_at__.
    exit_captured_at: str
    # playbook_variable: __exit_assessment__
    # Envelope the exit assessment emits: whether an exit strategy is required, its gaps and readiness, and the exit trigger with its basis when one is invoked. __exit_attestation_id__ is extracted from it.
    exit_assessment: dict[str, object]
    # playbook_variable: __exit_attestation_id__
    # Identifier of the dated exit attestation, extracted from __exit_assessment__: SHA-256(workflow_id | execution_id | captured_at). Always set, on a readiness-only cycle too.
    exit_attestation_id: str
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
async def onboarding_risk_assessment(provider_handle: str, function_supported: str, function_register: str, provider_profile: dict[str, object], existing_arrangements: str, supervisory_conditions_met: bool, due_diligence_ref: str, conflicts_of_interest: dict[str, object], information_security_standards: str, assessed_at: str) -> dict[str, object]:
    """Assess the prospective arrangement before it is entered into (Art. 28(4) and (5)). Criticality is read from the operator's function register: critical_or_important or not_critical_or_important, and an unlisted function is refused. Four preconditions block while they stand: supervisory conditions not met (28(4)(b)), no due diligence (28(4)(d)), conflicts of interest not assessed (28(4)(e)) and no information security standard named (28(5)). For a critical or important function the Art. 29 concentration findings are recorded: a provider not easily substitutable, other critical arrangements with the same or a closely connected provider, permitted subcontracting, third-country establishment and chains longer than one tier. Whether to contract stays the entity's decision. Produces __risk_assessment__, from which __risk_assessment_ref__ and __criticality_determination__ are extracted.

    CACAO step_id : action--d07a7970-0000-4000-8000-000000000002
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--d07a7970-0000-4000-8000-000000000002',
        attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000002', 'secops_ng.step.name': 'onboarding risk assessment', 'secops_ng.tool.name': 'onboarding_risk_assessment', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--d07a7970-0000-4000-8000-000000000002', attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000002', 'secops_ng.step.name': 'onboarding risk assessment', 'secops_ng.tool.name': 'onboarding_risk_assessment', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.dora_tpr_management.primitives.assessment import assess_onboarding_risk
        __risk_assessment__ = assess_onboarding_risk(provider_handle=__provider_handle__, function_supported=__function_supported__, function_register_entries=__function_register__, provider_profile=__provider_profile__, arrangements=__existing_arrangements__, supervisory_conditions_met=__supervisory_conditions_met__, due_diligence_ref=__due_diligence_ref__, conflicts_of_interest=__conflicts_of_interest__, information_security_standards=__information_security_standards__, assessed_at=__assessed_at__)

@tool
async def contractual_provisions_check(risk_assessment: dict[str, object], contract_ref: str, contract_clauses: dict[str, object], microenterprise: bool, provisions_checked_at: str) -> dict[str, object]:
    """Check the negotiated contract against Art. 30, point by point: Art. 30(1) and the nine elements of 30(2) for every arrangement, and 30(3)(a) to (f) with the four monitoring rights of point (e) for a critical or important function, the criticality taken from the assessment. Each clause is present, present with a recorded deviation, or absent; delegated is accepted only for a microenterprise's 30(3)(e)(i) audit rights. A required clause with no status, or a clause the Article does not have, is refused. Produces __provisions_check__, from which __clause_check_ref__ is extracted.

    CACAO step_id : action--d07a7970-0000-4000-8000-000000000003
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--d07a7970-0000-4000-8000-000000000003',
        attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000003', 'secops_ng.step.name': 'contractual provisions check', 'secops_ng.tool.name': 'contractual_provisions_check', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--d07a7970-0000-4000-8000-000000000003', attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000003', 'secops_ng.step.name': 'contractual provisions check', 'secops_ng.tool.name': 'contractual_provisions_check', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.dora_tpr_management.primitives.provisions import check_contractual_provisions
        __provisions_check__ = check_contractual_provisions(assessment=__risk_assessment__, contract_ref=__contract_ref__, clauses=__contract_clauses__, microenterprise=__microenterprise__, checked_at=__provisions_checked_at__)

@tool
async def register_entry(risk_assessment: dict[str, object], provisions_check: dict[str, object], contract_ref: str, workflow_id: str, execution_id: str, register_captured_at: str) -> dict[str, object]:
    """Compose the arrangement's row in the Art. 28(3) register of information. Every arrangement is registered: one whose preconditions were not met or whose contract lacks a required clause is registered as it is, with the failures on the row. The row states whether the function is critical or important and carries the duty to inform the competent authority of a planned arrangement on such a function. The provisions check must be the one composed from this assessment, for this contract. Mapping the row onto the Implementing Regulation (EU) 2024/2956 templates is the register sink's work. Produces __register_row__, from which __register_row_id__ is extracted.

    CACAO step_id : action--d07a7970-0000-4000-8000-000000000004
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--d07a7970-0000-4000-8000-000000000004',
        attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000004', 'secops_ng.step.name': 'register entry', 'secops_ng.tool.name': 'register_entry', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--d07a7970-0000-4000-8000-000000000004', attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000004', 'secops_ng.step.name': 'register entry', 'secops_ng.tool.name': 'register_entry', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.dora_tpr_management.primitives.register import compose_register_entry
        __register_row__ = compose_register_entry(assessment=__risk_assessment__, provisions=__provisions_check__, contract_ref=__contract_ref__, workflow_id=__workflow_id__, execution_id=__execution_id__, captured_at=__register_captured_at__)

@tool
async def periodic_review(register_row: dict[str, object], review_window: str, function_register: str, runtime_supply_chain_evidence: str, material_changes: str, provider_breaches: str, supervision_impeded: bool, reviewed_at: str) -> dict[str, object]:
    """Review the registered arrangement in the operator's review window. Criticality is re-read from the function register; a function that has become critical or important requires the competent authority to be informed, and either change requires the register row to be updated. The runtime supply-chain verdicts on this provider are read and the worst recorded. The four Art. 28(7) termination grounds are identified when they occur (a confirmed compromise is read as an evidenced ICT risk weakness under 28(7)(c)) and handed to governance through exit_decision_due; the review never invokes an exit. Produces __periodic_review__, from which __periodic_review_ref__ is extracted.

    CACAO step_id : action--d07a7970-0000-4000-8000-000000000005
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--d07a7970-0000-4000-8000-000000000005',
        attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000005', 'secops_ng.step.name': 'periodic review', 'secops_ng.tool.name': 'periodic_review', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--d07a7970-0000-4000-8000-000000000005', attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000005', 'secops_ng.step.name': 'periodic review', 'secops_ng.tool.name': 'periodic_review', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.dora_tpr_management.primitives.review import review_arrangement
        __periodic_review__ = review_arrangement(register_row=__register_row__, review_window=__review_window__, function_register_entries=__function_register__, supply_chain_evidence=__runtime_supply_chain_evidence__, material_changes=__material_changes__, breaches=__provider_breaches__, supervision_impeded=__supervision_impeded__, reviewed_at=__reviewed_at__)

@tool
async def exit_assessment(register_row: dict[str, object], periodic_review: dict[str, object], exit_strategy: dict[str, object], exit_trigger: str, workflow_id: str, execution_id: str, exit_captured_at: str) -> dict[str, object]:
    """Attest the arrangement's Art. 28(8) exit readiness every cycle, and record an exit when the entity invokes one. For a critical or important function the exit strategy is required and its gaps are listed: none at all, never or not recently tested or reviewed against the declared period, no alternatives, no transition plan, and a contract without the Art. 30(3)(f) transition period or never checked against Art. 30(3). An invoked exit names its basis, an Art. 28(7) ground, an Art. 28(8) risk or the entity's own election, and for an Art. 28(7) ground the attestation records whether the review identified it. Produces __exit_assessment__, from which __exit_attestation_id__ is extracted.

    CACAO step_id : action--d07a7970-0000-4000-8000-000000000006
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--d07a7970-0000-4000-8000-000000000006',
        attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000006', 'secops_ng.step.name': 'exit assessment', 'secops_ng.tool.name': 'exit_assessment', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--d07a7970-0000-4000-8000-000000000006', attributes={'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000006', 'secops_ng.step.name': 'exit assessment', 'secops_ng.tool.name': 'exit_assessment', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.dora_tpr_management.primitives.exit import compose_exit_assessment
        __exit_assessment__ = compose_exit_assessment(register_row=__register_row__, review=__periodic_review__, exit_strategy=__exit_strategy__, exit_trigger=__exit_trigger__, workflow_id=__workflow_id__, execution_id=__execution_id__, captured_at=__exit_captured_at__)

async def llm_step(state: PlaybookDoraTprManagementV1State) -> dict:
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

STATE_SCHEMA = PlaybookDoraTprManagementV1State
TOOLS = (onboarding_risk_assessment, contractual_provisions_check, register_entry, periodic_review, exit_assessment,)
AGENTIC_HOOK = llm_step

