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
async def onboarding_risk_assessment(provider_handle: str, function_supported: str, function_register: str, provider_profile: dict[str, object], existing_arrangements: str, supervisory_conditions_met: bool, due_diligence_ref: str, conflicts_of_interest: dict[str, object], information_security_standards: str, assessed_at: str) -> dict[str, object]:
    """Assess the prospective arrangement before it is entered into (Art. 28(4) and (5)). Criticality is read from the operator's function register: critical_or_important or not_critical_or_important, and an unlisted function is refused. Four preconditions block while they stand: supervisory conditions not met (28(4)(b)), no due diligence (28(4)(d)), conflicts of interest not assessed (28(4)(e)) and no information security standard named (28(5)). For a critical or important function the Art. 29 concentration findings are recorded: a provider not easily substitutable, other critical arrangements with the same or a closely connected provider, permitted subcontracting, third-country establishment and chains longer than one tier. Whether to contract stays the entity's decision. Produces __risk_assessment__, from which __risk_assessment_ref__ and __criticality_determination__ are extracted.

    CACAO step_id: action--d07a7970-0000-4000-8000-000000000002
    """
    with _TRACER.start_as_current_span(
        name='activity.action--d07a7970-0000-4000-8000-000000000002',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000002', 'secops_ng.step.name': 'onboarding risk assessment', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'onboarding_risk_assessment'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--d07a7970-0000-4000-8000-000000000002', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000002', 'secops_ng.step.name': 'onboarding risk assessment', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'onboarding_risk_assessment'})
        )
        from content.playbooks.dora_tpr_management.primitives.assessment import assess_onboarding_risk
        __risk_assessment__ = assess_onboarding_risk(provider_handle=__provider_handle__, function_supported=__function_supported__, function_register_entries=__function_register__, provider_profile=__provider_profile__, arrangements=__existing_arrangements__, supervisory_conditions_met=__supervisory_conditions_met__, due_diligence_ref=__due_diligence_ref__, conflicts_of_interest=__conflicts_of_interest__, information_security_standards=__information_security_standards__, assessed_at=__assessed_at__)

ONBOARDING_RISK_ASSESSMENT_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def contractual_provisions_check(risk_assessment: dict[str, object], contract_ref: str, contract_clauses: dict[str, object], microenterprise: bool, provisions_checked_at: str) -> dict[str, object]:
    """Check the negotiated contract against Art. 30, point by point: Art. 30(1) and the nine elements of 30(2) for every arrangement, and 30(3)(a) to (f) with the four monitoring rights of point (e) for a critical or important function, the criticality taken from the assessment. Each clause is present, present with a recorded deviation, or absent; delegated is accepted only for a microenterprise's 30(3)(e)(i) audit rights. A required clause with no status, or a clause the Article does not have, is refused. Produces __provisions_check__, from which __clause_check_ref__ is extracted.

    CACAO step_id: action--d07a7970-0000-4000-8000-000000000003
    """
    with _TRACER.start_as_current_span(
        name='activity.action--d07a7970-0000-4000-8000-000000000003',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000003', 'secops_ng.step.name': 'contractual provisions check', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'contractual_provisions_check'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--d07a7970-0000-4000-8000-000000000003', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000003', 'secops_ng.step.name': 'contractual provisions check', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'contractual_provisions_check'})
        )
        from content.playbooks.dora_tpr_management.primitives.provisions import check_contractual_provisions
        __provisions_check__ = check_contractual_provisions(assessment=__risk_assessment__, contract_ref=__contract_ref__, clauses=__contract_clauses__, microenterprise=__microenterprise__, checked_at=__provisions_checked_at__)

CONTRACTUAL_PROVISIONS_CHECK_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def register_entry(risk_assessment: dict[str, object], provisions_check: dict[str, object], contract_ref: str, workflow_id: str, execution_id: str, register_captured_at: str) -> dict[str, object]:
    """Compose the arrangement's row in the Art. 28(3) register of information. Every arrangement is registered: one whose preconditions were not met or whose contract lacks a required clause is registered as it is, with the failures on the row. The row states whether the function is critical or important and carries the duty to inform the competent authority of a planned arrangement on such a function. The provisions check must be the one composed from this assessment, for this contract. Mapping the row onto the Implementing Regulation (EU) 2024/2956 templates is the register sink's work. Produces __register_row__, from which __register_row_id__ is extracted.

    CACAO step_id: action--d07a7970-0000-4000-8000-000000000004
    """
    with _TRACER.start_as_current_span(
        name='activity.action--d07a7970-0000-4000-8000-000000000004',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000004', 'secops_ng.step.name': 'register entry', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'register_entry'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--d07a7970-0000-4000-8000-000000000004', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000004', 'secops_ng.step.name': 'register entry', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'register_entry'})
        )
        from content.playbooks.dora_tpr_management.primitives.register import compose_register_entry
        __register_row__ = compose_register_entry(assessment=__risk_assessment__, provisions=__provisions_check__, contract_ref=__contract_ref__, workflow_id=__workflow_id__, execution_id=__execution_id__, captured_at=__register_captured_at__)

