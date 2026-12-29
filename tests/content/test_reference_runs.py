"""Run the catalogue through the reference interpreter.

Two levels, because they cost different amounts:

* Every playbook is *analysed*: each start-to-end path is walked without
  values, and every read the playbook does not account for is reported.
  That needs no fixtures. The findings on ``main`` are pinned below so a new
  one fails here and a fixed one has to be removed from the pin.
* A playbook with fixtures is *run*: real inputs, real primitives, from the
  start step to each end. ``alert_triage`` is the first. Every other
  playbook with a bound step is listed in ``NOT_YET_RUN``, so adding a bound
  playbook means either writing its fixtures or naming it there.

The rules themselves are tested in
``tests/compilers/_shared/test_reference_run.py``.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from compilers._shared.cacao_parser import Playbook, parse_file  # noqa: E402
from compilers._shared.reference_run import analyse, run, seam_source  # noqa: E402
from tools.lint_core_body import SEAM_SOURCE_RE, _canonical_source  # noqa: E402


def _slugs() -> list[str]:
    return sorted(
        p.name
        for p in (REPO_ROOT / "content" / "playbooks").iterdir()
        if p.is_dir() and not p.name.startswith("_") and _canonical_source(REPO_ROOT, p.name)
    )


def _load(slug: str) -> Playbook:
    return parse_file(_canonical_source(REPO_ROOT, slug))


SLUGS = _slugs()
PLAYBOOKS = {slug: _load(slug) for slug in SLUGS}
BOUND = sorted(
    slug
    for slug, playbook in PLAYBOOKS.items()
    if any(step.x_secops_ng.core_body for step in playbook.workflow.values())
)

# --------------------------------------------------------------------------- #
# Analysis: every playbook, every path                                        #
# --------------------------------------------------------------------------- #

# (playbook, code, variable). Each is a read the playbook does not account
# for; ``analyse`` documents the codes. They are content gaps found by the
# first run of this analysis, which was added as part of #1095. Fix one and
# delete its row.
KNOWN_PATH_FINDINGS = {
    # Read by bindings, but not external, written by no step, declared as
    # an output by no step, and described with no seam source.
    ("codebase_vuln_management", "never_produced", "__captured_at__"),
    ("codebase_vuln_management", "never_produced", "__finding__"),
    ("codebase_vuln_management", "never_produced", "__finding_severity__"),
    ("vuln_intake", "never_produced", "__asset_context__"),
    ("vuln_intake", "never_produced", "__cvss__"),
    ("vuln_intake", "never_produced", "__epss__"),
    # Declared in a bound step's out_args, while that step's binding writes
    # a different variable and nothing says how this one is extracted.
    ("cra_cvd", "declared_output_not_written", "__case_id__"),
    ("cra_cvd", "declared_output_not_written", "__disclosure_target_date__"),
    ("cra_cvd", "declared_output_not_written", "__reporter_credit_display__"),
    ("cra_cvd", "declared_output_not_written", "__triage_verdict__"),
    ("patch_management", "declared_output_not_written", "__canary_healthy__"),
    ("vulnerability_management", "declared_output_not_written", "__finding_id__"),
    # A binding reads the variable it writes.
    ("cra_cvd", "read_before_written", "__advisory_id__"),
    ("nis2_art20_governance", "read_before_written", "__posture_snapshot_id__"),
    # Written on a branch that does not run on this path, and read by a
    # parameter that does not accept an absent value.
    ("backup_recovery", "absent_value_not_accepted", "__drill_result__"),
    ("data_subject_rights", "absent_value_not_accepted", "__fulfilment_pack__"),
    # The description names a source variable and no field; a condition
    # routes on it.
    ("data_protection_impact_assessment", "seam_source_without_field", "__dpia_required__"),
}


def _findings(slug: str) -> set[tuple[str, str, str]]:
    return {
        (slug, finding.code, finding.variable)
        for report in analyse(PLAYBOOKS[slug])
        for finding in report.findings
    }


@pytest.mark.parametrize("slug", SLUGS)
def test_every_path_reaches_an_end_step(slug: str) -> None:
    reports = analyse(PLAYBOOKS[slug])
    assert reports, f"{slug}: no path from the start step"
    stranded = [report.steps[-1] for report in reports if report.end is None]
    assert not stranded, f"{slug}: paths that end at a non-end step: {stranded}"


def test_path_findings_match_the_pin() -> None:
    found = set().union(*(_findings(slug) for slug in SLUGS))
    new = sorted(found - KNOWN_PATH_FINDINGS)
    fixed = sorted(KNOWN_PATH_FINDINGS - found)
    assert not new, (
        "A binding or routing step reads a variable the playbook does not "
        f"account for: {new}. See analyse() in compilers/_shared/reference_run.py "
        "for what each code means."
    )
    assert not fixed, f"Fixed; delete from KNOWN_PATH_FINDINGS: {fixed}"


def test_a_playbook_without_findings_needs_only_external_or_operator_values() -> None:
    """What ``analyse`` says a clean path needs is something a caller can give."""
    for slug in SLUGS:
        playbook = PLAYBOOKS[slug]
        operator_outputs = {
            name
            for step in playbook.workflow.values()
            if step.x_secops_ng.core_body is None
            for name in step.out_args
        }
        for report in analyse(playbook):
            for name in report.needs:
                variable = playbook.playbook_variables[name]
                assert variable.external or name in operator_outputs, (slug, name)


def test_the_seam_wording_is_read_the_same_way_as_the_linter_reads_it() -> None:
    """Two readers of one prose convention must not drift apart."""
    checked = 0
    for slug in SLUGS:
        for name, variable in PLAYBOOKS[slug].playbook_variables.items():
            description = " ".join((variable.description or "").split())
            lint = SEAM_SOURCE_RE.search(description)
            ours = seam_source(variable.description)
            assert (lint.group(1) if lint else None) == (ours[0] if ours else None), (slug, name)
            checked += bool(ours)
    assert checked > 50, "the catalogue's seam descriptions were not found at all"


# --------------------------------------------------------------------------- #
# Runs: real inputs, real primitives                                          #
# --------------------------------------------------------------------------- #

# Bound playbooks with no run fixtures yet. Write fixtures for one and
# delete it here.
NOT_YET_RUN = {
    "agentic_threat_response", "ai_human_oversight", "asset_management", "backup_recovery",
    "business_continuity", "cloud_misconfiguration", "codebase_vuln_management",
    "contractual_obligations_tracker", "cra_cvd", "crypto_posture_management",
    "cryptographic_controls", "data_exfil", "data_protection_impact_assessment",
    "data_subject_rights", "ddos_response", "dora_major_incident_reporting",
    "dora_tlpt_programme", "dora_tpr_management", "eidas2_identity_verification",
    "eu_ai_act_deployer_obligations", "eu_ai_act_risk_management", "iam_auditor",
    "identity_compromise", "incident_management", "infra_posture_management",
    "it_security_support_agent", "mfa_secured_comms", "network_security",
    "nis2_art20_governance", "nis2_self_assessment", "onboarding_offboarding_tracker",
    "patch_management", "phishing_triage", "ransomware_containment",
    "soc2_evidence_collector", "supply_chain_security", "vuln_intake",
    "vulnerability_management",
}
RUN = {"alert_triage"}


def test_every_bound_playbook_is_run_or_listed() -> None:
    assert RUN | NOT_YET_RUN == set(BOUND), (
        f"not classified: {sorted(set(BOUND) - RUN - NOT_YET_RUN)}; "
        f"listed but not bound: {sorted((RUN | NOT_YET_RUN) - set(BOUND))}"
    )
    assert not RUN & NOT_YET_RUN


# -- alert_triage ----------------------------------------------------------- #

_ALERT = {
    "detection_rule_id": "rule-7",
    "subject_ref": "user:ada",
    "asset_ref": "host:web-1",
    "classification": "credential_access",
}
_NOW = "2026-06-01T12:00:00+00:00"
_PRIOR = {"case_ref": "case-41", "first_seen_at": "2026-06-01T11:30:00+00:00"}


def _raw_payload(source_shape: str) -> dict[str, str]:
    """An alert as it arrives. Each shape carries three of the four fields."""
    common = {
        "alert_id": "alert-1",
        "received_at": _NOW,
        "source_shape": source_shape,
        "subject_ref": _ALERT["subject_ref"],
        "asset_ref": _ALERT["asset_ref"],
    }
    if source_shape == "push_detection_pipeline":
        return {**common, "detection_rule_id": _ALERT["detection_rule_id"]}
    return {**common, "store_ref": "store:alerts/1", "classification": _ALERT["classification"]}


def _suppression_inputs(
    *, source_shape: str = "push_detection_pipeline", prior_case: dict[str, str] | None = None
) -> dict[str, Any]:
    """Everything the playbook needs up to the suppression decision."""
    from content.playbooks.alert_triage.primitives.suppression import canonical_seen_key

    return {
        "__raw_payload__": _raw_payload(source_shape),
        "__alert_source_shape__": source_shape,
        # Supplied by the adapter on both shapes; the payload carries one
        # of the two, depending on the shape.
        "__detection_rule_id__": _ALERT["detection_rule_id"],
        "__classification__": _ALERT["classification"],
        "__suppression_observation__": {
            "seen_key": canonical_seen_key(**_ALERT),
            "prior_case": prior_case,
            "known_benign_rule_ref": None,
        },
        "__suppression_window_seconds__": 3600,
        "__triaged_at__": _NOW,
    }


def _alert_triage_inputs(
    *,
    source_shape: str = "push_detection_pipeline",
    detection_class: str = "anomaly",
    detection_severity: str = "medium",
) -> dict[str, Any]:
    """Everything a prioritised alert needs: suppression plus enrichment."""
    from content.playbooks.alert_triage.primitives.prioritisation import AssetContext

    return {
        **_suppression_inputs(source_shape=source_shape),
        "__asset_context__": AssetContext(
            asset_criticality="low", internet_exposed=False, regulated_data=False
        ),
        "__correlates_open_case__": False,
        "__detection_class__": detection_class,
        "__detection_severity__": detection_severity,
    }


_INGEST = ("triage-start", "ingest typed alert payload", "enrich with telemetry context")


def test_alert_triage_needs_only_what_it_declares_external() -> None:
    """The fixtures supply exactly what each path needs, and nothing else."""
    playbook = PLAYBOOKS["alert_triage"]
    reports = analyse(playbook)
    assert not [finding for report in reports for finding in report.findings]
    for report in reports:
        suppressed = report.branches == ("true",)
        inputs = _suppression_inputs() if suppressed else _alert_triage_inputs()
        assert set(inputs) == report.needs, report.branches
        assert all(playbook.playbook_variables[name].external for name in inputs)


def test_alert_triage_suppresses_an_alert_seen_inside_the_window() -> None:
    # A suppressed alert is closed before enrichment, so the run is given
    # no asset context, detection class or severity.
    result = run(PLAYBOOKS["alert_triage"], _suppression_inputs(prior_case=_PRIOR))
    assert result.completed, result.stop
    assert result.step_names() == (
        *_INGEST, "already-seen or known-benign?", "suppress and close", "triage-end",
    )
    assert result.variables["__benign_or_seen__"] is True
    assert "__priority_verdict__" not in result.variables


@pytest.mark.parametrize(
    ("detection_class", "detection_severity", "priority", "response", "wrote", "result_type"),
    [
        ("exploit_attempt", "critical", "p1_severe",
         "response: p1 severe — page and escalate", "__escalation_directive__",
         "EscalationDirective"),
        ("anomaly", "high", "p2_high",
         "response: p2 high — queue for primary analyst", "__notification_directive__",
         "NotificationDirective"),
        ("anomaly", "medium", "p3_routine",
         "response: p3 routine — queue for review", "__review_queue_directive__",
         "ReviewQueueDirective"),
        ("informational", "low", "p4_informational",
         "response: p4 informational — log and close", "__closure_record__",
         "ClosureRecord"),
    ],
)
def test_alert_triage_reaches_each_priority_branch(
    detection_class: str,
    detection_severity: str,
    priority: str,
    response: str,
    wrote: str,
    result_type: str,
) -> None:
    result = run(
        PLAYBOOKS["alert_triage"],
        _alert_triage_inputs(
            detection_class=detection_class, detection_severity=detection_severity
        ),
    )
    assert result.completed, result.stop
    assert result.step_names() == (
        *_INGEST,
        "already-seen or known-benign?",
        "classify and prioritise (deterministic policy)",
        "route on priority",
        response,
        "triage-end",
    )
    assert result.variables["__benign_or_seen__"] is False
    # __priority__ is not written by a binding. It is extracted from the
    # verdict at the seam, which is what the switch routes on.
    assert result.variables["__priority__"] == priority
    # The subject and the asset are extracted from the validated payload.
    assert result.variables["__subject_ref__"] == _ALERT["subject_ref"]
    assert result.variables["__asset_ref__"] == _ALERT["asset_ref"]
    assert type(result.variables[wrote]).__name__ == result_type


def test_alert_triage_runs_on_the_pull_shape_too() -> None:
    """The pull shape carries a classification and no rule id."""
    playbook = PLAYBOOKS["alert_triage"]
    suppressed = run(
        playbook, _suppression_inputs(source_shape="pull_alert_store", prior_case=_PRIOR)
    )
    assert suppressed.completed, suppressed.stop
    assert suppressed.variables["__benign_or_seen__"] is True

    routed = run(playbook, _alert_triage_inputs(source_shape="pull_alert_store"))
    assert routed.completed, routed.stop
    assert routed.variables["__priority__"] == "p3_routine"
    assert type(routed.variables["__alert_payload__"]).__name__ == "PullAlertStorePayload"


def test_alert_triage_stops_when_enrichment_is_missing() -> None:
    """An alert that is not suppressed cannot be prioritised without it."""
    result = run(PLAYBOOKS["alert_triage"], _suppression_inputs())
    assert not result.completed
    assert (result.stop.step_name, result.stop.code) == (
        "classify and prioritise (deterministic policy)", "unset_variable",
    )


def test_alert_triage_run_follows_a_path_the_analysis_enumerates() -> None:
    playbook = PLAYBOOKS["alert_triage"]
    enumerated = {report.steps for report in analyse(playbook)}
    assert len(enumerated) == 5
    result = run(playbook, _alert_triage_inputs())
    assert tuple(step.step_id for step in result.steps) in enumerated


def test_alert_triage_stops_at_ingest_on_a_payload_of_the_wrong_shape() -> None:
    inputs = _alert_triage_inputs()
    inputs["__raw_payload__"] = {"alert_id": "alert-1"}
    result = run(PLAYBOOKS["alert_triage"], inputs)
    assert not result.completed
    assert (result.stop.step_name, result.stop.code) == (
        "ingest typed alert payload", "primitive_raised",
    )
    assert re.search(r"PayloadValidationError", result.stop.message)
