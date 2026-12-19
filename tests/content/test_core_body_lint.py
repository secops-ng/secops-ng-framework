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
condition or switch step routes on a variable that nothing in the playbook
produces: no ``core_body`` writes it, it is not external, and its
description names no produced adapter-seam source. Each instance needs a
content decision, so the instances are pinned by name below instead of by
count: a new one fails, and a fixed one has to leave the pin in the same
change.
"""
from __future__ import annotations

from pathlib import Path

from tools.lint_core_body import HARD, SOFT, _check_routing, check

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


# Routing steps whose variable nothing in the playbook produces, as
# (playbook, variable): no ``core_body`` writes it, it is not external, and
# its description names no produced adapter-seam source. This is a ratchet,
# not an allowlist to grow: remove a row when the playbook binds a primitive,
# declares the variable external, or names the seam source.
#
# The three rows left are all in playbooks whose producing step has no
# ``core_body`` yet, so there is nothing to name as a source. Each leaves
# with its playbook's CORE-WIRE:
#
# * ``threat_intel_ingest`` — primitives exist; the wire is #1065, which
#   waits on the topology decision in #1062.
# * ``executive_metrics`` and ``on_call_rotation`` — no primitives yet; both
#   are in the bind-wire-or-park triage of #921.
#
# What left, and how: ``alert_triage.__benign_or_seen__`` gained a binding;
# ``alert_triage.__priority__``, ``incident_management.__significant__`` and
# both ``vuln_intake`` variables named the verdict they are extracted from;
# ``incident_management.__final_report_ready__`` was declared external,
# because it is the operator's own determination and no step computes it.
KNOWN_UNWRITTEN_CONDITION_VARIABLES = frozenset(
    {
        ("executive_metrics", "__breach_band_hit__"),
        ("on_call_rotation", "__handoff_window__"),
        ("threat_intel_ingest", "__high_confidence__"),
    }
)


def test_soft_set_is_the_one_routing_code() -> None:
    """#866 promoted the three binding codes to HARD; none may demote silently.

    The only SOFT code is the routing check added for #1089. Adding another,
    or moving a binding code back, is a decision to record here.
    """
    assert SOFT == ("unwritten_condition_variable",)


def test_unwritten_condition_variables_match_the_pin() -> None:
    """A routing step's variable is produced, or it is pinned.

    Equality in both directions: a new unproduced variable is a regression,
    and one that gained a source must be removed from the pin so the list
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
        "routing steps read variables nothing produces: "
        f"{new}. Bind a primitive whose 'out' is the variable, declare it "
        "external, or name its adapter-seam source in the description."
    )
    assert not fixed, (
        f"these are now produced: {fixed}. Remove them from "
        "KNOWN_UNWRITTEN_CONDITION_VARIABLES in this change."
    )


def test_alert_triage_routing_variables_are_produced() -> None:
    """Both alert_triage branches route on a variable the playbook produces.

    ``__benign_or_seen__`` is written by the enrich step; ``__priority__``
    is extracted at the adapter seam from ``__priority_verdict__``.
    """
    findings, _ = check(REPO_ROOT)
    assert not [
        f
        for f in findings
        if f.slug == "alert_triage" and f.code == "unwritten_condition_variable"
    ]


def test_every_bound_playbook_produces_its_routing_variables() -> None:
    """A playbook with at least one binding has no unproduced routing variable.

    The pinned rows are all in playbooks with no ``core_body`` at all. Once a
    playbook binds any step, its routing variables must be produced in the
    same change, so the pin cannot become a parking place for bound content.
    """
    from compilers._shared.cacao_parser.extensions import secops_extension
    from tools.lint_core_body import _canonical_source, _load

    findings, _ = check(REPO_ROOT)
    flagged = {f.slug for f in findings if f.code == "unwritten_condition_variable"}
    bound = set()
    for slug in flagged:
        playbook = _load(_canonical_source(REPO_ROOT, slug))
        if any(
            isinstance(step, dict)
            and (secops_extension(step) or {}).get("core_body")
            for step in (playbook.get("workflow") or {}).values()
        ):
            bound.add(slug)
    assert not bound, (
        f"{sorted(bound)} bind primitives but still route on a variable "
        "nothing produces"
    )


def _routing_playbook(variable: dict, *, extra: dict | None = None) -> dict:
    """A one-branch playbook routing on ``__flag__``."""
    return {
        "playbook_variables": {"__flag__": variable, **(extra or {})},
        "workflow": {
            "if-condition--1": {
                "type": "if-condition",
                "name": "flag?",
                "condition": "__flag__",
            }
        },
    }


_SEAM = "Extracted at the compile target's adapter seam from __record__.flag."


def test_routing_variable_written_by_a_binding_is_produced() -> None:
    playbook = _routing_playbook({"type": "boolean", "external": False})
    assert _check_routing("p", playbook, {"__flag__"}) == []


def test_external_routing_variable_is_produced() -> None:
    playbook = _routing_playbook({"type": "boolean", "external": True})
    assert _check_routing("p", playbook, set()) == []


def test_seam_source_written_by_a_binding_produces_the_variable() -> None:
    playbook = _routing_playbook(
        {"type": "boolean", "external": False, "description": _SEAM}
    )
    assert _check_routing("p", playbook, {"__record__"}) == []


def test_external_seam_source_produces_the_variable() -> None:
    playbook = _routing_playbook(
        {"type": "boolean", "external": False, "description": _SEAM},
        extra={"__record__": {"type": "dictionary", "external": True}},
    )
    assert _check_routing("p", playbook, set()) == []


def test_seam_wording_survives_a_folded_line_break() -> None:
    folded = "Extracted at the compile target's adapter\nseam from\n  __record__.flag."
    playbook = _routing_playbook(
        {"type": "boolean", "external": False, "description": folded}
    )
    assert _check_routing("p", playbook, {"__record__"}) == []


def test_seam_source_nothing_produces_is_a_finding() -> None:
    playbook = _routing_playbook(
        {"type": "boolean", "external": False, "description": _SEAM}
    )
    (finding,) = _check_routing("p", playbook, set())
    assert finding.code == "unwritten_condition_variable"
    assert finding.severity == "SOFT"
    assert "__record__" in finding.message


def test_routing_variable_with_no_source_is_a_finding() -> None:
    playbook = _routing_playbook(
        {"type": "boolean", "external": False, "description": "Set upstream."}
    )
    (finding,) = _check_routing("p", playbook, set())
    assert finding.message.startswith("__flag__:")
    assert "names no adapter-seam source" in finding.message


def test_switch_condition_is_checked_on_its_switch_field() -> None:
    playbook = {
        "playbook_variables": {"__band__": {"type": "string", "external": False}},
        "workflow": {
            "switch-condition--1": {
                "type": "switch-condition",
                "name": "route",
                "switch": "__band__",
            }
        },
    }
    assert len(_check_routing("p", playbook, set())) == 1
    assert _check_routing("p", playbook, {"__band__"}) == []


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
