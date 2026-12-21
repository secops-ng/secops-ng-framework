# AUTO-GENERATED — do not edit by hand.
# Source: SecOps-NG CACAO v2 playbook (see x_secops_ng.stable_id below).
# Regenerate via `python -m compilers.langgraph.state <playbook.cacao.json>`.
#
# This file is a stub. State reducers and tool bodies are intentionally
# raise NotImplementedError until a human integrator wires them to the
# operator's runtime.
"""Generated LangGraph state + tool bindings for playbook.vuln_intake@v1."""
from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages

from opentelemetry import trace

_TRACER = trace.get_tracer(__name__)

from ._audit_mirror import AuditRecord, AuditTrail

class PlaybookVulnIntakeV1State(TypedDict, total=False):
    """LangGraph state for CACAO playbook playbook.vuln_intake@v1.

    Playbook id: playbook--01a17a01-0000-4000-8000-000000000001

    Field origins:
      - playbook_variable: declared in playbook_variables
      - step_variable:     declared on a single workflow step
      - bookkeeping:       added by the compiler for graph control
    """
    # playbook_variable: __cve_id__
    # Vulnerability identifier carried by this case. Canonical form is a CVE id (e.g. CVE-2026-12345); operators MAY substitute a vendor advisory id or internal tracker id when no CVE has been assigned yet.
    cve_id: str
    # playbook_variable: __report_source__
    # Where the disclosure originated. One of: researcher_report, vendor_advisory, cve_feed, internal_scanner.
    report_source: str
    # playbook_variable: __severity__
    # Triage severity derived from CVSS base / temporal score and EPSS exploit-probability band. One of: critical, high, medium, low, info. Extracted at the compile target's adapter seam from __severity_verdict__.severity.
    severity: str
    # playbook_variable: __cvss_vector__
    # CVSS v3.1 / v4.0 vector string for the case (e.g. CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H). Populated by the triage step; carried into telemetry as part of the OCSF Vulnerability Finding payload.
    cvss_vector: str
    # playbook_variable: __epss_score__
    # EPSS exploit-probability score (0.0 to 1.0, two decimal places) for the case at intake time. Populated by the triage step alongside the CVSS vector.
    epss_score: str
    # playbook_variable: __asset_ref__
    # Reference into the operator's asset inventory for the affected component (asset id, SBOM component PURL, or repository path). Populated by the triage step against the operator's CMDB / SBOM service.
    asset_ref: str
    # playbook_variable: __actively_exploited__
    # Set by the CRA reporting-trigger step: true when the disclosure meets the CRA Article 14(1) actively-exploited definition (in-the-wild exploitation evidence), in which case the regulator-notification chain fires ahead of the severity-keyed response so the 24h / 72h / 14d submission timing starts at the same instant the operator becomes aware. Extracted at the compile target's adapter seam from __cra_trigger_verdict__.actively_exploited.
    actively_exploited: bool
    # playbook_variable: __cve_id_canonical__
    # Canonical form of __cve_id__ written by canonicalize_case_field at intake (trimmed, upper-cased identifier scheme, stable across reporter formatting). The dedup key and every downstream case reference read this, never the raw __cve_id__.
    cve_id_canonical: str
    # playbook_variable: __cvss__
    # Parsed CVSS handle (the CVSSScore model in primitives/cvss.py: the parsed vector, its computed base score and rating) produced from __cvss_vector__ at triage. The severity policy consumes this handle rather than re-parsing the vector string, so one deterministic parse feeds both severity and the regulator-notification chain.
    cvss: dict[str, object]
    # playbook_variable: __epss__
    # Parsed EPSS handle (the EPSSScore model in primitives/epss.py, Decimal-valued) produced from __epss_score__ at triage. Consumed by the severity policy alongside __cvss__.
    epss: dict[str, object]
    # playbook_variable: __asset_context__
    # Business context for the affected component as read from the operator's inventory at triage (the BusinessContext model in primitives/severity.py). Distinct from __asset_ref__, which is the inventory reference this context was resolved from.
    asset_context: dict[str, object]
    # playbook_variable: __severity_verdict__
    # Full severity verdict (SeverityVerdict) written by the severity policy: the severity plus the CVSS/EPSS factors and context flags that produced it. __severity__ carries the bare value for branch conditions; this carries the evidence.
    severity_verdict: dict[str, object]
    # playbook_variable: __awareness_at__
    # ISO-8601 UTC instant the operator became aware. Anchors the Art. 14 24h and 72h clocks.
    awareness_at: str
    # playbook_variable: __exploitation_evidence__
    # Observed-exploitation evidence kind. Only observed exploitation engages Art. 14(1) — a high EPSS forecast does not.
    exploitation_evidence: str
    # playbook_variable: __remedy_available_at__
    # ISO-8601 UTC instant a corrective or mitigating measure became available; anchors the 14-day final-report clock.
    remedy_available_at: str
    # playbook_variable: __notification_destinations__
    # Stage -> CSIRT/ENISA recipient. Fail-closed: no default endpoint ships.
    notification_destinations: dict[str, object]
    # playbook_variable: __triaged_at__
    # ISO-8601 UTC instant triage completed; anchors every remediation deadline.
    triaged_at: str
    # playbook_variable: __cvd_sla_days__
    # Remediation window in days from the operator's documented CVD policy (CRA Annex I §2(5)).
    cvd_sla_days: int
    # playbook_variable: __risk_accepted_by__
    # Named party accepting the residual risk on the None lane.
    risk_accepted_by: str
    # playbook_variable: __risk_review_after_days__
    # Days until a risk acceptance must be revisited. No default — an acceptance without expiry becomes permanent by accident.
    risk_review_after_days: int
    # playbook_variable: __cra_trigger_verdict__
    # CRA Art. 14 trigger verdict: whether reporting is owed and when each stage falls due.
    cra_trigger_verdict: dict[str, object]
    # playbook_variable: __notification_chain_plan__
    # Ordered Art. 14 submission plan with resolved destinations.
    notification_chain_plan: dict[str, object]
    # playbook_variable: __remediation_directive__
    # Remediation routing verdict from the lane that handled the case.
    remediation_directive: dict[str, object]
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
async def intake_disclosure(cve_id: str, report_source: str) -> None:
    """Receive an inbound vulnerability disclosure through the operator's coordinated disclosure channel (security.txt mailbox, advisory feed, CVE webhook, or internal scanner finding). Acknowledge the reporter where applicable per the operator's CVD policy and the CRA single-point-of-contact obligation, persist the raw submission, stamp __cve_id__ on the case, and emit an OCSF Vulnerability Finding event so downstream consumers (metrics, SIEM, ticketing) can pick the case up off a single telemetry channel.

    CACAO step_id : action--01a17a01-0000-4000-8000-000000000002
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-000000000002',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000002', 'secops_ng.step.name': 'intake disclosure', 'secops_ng.tool.name': 'intake_disclosure', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-000000000002', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000002', 'secops_ng.step.name': 'intake disclosure', 'secops_ng.tool.name': 'intake_disclosure', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.dedup import canonicalize_case_field
        __cve_id_canonical__ = canonicalize_case_field(value=__cve_id__)

@tool
async def triage_and_asset_correlation() -> dict[str, object]:
    """Score the disclosure with CVSS (v3.1 / v4.0) and EPSS, derive the __severity__ band, and correlate the affected component against the operator's asset inventory and SBOM (PURL lookup). Outputs __severity__, __cvss_vector__, __epss_score__, and __asset_ref__. The SBOM lookup is the link between this playbook and the CRA Annex I §2(1) SBOM obligation — cases on releases that lack an SBOM record are counted against the releases-without-SBOM KRI so the gap is visible to the operator.

    CACAO step_id : action--01a17a01-0000-4000-8000-000000000003
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-000000000003',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000003', 'secops_ng.step.name': 'triage and asset correlation', 'secops_ng.tool.name': 'triage_and_asset_correlation', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-000000000003', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000003', 'secops_ng.step.name': 'triage and asset correlation', 'secops_ng.tool.name': 'triage_and_asset_correlation', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.severity import severity_policy
        __severity_verdict__ = severity_policy(cvss=__cvss__, epss=__epss__, context=__asset_context__)

