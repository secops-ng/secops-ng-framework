"""The CRA Art. 14(3) severe-incident obligation has one consistent home.

Three artefacts say which playbooks carry the obligation: the mapping atom
``cra:art-14-severe-incident``, the playbooks that declare
``kpi.cra_severe_incident_on_time@v1``, and the KPI's own ``playbook_refs``.
They drifted once: ``vuln_intake`` declared the KPI and described a
severe-incident assessment, while its trigger primitive decides on
exploitation evidence only and the atom never listed it.

These tests keep the three in agreement, and keep ``vuln_intake`` from
describing an assessment it does not perform.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from compilers._shared.cacao_parser.extensions import secops_extension
from tools.lint_core_body import _canonical_source, _load

REPO_ROOT = Path(__file__).resolve().parents[2]
PLAYBOOKS = REPO_ROOT / "content" / "playbooks"
ATOM_ID = "cra:art-14-severe-incident"
KPI_ID = "kpi.cra_severe_incident_on_time@v1"
SEVERE_RE = re.compile(r"severe[- ]incident|14\(3\)", re.IGNORECASE)
SENTENCE_RE = re.compile(r"(?<=\.)\s+")


def _atom_playbooks() -> set[str]:
    doc = yaml.safe_load(
        (REPO_ROOT / "content/mappings/cra/article-14-and-annex-i.yaml").read_text(
            encoding="utf-8"
        )
    )
    atoms = [a for a in _walk_dicts(doc) if a.get("id") == ATOM_ID]
    assert len(atoms) == 1, f"expected exactly one {ATOM_ID} atom"
    return set(atoms[0]["playbook_refs"])


def _walk_dicts(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk_dicts(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk_dicts(value)


def _slugs() -> list[str]:
    return sorted(
        p.name
        for p in PLAYBOOKS.iterdir()
        if p.is_dir() and not p.name.startswith("_")
    )


def _declared_metrics(playbook: dict) -> set[str]:
    found = set((secops_extension(playbook) or {}).get("metric_refs") or [])
    for step_id, step in (playbook.get("workflow") or {}).items():
        if isinstance(step, dict):
            found.update((secops_extension(step, step_id) or {}).get("metric_refs") or [])
    return found


def _playbooks_declaring_the_kpi() -> set[str]:
    declaring = set()
    for slug in _slugs():
        try:
            playbook = _load(_canonical_source(REPO_ROOT, slug))
        except FileNotFoundError:
            continue
        if KPI_ID in _declared_metrics(playbook):
            declaring.add(f"playbook.{slug}@v1")
    return declaring


def test_a_playbook_declares_the_kpi() -> None:
    """Guards the other tests against passing on an empty set."""
    assert _playbooks_declaring_the_kpi()


def test_playbooks_declaring_the_kpi_are_on_the_atom() -> None:
    """A playbook that claims the KPI is one the mapping assigns the obligation to."""
    stray = _playbooks_declaring_the_kpi() - _atom_playbooks()
    assert not stray, (
        f"{sorted(stray)} declare {KPI_ID} but are not listed on {ATOM_ID}"
    )


def test_kpi_anchor_is_a_step_that_declares_it() -> None:
    """The KPI's ``playbook_refs`` name a listed playbook and a declaring step."""
    kpi = yaml.safe_load(
        (REPO_ROOT / "content/metrics/cra_severe_incident_on_time.yaml").read_text(
            encoding="utf-8"
        )
    )
    refs = kpi["playbook_refs"]
    assert refs
    for ref in refs:
        assert ref["playbook_id"] in _atom_playbooks()
        slug = ref["playbook_id"].removeprefix("playbook.").removesuffix("@v1")
        playbook = _load(_canonical_source(REPO_ROOT, slug))
        step = playbook["workflow"][ref["step_id"]]
        declared = (secops_extension(step, ref["step_id"]) or {}).get("metric_refs") or []
        assert KPI_ID in declared, (
            f"{ref['playbook_id']} step {ref['step_id']} does not declare {KPI_ID}"
        )


def _strings(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from _strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value)
    elif isinstance(node, str):
        yield node


def test_vuln_intake_mentions_severe_incidents_only_to_hand_them_off() -> None:
    """``vuln_intake`` decides on exploitation evidence only.

    Any sentence in the playbook that mentions a severe incident or
    Art. 14(3) must say where that case goes instead.
    """
    playbook = _load(_canonical_source(REPO_ROOT, "vuln_intake"))
    assert "playbook.vuln_intake@v1" not in _atom_playbooks()
    offending = [
        sentence
        for text in _strings(playbook)
        for sentence in SENTENCE_RE.split(text)
        if SEVERE_RE.search(sentence) and "cra_srp_notify" not in sentence
    ]
    assert not offending, offending


def test_vuln_intake_trigger_has_no_severe_incident_input() -> None:
    """The reason the claim was false: the primitive cannot see an incident.

    If this fails because the primitive gained such an input, the playbook
    text and the mapping atom need revisiting together, not this assertion
    alone.
    """
    import inspect

    from content.playbooks.vuln_intake.primitives.cra_trigger import (
        assess_cra_reporting_trigger,
    )

    params = set(inspect.signature(assess_cra_reporting_trigger).parameters)
    assert not {p for p in params if "incident" in p or "severe" in p}
