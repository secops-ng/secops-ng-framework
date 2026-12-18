"""Unit coverage for the nis2_self_assessment primitives (CORE-PRIM).

Each test pins one rule of the operator's self-assessment against the ten
measures of Directive (EU) 2022/2555, Art. 21(2), as the primitives encode
it, and the refusals at the JSON-native boundary.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from content.playbooks.nis2_self_assessment.primitives import (
    BUCKETS,
    CLAUSE_ATOMS,
    CLAUSES,
    OVERLAY_KEYS,
    VERDICTS,
    InvalidAttestationError,
    InvalidClauseMappingError,
    InvalidCoverageScoringError,
    InvalidEvidenceCollectionError,
    atom_index_from_mappings,
    collect_clause_evidence,
    compose_attestation,
    map_evidence_to_clauses,
    score_clause_coverage,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
START, END, AT = "2026-01-01T00:00:00Z", "2026-12-31T23:59:59Z", "2027-01-05T09:00:00Z"
SELF = "playbook.nis2_self_assessment@v1"
POSTURE, TRIAGE, BACKUP, MFA = (
    "playbook.infra_posture_management@v1",
    "playbook.alert_triage@v1",
    "playbook.backup_recovery@v1",
    "playbook.mfa_secured_comms@v1",
)
OWN = {"a": [POSTURE], "b": [TRIAGE], "c": [BACKUP], "j": [MFA]}
ATOMS = [
    {"atom_id": a, "article": f"21(2)({c})", "playbook_refs": OWN.get(c, []) + [SELF]}
    for c, a in zip(CLAUSES, CLAUSE_ATOMS, strict=True)
] + [
    {"atom_id": "nis2:art-21-2-e-codebase", "article": "21(2)(e)", "playbook_refs": [POSTURE]},
    {"atom_id": "nis2:art-23-early-warning", "article": "23(4)(a)", "playbook_refs": [TRIAGE]},
    {"atom_id": "nis2:rulebook-2-malware", "article": "Rulebook 2 – Malware", "playbook_refs": []},
]


def rec(ref, pb, at="2026-12-01T00:00:00Z") -> dict:
    return {"evidence_ref": ref, "playbook": pb, "captured_at": at}


RECORDS = [
    rec("ev:posture", POSTURE),
    rec("ev:triage", TRIAGE),
    rec("ev:backup", BACKUP, "2026-02-01T00:00:00Z"),
    rec("ev:mfa", MFA),
]


def collect(
    records=None, trigger="scheduled_review", trigger_ref=None, at=AT, start=START, end=END
) -> dict:
    return collect_clause_evidence(
        "window:2026-annual",
        start,
        end,
        trigger,
        trigger_ref,
        RECORDS if records is None else records,
        at,
    )


def mapping(es=None, atoms=None, overlays=None) -> dict:
    return map_evidence_to_clauses(
        es or collect(), ATOMS if atoms is None else atoms, overlays or {}
    )


def fresh(days=90) -> dict:
    return dict.fromkeys(CLAUSES, days)


def exc(point, ref=None, approved="2026-06-01T00:00:00Z", expires=None) -> dict:
    return {
        "clause": point,
        "exception_ref": ref or f"exc:{point}",
        "compensating_measure_ref": f"measure:{point}",
        "approved_at": approved,
        "expires_at": expires,
    }


def score(mp=None, freshness=None, exceptions=(), missed=False, at=AT) -> dict:
    return score_clause_coverage(
        mp or mapping(), freshness or fresh(), list(exceptions), missed, at
    )


def buckets(sc) -> dict:
    return {c["clause"]: c["bucket"] for c in sc["clauses"]}


def attest(es=None, mp=None, sc=None) -> dict:
    es = es or collect()
    mp = mp or mapping(es)
    sc = sc or score(mp)
    return compose_attestation(es, mp, sc, "wf:nis2", "exec:1", "2027-01-05T10:00:00Z")


# --- collection


def test_the_atom_set_is_the_whole_article():
    es = collect()
    assert es["clause_atoms"] == [f"nis2:art-21-2-{c}" for c in "abcdefghij"]
    assert len(CLAUSES) == 10


def test_collection_is_deterministic_and_content_addressed():
    assert collect() == collect()
    assert collect()["evidence_set_id"] != collect(records=RECORDS[:2])["evidence_set_id"]
    assert collect(records=list(reversed(RECORDS))) == collect()


def test_triggers_name_their_request():
    es = collect(trigger="supervisory_request", trigger_ref="request:ca-2027-004")
    assert es["trigger_ref"] == "request:ca-2027-004"
    assert collect(trigger_ref="")["trigger_ref"] is None
    with pytest.raises(InvalidEvidenceCollectionError, match="names no request"):
        collect(trigger_ref="request:x")
    with pytest.raises(InvalidEvidenceCollectionError, match="not a reference"):
        collect(trigger="on_demand")


def test_evidence_outside_the_window_is_excluded_and_listed():
    es = collect(records=RECORDS + [rec("ev:old", POSTURE, "2025-12-31T23:59:59Z")])
    assert "ev:old" not in [r["evidence_ref"] for r in es["records"]]
    assert es["excluded_outside_window"] == ["ev:old"]


def test_an_earlier_attestation_is_not_evidence():
    es = collect(records=RECORDS + [rec("ev:last-year", SELF), rec("ev:v2", SELF[:-1] + "2")])
    assert es["excluded_own_attestations"] == ["ev:last-year", "ev:v2"]
    assert all(r["playbook"] != SELF for r in es["records"])


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"records": [rec("ev:1", "posture")]}, "stable id"),
        ({"records": [rec("ev:1", POSTURE), rec("ev:1", TRIAGE)]}, "twice"),
        ({"records": [{"evidence_ref": "ev:1", "playbook": POSTURE}]}, "exactly"),
        ({"records": [rec("ev:1", POSTURE, "2026-12-01")]}, "Zulu"),
        ({"trigger": "quarterly"}, "must be one of"),
        ({"at": "2026-12-01T00:00:00Z"}, "before the window closes"),
        ({"start": END, "end": START}, "precedes"),
    ],
)
def test_collection_refusals(kwargs, match):
    with pytest.raises(InvalidEvidenceCollectionError, match=match):
        collect(**kwargs)


# --- mapping


def test_every_point_is_enumerated_with_its_evidence():
    mp = mapping()
    assert [c["clause"] for c in mp["clauses"]] == list(CLAUSES)
    got = {c["clause"]: [r["evidence_ref"] for r in c["evidence"]] for c in mp["clauses"]}
    assert got["a"] == ["ev:posture"]
    assert got["b"] == ["ev:triage"]
    assert got["d"] == []
    assert got["e"] == ["ev:posture"]  # through the codebase atom, not the point's own
    assert mp["unbound_evidence"] == []


def test_a_point_keeps_all_its_atoms():
    e = next(c for c in mapping()["clauses"] if c["clause"] == "e")
    assert e["atoms"] == ["nis2:art-21-2-e", "nis2:art-21-2-e-codebase"]
    assert e["evidence"][0]["atoms"] == ["nis2:art-21-2-e-codebase"]


def test_atoms_outside_article_21_2_are_ignored():
    es = collect(records=[rec("ev:other", "playbook.other@v1")])
    mp = mapping(es)
    assert mp["unbound_evidence"] == ["ev:other"]
    assert all("nis2:art-23-early-warning" not in c["atoms"] for c in mp["clauses"])


def test_the_overlay_rides_along():
    overlay = {
        "control_refs": ["control.cspm_baseline@v1", "control.cspm_baseline@v1"],
        "telemetry_refs": [],
        "metric_refs": ["kpi.cloud_posture_coverage@v1"],
    }
    mp = mapping(overlays={POSTURE: overlay})
    a = next(c for c in mp["clauses"] if c["clause"] == "a")
    assert a["evidence"][0]["overlay"]["control_refs"] == ["control.cspm_baseline@v1"]
    b = next(c for c in mp["clauses"] if c["clause"] == "b")
    assert b["evidence"][0]["overlay"] is None


def test_mapping_refusals():
    with pytest.raises(InvalidClauseMappingError, match="twice"):
        mapping(atoms=ATOMS + [ATOMS[0]])
    with pytest.raises(InvalidClauseMappingError, match="lacks the playbook's own atoms"):
        mapping(atoms=ATOMS[1:])
    wrong = [dict(ATOMS[0], article="21(2)(b)")] + ATOMS[1:]
    with pytest.raises(InvalidClauseMappingError, match=r"must cite Art. 21\(2\)\(a\)"):
        mapping(atoms=wrong)
    with pytest.raises(InvalidClauseMappingError, match="must be a string"):
        mapping(atoms=ATOMS + [{"atom_id": "nis2:x", "article": 21, "playbook_refs": []}])
    with pytest.raises(InvalidClauseMappingError, match="exactly"):
        mapping(overlays={POSTURE: {"control_refs": []}})
    with pytest.raises(InvalidClauseMappingError, match="stable id"):
        mapping(overlays={"posture": dict.fromkeys(OVERLAY_KEYS, [])})


def corpus_index() -> list:
    paths = sorted((REPO_ROOT / "content" / "mappings" / "nis2").glob("*.yaml"))
    return atom_index_from_mappings([yaml.safe_load(p.read_text()) for p in paths])


def test_the_corpus_atom_index_carries_the_playbooks_own_atoms():
    index = corpus_index()
    producers = sorted({p for a in index for p in a["playbook_refs"]} - {SELF})
    records = [rec(f"ev:{i}", p) for i, p in enumerate(producers)] + [rec("ev:own", SELF)]
    mp = map_evidence_to_clauses(collect(records=records), index, {})
    # every point has an atom and a playbook other than this one to evidence it
    assert all(c["evidence"] for c in mp["clauses"])


def test_the_atom_index_builder():
    docs = [
        {"entries": [{"id": "nis2:b", "regulation": {"article": "21(2)(b)"}}]},
        None,
        {"framework": "nis2"},
        {
            "entries": [
                {
                    "id": "nis2:a",
                    "regulation": {"article": "21(2)(a)"},
                    "playbook_refs": [POSTURE],
                }
            ]
        },
    ]
    assert atom_index_from_mappings(docs) == [
        {"atom_id": "nis2:a", "article": "21(2)(a)", "playbook_refs": [POSTURE]},
        {"atom_id": "nis2:b", "article": "21(2)(b)", "playbook_refs": []},
    ]
    assert atom_index_from_mappings(list(reversed(docs))) == atom_index_from_mappings(docs)
    with pytest.raises(InvalidClauseMappingError, match="regulation"):
        atom_index_from_mappings([{"entries": [{"id": "nis2:x"}]}])
    with pytest.raises(InvalidClauseMappingError, match="must be a list"):
        atom_index_from_mappings({"entries": []})


# --- scoring


def test_the_four_buckets():
    sc = score(exceptions=[exc("d")])
    got = buckets(sc)
    assert got["a"] == got["b"] == got["j"] == "present_and_current"
    assert got["c"] == "present_but_stale"
    assert got["d"] == "absent_with_declared_exception"
    assert got["f"] == "absent_uncovered"
    assert BUCKETS[:4] == (
        "present_and_current",
        "present_but_stale",
        "absent_with_declared_exception",
        "absent_uncovered",
    )


def test_freshness_is_per_point():
    f = fresh()
    f["c"] = 400
    assert buckets(score(freshness=f))["c"] == "present_and_current"


def test_only_an_exception_in_force_covers():
    expired = exc("d", expires="2026-12-01T00:00:00Z")
    sc = score(exceptions=[expired])
    assert buckets(sc)["d"] == "absent_uncovered"
    d = next(c for c in sc["clauses"] if c["clause"] == "d")
    assert d["exceptions"][0]["in_force"] is False
    assert buckets(score(exceptions=[exc("a")]))["a"] == "present_and_current"


def test_a_missed_deadline_leaves_every_point_unscored():
    assert set(buckets(score(missed=True)).values()) == {"unscored"}


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"freshness": {"a": 90}}, "exactly"),
        ({"freshness": dict(fresh(), a=0)}, "positive integer"),
        ({"freshness": dict(fresh(), a=True)}, "positive integer"),
        ({"exceptions": [exc("k")]}, "Art. 21"),
        ({"exceptions": [exc("d"), exc("e", ref="exc:d")]}, "twice"),
        ({"exceptions": [exc("d", approved="2027-02-01T00:00:00Z")]}, "after the scoring"),
        ({"exceptions": [exc("d", expires="2026-05-01T00:00:00Z")]}, "before it is approved"),
        ({"missed": "false"}, "boolean"),
        ({"at": "2026-11-15T00:00:00Z"}, "after the scoring instant"),
    ],
)
def test_scoring_refusals(kwargs, match):
    with pytest.raises(InvalidCoverageScoringError, match=match):
        score(**kwargs)


def test_scoring_refuses_a_mapping_without_the_ten_points():
    mp = mapping()
    with pytest.raises(InvalidCoverageScoringError, match="ten"):
        score(dict(mp, clauses=mp["clauses"][:9]))


# --- attestation


def test_the_attestation_carries_the_whole_record():
    es = collect(records=RECORDS + [rec("ev:own", SELF), rec("ev:x", "playbook.other@v1")])
    a = attest(es)
    assert a["verdict"] == "partial_coverage_with_gaps"
    assert [c["atom_id"] for c in a["clauses"]] == list(CLAUSE_ATOMS)
    assert a["excluded_own_attestations"] == ["ev:own"]
    assert a["unbound_evidence"] == ["ev:x"]
    assert a["scored"] is True
    assert a["attestation_id"] == attest(es)["attestation_id"]


def test_the_verdicts():
    every = [rec(f"ev:{c}", f"playbook.p{c}@v1") for c in CLAUSES]
    atoms = [
        {"atom_id": a, "article": f"21(2)({c})", "playbook_refs": [f"playbook.p{c}@v1"]}
        for c, a in zip(CLAUSES, CLAUSE_ATOMS, strict=True)
    ]
    es = collect(records=every)
    mp = mapping(es, atoms)
    assert attest(es, mp, score(mp))["verdict"] == "all_present_and_current"

    es = collect(records=every[1:])
    mp = mapping(es, atoms)
    assert attest(es, mp, score(mp, exceptions=[exc("a")]))["verdict"] == VERDICTS[1]
    assert attest(es, mp, score(mp))["verdict"] == "partial_coverage_with_gaps"
    assert attest(es, mp, score(mp, missed=True))["verdict"] == "uncovered"

    es = collect(records=[])
    mp = mapping(es, atoms)
    assert attest(es, mp, score(mp, exceptions=[exc("a")]))["verdict"] == "uncovered"


def test_every_attestation_conforms_to_the_evidence_schema():
    schema = json.loads(
        (REPO_ROOT / "schemas" / "evidence" / "nis2-self-assessment.schema.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    v = Draft202012Validator(schema)
    every = [rec(f"ev:{c}", f"playbook.p{c}@v1") for c in CLAUSES]
    atoms = [
        {"atom_id": a, "article": f"21(2)({c})", "playbook_refs": [f"playbook.p{c}@v1"]}
        for c, a in zip(CLAUSES, CLAUSE_ATOMS, strict=True)
    ]
    full, most = collect(records=every), collect(records=every[1:])
    gaps = collect(
        records=RECORDS + [rec("ev:old", POSTURE, "2025-01-01T00:00:00Z"), rec("ev:own", SELF)],
        trigger="supervisory_request",
        trigger_ref="req:authority-2027-01",
    )
    outs = [
        attest(full, mapping(full, atoms)),
        attest(gaps),
        attest(most, mapping(most, atoms), score(mapping(most, atoms), exceptions=[exc("a")])),
        attest(gaps, sc=score(mapping(gaps), missed=True)),
        attest(collect(records=[])),
    ]
    assert {o["verdict"] for o in outs} == set(VERDICTS)
    for out in outs:
        errors = [e.message for e in v.iter_errors(out)]
        assert not errors, errors
    assert gaps["excluded_outside_window"] and gaps["excluded_own_attestations"]


def test_the_attestation_checks_its_joins():
    es, other = collect(), collect(records=RECORDS[:1])
    mp = mapping(es)
    with pytest.raises(InvalidAttestationError, match="evidence set"):
        attest(other, mp, score(mp))
    with pytest.raises(InvalidAttestationError, match="of this mapping"):
        attest(es, mp, score(mapping(other)))
    with pytest.raises(InvalidAttestationError, match="corresponding step output"):
        attest(es, mp, {"scoring_id": "x"})