@tool
async def assess_cra_reporting_trigger(cve_id: str, cvss_vector: str, epss_score: str) -> bool:
    """Determine whether the disclosure trips the CRA Article 14(1) actively-exploited clock (in-the-wild exploitation evidence — public PoC, observed activity, vendor confirmation). Sets __actively_exploited__. A severe incident under Article 14(3) is not assessed here; it is reported through the cra_srp_notify playbook. The incident-timeline-signals control is the contract for the timestamp set the regulator submissions consume.

    CACAO step_id : action--01a17a01-0000-4000-8000-000000000004
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-000000000004',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000004', 'secops_ng.step.name': 'assess CRA reporting trigger', 'secops_ng.tool.name': 'assess_cra_reporting_trigger', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-000000000004', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000004', 'secops_ng.step.name': 'assess CRA reporting trigger', 'secops_ng.tool.name': 'assess_cra_reporting_trigger', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.cra_trigger import assess_cra_reporting_trigger
        __cra_trigger_verdict__ = assess_cra_reporting_trigger(cve_id=__cve_id__, awareness_at=__awareness_at__, exploitation_evidence=__exploitation_evidence__, remedy_available_at=__remedy_available_at__)

@tool
async def regulator_notification_chain_cra_art_14(actively_exploited: bool, cve_id: str, severity: str) -> None:
    """Emit the CRA Article 14 regulator-notification chain: the 24-hour early-warning notification to the coordinator CSIRT + ENISA, the 72-hour notification with the corrective / mitigating measures the operator has taken or recommended, and the 14-day final report after a corrective measure becomes available. The submission-template control is the contract for the payload shape; the timeline-signals control is the contract for the timestamp set the submissions consume. Hands control to the severity switch so the technical response runs in series after the regulator notifications are dispatched.

    CACAO step_id : action--01a17a01-0000-4000-8000-000000000006
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-000000000006',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000006', 'secops_ng.step.name': 'regulator-notification chain (CRA Art. 14)', 'secops_ng.tool.name': 'regulator_notification_chain_cra_art_14', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-000000000006', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000006', 'secops_ng.step.name': 'regulator-notification chain (CRA Art. 14)', 'secops_ng.tool.name': 'regulator_notification_chain_cra_art_14', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.cra_trigger import build_notification_chain
        __notification_chain_plan__ = build_notification_chain(cve_id=__cve_id__, trigger=__cra_trigger_verdict__, destinations=__notification_destinations__)

