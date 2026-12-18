"""CI gate for the CORE primitive-binding resolution linter.

``content-model/playbook.schema.json`` defers ``core_body`` resolution to
"the linter, not the schema". This is the test that makes that true.

The HARD assertion is the regression net. It passed vacuously for as long
as nothing checked: ``alert_triage`` shipped 8 bindings and ``vuln_intake``
2 whose dotted module path did not import, and the broken
``from <module> import <callable>`` line was committed into the worked
examples under ``examples/{temporal,langgraph,n8n}/`` where an operator
would copy it.

Every binding code is HARD. The three variable/argument codes
(``unbound_required_argument``, ``unknown_in_variable``,
``unknown_out_variable``) started SOFT with a pinned ceiling of 32 because
each needed a content decision — declare a variable, or accept the value as
runtime context. #866 settled both decisions: Decision 1 established the
runtime-context convention (declared as ordinary ``playbook_variables``,
#871), Decision 2 declared or rebound everything that remained, and the
ceiling test that lived here was replaced by the zero assertion. A new
binding must declare its variables and bind its required parameters in the
same change.

One routing code is SOFT: ``unwritten_condition_variable`` (#1089). A
condition or switch step routes on a variable that no ``core_body`` writes
and that is not external. Each instance needs a content decision, so the
instances are pinned by name below instead of by count: a new one fails,
and a fixed one has to leave the pin in the same change.
"""
from __future__ import annotations

from pathlib import Path

from tools.lint_core_body import HARD, SOFT, check

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_no_hard_findings() -> None:
    """Every binding imports, takes its arguments, and resolves its variables."""
    findings, summary = check(REPO_ROOT)
    hard = [f for f in findings if f.severity == "HARD"]
    assert not hard, "core_body bindings that cannot execute:\n" + "\n".join(
        f"  {f.slug}/{f.step} [{f.code}] {f.message}" for f in hard
    )
    assert summary["hard"] == 0


def test_bindings_are_actually_present() -> None:
    """Fixture sanity: a linter over zero bindings would pass trivially."""
    _, summary = check(REPO_ROOT)
    assert summary["bindings"] > 0, (
        "no core_body bindings discovered — the linter would pass vacuously, "
        "so this assertion guards the discovery path itself."
    )


# Routing steps whose variable nothing writes, as (playbook, variable).
# This is a ratchet, not an allowlist to grow: remove a row when a playbook
# binds a primitive that returns the bare value or declares the variable
# external. ``alert_triage``'s ``__benign_or_seen__`` left this list when the
# enrich step was bound to ``evaluate_suppression``.
KNOWN_UNWRITTEN_CONDITION_VARIABLES = frozenset(
    {
        ("alert_triage", "__priority__"),
        ("cloud_misconfiguration", "__known_false_positive__"),
        ("cloud_misconfiguration", "__remediation_verified__"),
        ("data_exfil", "__exfil_confirmed__"),
        ("data_exfil", "__regulator_required__"),
        ("data_protection_impact_assessment", "__dpia_required__"),
        ("data_subject_rights", "__identity_verified__"),
        ("dora_major_incident_reporting", "__incident_major__"),
        ("eu_ai_act_deployer_obligations", "__deployment_may_proceed__"),
        ("eu_ai_act_deployer_obligations", "__fria_blocks_deployment__"),
        ("executive_metrics", "__breach_band_hit__"),
        ("identity_compromise", "__compromise_confirmed__"),
        ("incident_management", "__final_report_ready__"),
        ("incident_management", "__significant__"),
        ("on_call_rotation", "__handoff_window__"),
        ("phishing_triage", "__benign_or_seen__"),
        ("phishing_triage", "__intent__"),
        ("ransomware_containment", "__edr_available__"),
        ("ransomware_containment", "__ransomware_confirmed__"),
        ("threat_intel_ingest", "__high_confidence__"),
        ("vuln_intake", "__actively_exploited__"),
        ("vuln_intake", "__severity__"),
    }
)


def test_soft_set_is_the_one_routing_code() -> None:
    """#866 promoted the three binding codes to HARD; none may demote silently.

    The only SOFT code is the routing check added for #1089. Adding another,
    or moving a binding code back, is a decision to record here.
    """
    assert SOFT == ("unwritten_condition_variable",)


def test_unwritten_condition_variables_match_the_pin() -> None:
    """A routing step's variable has a writer, is external, or is pinned.

    Equality in both directions: a new unwritten variable is a regression,
    and one that gained a writer must be removed from the pin so the list
    only shrinks.
    """
    findings, _ = check(REPO_ROOT)
    found = {
        (f.slug, f.message.split(":", 1)[0])
        for f in findings
        if f.code == "unwritten_condition_variable"
    }
    new = sorted(found - KNOWN_UNWRITTEN_CONDITION_VARIABLES)
    fixed = sorted(KNOWN_UNWRITTEN_CONDITION_VARIABLES - found)
    assert not new, (
        "routing steps read variables nothing writes: "
        f"{new}. Bind a primitive whose 'out' is the variable, or declare it "
        "external."
    )
    assert not fixed, (
        f"these now have a writer or are external: {fixed}. Remove them from "
        "KNOWN_UNWRITTEN_CONDITION_VARIABLES in this change."
    )


def test_alert_triage_suppression_branch_has_a_writer() -> None:
    """The enrich step writes the variable the suppression branch reads."""
    findings, _ = check(REPO_ROOT)
    assert not [
        f
        for f in findings
        if f.slug == "alert_triage" and f.message.startswith("__benign_or_seen__")
    ]


def test_finding_codes_are_partitioned() -> None:
    """Every emitted code belongs to exactly one severity class."""
    assert not set(HARD) & set(SOFT)
    findings, _ = check(REPO_ROOT)
    for f in findings:
        assert f.code in (HARD if f.severity == "HARD" else SOFT), (
            f"{f.code} emitted at severity {f.severity} but is not in that class"
        )


def test_linter_is_invocation_independent(tmp_path) -> None:
    """The linter must give the same verdict however it is started.

    Regression net for a false-positive mode shipped in #865: primitive paths
    are dotted from the repo root, so resolving them needs that root on
    ``sys.path``. Running as ``python -m tools.lint_core_body`` from the repo
    root supplied it accidentally via the working directory; running as
    ``python tools/lint_core_body.py``, from another directory, or against a
    ``--root`` that was not the cwd reported all 46 bindings as
    ``unresolvable_module`` — 46 spurious HARD findings inviting someone to
    "fix" content that was never broken.
    """
    import subprocess
    import sys

    script = REPO_ROOT / "tools" / "lint_core_body.py"
    invocations = [
        ([sys.executable, "-m", "tools.lint_core_body"], REPO_ROOT),
        ([sys.executable, str(script)], REPO_ROOT),
        ([sys.executable, str(script), "--root", str(REPO_ROOT)], tmp_path),
    ]
    for argv, cwd in invocations:
        proc = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
        assert proc.returncode == 0, (
            f"linter failed when run as {argv[1:]} from {cwd}:\n{proc.stdout}"
        )
        assert "0 hard" in proc.stdout, (
            f"invocation {argv[1:]} from {cwd} disagreed on HARD count:\n"
            f"{proc.stdout}"
        )