REGISTER_ENTRY_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def periodic_review(register_row: dict[str, object], review_window: str, function_register: str, runtime_supply_chain_evidence: str, material_changes: str, provider_breaches: str, supervision_impeded: bool, reviewed_at: str) -> dict[str, object]:
    """Review the registered arrangement in the operator's review window. Criticality is re-read from the function register; a function that has become critical or important requires the competent authority to be informed, and either change requires the register row to be updated. The runtime supply-chain verdicts on this provider are read and the worst recorded. The four Art. 28(7) termination grounds are identified when they occur (a confirmed compromise is read as an evidenced ICT risk weakness under 28(7)(c)) and handed to governance through exit_decision_due; the review never invokes an exit. Produces __periodic_review__, from which __periodic_review_ref__ is extracted.

    CACAO step_id: action--d07a7970-0000-4000-8000-000000000005
    """
    with _TRACER.start_as_current_span(
        name='activity.action--d07a7970-0000-4000-8000-000000000005',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000005', 'secops_ng.step.name': 'periodic review', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'periodic_review'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--d07a7970-0000-4000-8000-000000000005', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000005', 'secops_ng.step.name': 'periodic review', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'periodic_review'})
        )
        from content.playbooks.dora_tpr_management.primitives.review import review_arrangement
        __periodic_review__ = review_arrangement(register_row=__register_row__, review_window=__review_window__, function_register_entries=__function_register__, supply_chain_evidence=__runtime_supply_chain_evidence__, material_changes=__material_changes__, breaches=__provider_breaches__, supervision_impeded=__supervision_impeded__, reviewed_at=__reviewed_at__)

PERIODIC_REVIEW_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@activity.defn
async def exit_assessment(register_row: dict[str, object], periodic_review: dict[str, object], exit_strategy: dict[str, object], exit_trigger: str, workflow_id: str, execution_id: str, exit_captured_at: str) -> dict[str, object]:
    """Attest the arrangement's Art. 28(8) exit readiness every cycle, and record an exit when the entity invokes one. For a critical or important function the exit strategy is required and its gaps are listed: none at all, never or not recently tested or reviewed against the declared period, no alternatives, no transition plan, and a contract without the Art. 30(3)(f) transition period or never checked against Art. 30(3). An invoked exit names its basis, an Art. 28(7) ground, an Art. 28(8) risk or the entity's own election, and for an Art. 28(7) ground the attestation records whether the review identified it. Produces __exit_assessment__, from which __exit_attestation_id__ is extracted.

    CACAO step_id: action--d07a7970-0000-4000-8000-000000000006
    """
    with _TRACER.start_as_current_span(
        name='activity.action--d07a7970-0000-4000-8000-000000000006',
        attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000006', 'secops_ng.step.name': 'exit assessment', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'exit_assessment'},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='activity.action--d07a7970-0000-4000-8000-000000000006', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0', 'secops_ng.step.id': 'action--d07a7970-0000-4000-8000-000000000006', 'secops_ng.step.name': 'exit assessment', 'secops_ng.step.type': 'action', 'secops_ng.tool.name': 'exit_assessment'})
        )
        from content.playbooks.dora_tpr_management.primitives.exit import compose_exit_assessment
        __exit_assessment__ = compose_exit_assessment(register_row=__register_row__, review=__periodic_review__, exit_strategy=__exit_strategy__, exit_trigger=__exit_trigger__, workflow_id=__workflow_id__, execution_id=__execution_id__, captured_at=__exit_captured_at__)

EXIT_ASSESSMENT_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=60),
    backoff_coefficient=2.0,
    maximum_attempts=3,
)

@workflow.defn
class PlaybookDoraTprManagementV1Workflow:
    """DORA Chapter V ICT third-party risk management for one contractual arrangement on the use of ICT services, against Regulation (EU) 2022/2554 Articles 28 to 30. Five steps, each bound to a deterministic primitive: the pre-contractual assessment (Art. 28(4) and (5), and the Art. 29 concentration-risk assessment for a critical or important function), the Art. 30 contractual provisions check, the Art. 28(3) register-of-information row, the periodic review that re-reads criticality, runtime supply-chain verdicts and material changes and identifies any Art. 28(7) termination ground, and the Art. 28(8) exit assessment that attests the exit strategy's readiness every cycle and records an exit only when the entity invokes one. Criticality is read from the operator's function register, never scored. Every arrangement is registered, compliant or not. Mapping the row onto the register of information templates of Commission Implementing Regulation (EU) 2024/2956 is the register sink's work. CACAO v2 + SecOps-NG content-model extensions.

    CACAO playbook id : playbook--d07a7970-0000-4000-8000-000000000001
    stable_id         : playbook.dora_tpr_management@v1
    content_version   : 1.0.0
    maturity          : stable
    workflow_start    : start--d07a7970-0000-4000-8000-000000000001
    activities        : onboarding_risk_assessment, contractual_provisions_check, register_entry, periodic_review, exit_assessment
    """

    @workflow.run
    async def run(self) -> None:
        with _TRACER.start_as_current_span(
            name='workflow.playbook.dora_tpr_management@v1',
            attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0'},
        ):
            AuditTrail.current().append(
                AuditRecord(span_name='workflow.playbook.dora_tpr_management@v1', attributes={'secops_ng.compile.target': 'temporal', 'secops_ng.playbook.id': 'playbook--d07a7970-0000-4000-8000-000000000001', 'secops_ng.playbook.version': '1.0.0'})
            )
            raise NotImplementedError(
                f"CACAO workflow lowering not implemented: stable_id='playbook.dora_tpr_management@v1'"
            )

WORKFLOW = PlaybookDoraTprManagementV1Workflow
ACTIVITIES = (onboarding_risk_assessment, contractual_provisions_check, register_entry, periodic_review, exit_assessment,)
RETRY_POLICIES = (ONBOARDING_RISK_ASSESSMENT_RETRY_POLICY, CONTRACTUAL_PROVISIONS_CHECK_RETRY_POLICY, REGISTER_ENTRY_RETRY_POLICY, PERIODIC_REVIEW_RETRY_POLICY, EXIT_ASSESSMENT_RETRY_POLICY,)