@tool
async def response_critical_patch_and_advisory() -> None:
    """Critical-severity response: page the response team, ship the security update across affected releases for the duration of the support period free of charge per CRA Annex I §2(7), and emit a public advisory to users. Records the dissemination event against the patch-dissemination KPI and the critical-MTTR clock.

    CACAO step_id : action--01a17a01-0000-4000-8000-000000000008
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-000000000008',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000008', 'secops_ng.step.name': 'response: critical — patch and advisory', 'secops_ng.tool.name': 'response_critical_patch_and_advisory', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-000000000008', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000008', 'secops_ng.step.name': 'response: critical — patch and advisory', 'secops_ng.tool.name': 'response_critical_patch_and_advisory', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.remediation import patch_and_advisory_critical
        __remediation_directive__ = patch_and_advisory_critical(severity=__severity__, asset_criticality=__asset_context__.asset_criticality, triaged_at=__triaged_at__, sla_days=__cvd_sla_days__)

@tool
async def response_high_patch_and_advisory() -> None:
    """High-severity response: ship the security update on the operator's high-severity SLA and emit an advisory through the same dissemination channel as the critical branch. Same dissemination KPI; the response latency is measured against the patch-dissemination clock rather than the critical-band MTTR.

    CACAO step_id : action--01a17a01-0000-4000-8000-000000000009
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-000000000009',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000009', 'secops_ng.step.name': 'response: high — patch and advisory', 'secops_ng.tool.name': 'response_high_patch_and_advisory', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-000000000009', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-000000000009', 'secops_ng.step.name': 'response: high — patch and advisory', 'secops_ng.tool.name': 'response_high_patch_and_advisory', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.remediation import patch_and_advisory_high
        __remediation_directive__ = patch_and_advisory_high(severity=__severity__, asset_criticality=__asset_context__.asset_criticality, triaged_at=__triaged_at__, sla_days=__cvd_sla_days__)

@tool
async def response_scheduled_remediation() -> None:
    """Medium / low-severity response: schedule the security update on the operator's standard release cadence and roll the advisory into the next scheduled release note. The CRA Annex I §2(7) obligation to disseminate updates without undue delay is met by the operator's documented release SLA; the patch-dissemination clock measures whether that SLA is held.

    CACAO step_id : action--01a17a01-0000-4000-8000-00000000000a
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-00000000000a',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-00000000000a', 'secops_ng.step.name': 'response: scheduled remediation', 'secops_ng.tool.name': 'response_scheduled_remediation', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-00000000000a', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-00000000000a', 'secops_ng.step.name': 'response: scheduled remediation', 'secops_ng.tool.name': 'response_scheduled_remediation', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.remediation import schedule_remediation
        __remediation_directive__ = schedule_remediation(severity=__severity__, asset_criticality=__asset_context__.asset_criticality, triaged_at=__triaged_at__, sla_days=__cvd_sla_days__)

@tool
async def response_accept_risk() -> None:
    """Informational-severity response: record the disclosure on the case ledger with a documented accept-risk decision and close without paging or scheduling a release. The case still emits an OCSF Vulnerability Finding so the intake-aging KRI sees a closed disposition rather than an open backlog item.

    CACAO step_id : action--01a17a01-0000-4000-8000-00000000000b
    CACAO type    : action
    """
    with _TRACER.start_as_current_span(
        name='tool.action--01a17a01-0000-4000-8000-00000000000b',
        attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-00000000000b', 'secops_ng.step.name': 'response: accept risk', 'secops_ng.tool.name': 'response_accept_risk', 'secops_ng.workflow.run_id': ''},
    ):
        AuditTrail.current().append(
            AuditRecord(span_name='tool.action--01a17a01-0000-4000-8000-00000000000b', attributes={'secops_ng.playbook.id': 'playbook--01a17a01-0000-4000-8000-000000000001', 'secops_ng.step.id': 'action--01a17a01-0000-4000-8000-00000000000b', 'secops_ng.step.name': 'response: accept risk', 'secops_ng.tool.name': 'response_accept_risk', 'secops_ng.workflow.run_id': ''})
        )
        from content.playbooks.vuln_intake.primitives.remediation import accept_risk
        __remediation_directive__ = accept_risk(severity=__severity__, asset_criticality=__asset_context__.asset_criticality, triaged_at=__triaged_at__, accepted_by=__risk_accepted_by__, review_after_days=__risk_review_after_days__)

async def llm_step(state: PlaybookVulnIntakeV1State) -> dict:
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

STATE_SCHEMA = PlaybookVulnIntakeV1State
TOOLS = (intake_disclosure, triage_and_asset_correlation, assess_cra_reporting_trigger, regulator_notification_chain_cra_art_14, response_critical_patch_and_advisory, response_high_patch_and_advisory, response_scheduled_remediation, response_accept_risk,)
AGENTIC_HOOK = llm_step

