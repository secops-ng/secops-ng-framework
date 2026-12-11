"""Unit coverage for the dora_ict_risk_selfassess primitives (CORE-PRIM).

Each test pins one rule of the review of the ICT risk management framework
(Regulation (EU) 2022/2554, Art. 6(5)) as the primitives encode it, and the
refusals at the JSON-native boundary.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from content.playbooks.dora_ict_risk_selfassess.primitives import (
    BUCKETS,
    CHAPTER_II,
    TRIGGERS,
    VERDICTS,
    InvalidAttestationError,
    InvalidCoverageScoringError,
    InvalidEvidenceCollectionError,
    InvalidSectionMappingError,
    collect_section_evidence,
    compose_attestation,
    map_evidence_to_sections,
    score_section_coverage,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
FIVE = ["6", "7", "8", "10", "11"]
START, END, AT = "2026-01-01T00:00:00Z", "2026-12-31T23:59:59Z", "2027-01-05T09:00:00Z"
POSTURE, DETECT, IR = (
    "playbook.posture@v1",
    "playbook.detection_engineering@v1",
    "playbook.incident_management@v1",
)
ATOMS = [
    {"atom_id": "dora:art-6-framework", "article": "6", "playbook_refs": [POSTURE]},
    {"atom_id": "dora:art-10-detection", "article": "10", "playbook_refs": [DETECT]},
    {"atom_id": "dora:art-11-response-recovery", "article": "11", "playbook_refs": [IR, POSTURE]},
    {"atom_id": "dora:art-19-reporting", "article": "19(4)", "playbook_refs": [IR]},
]


def rec(ref, pb, at="2026-12-01T00:00:00Z") -> dict:
    return {"evidence_ref": ref, "playbook": pb, "captured_at": at}


RECORDS = [
    rec("ev:posture", POSTURE),
    rec("ev:detect", DETECT, "2026-03-01T00:00:00Z"),
    rec("ev:ir", IR),
]


def collect(
    records=None,
    scope=None,
    trigger="scheduled_review",
    trigger_ref=None,
    at=AT,
    start=START,
    end=END,
) -> dict:
    return collect_section_evidence(
        "window:2026-annual",
        start,
        end,
        trigger,
        trigger_ref,
        FIVE if scope is None else scope,
        RECORDS if records is None else records,
        at,
    )


def mapping(es=None, atoms=None) -> dict:
    return map_evidence_to_sections(es or collect(), ATOMS if atoms is None else atoms)


def fresh(days=90, scope=None) -> dict:
    return {a: days for a in (FIVE if scope is None else scope)}


def score(mp=None, freshness=None, exceptions=None, missed=False, at=AT) -> dict:
    return score_section_coverage(
        mp or mapping(), freshness or fresh(), exceptions or [], missed, at
    )


def exc(article, ref="exc:1", approved="2026-06-01T00:00:00Z", expires=None) -> dict:
    return {
        "article": article,
        "exception_ref": ref,
        "compensating_measure_ref": "cm:" + ref.split(":")[1],
        "approved_at": approved,
        "expires_at": expires,
    }


def attest(es=None, mp=None, sc=None) -> dict:
    es = es or collect()
    mp = mp or mapping(es)
    sc = sc or score(mp)
    return compose_attestation(es, mp, sc, "wf:selfassess", "exec:0001", AT)


def buckets(sc) -> dict:
    return {s["article"]: s["bucket"] for s in sc["sections"]}


# --- collection (Art. 6(5) triggers, scope)


def test_chapter_ii_is_articles_5_to_14():
    assert list(CHAPTER_II) == [str(n) for n in range(5, 15)]
    assert CHAPTER_II["9"] == "Protection and prevention"


def test_the_art_6_5_triggers():
    assert TRIGGERS == (
        "scheduled_review",
        "major_ict_incident",
        "supervisory_instruction",
        "testing_conclusion",
        "audit_conclusion",
    )
    assert (
        collect(trigger="major_ict_incident", trigger_ref="inc:2026-07")["trigger_ref"]
        == "inc:2026-07"
    )


def test_an_event_trigger_names_its_event_and_a_scheduled_one_does_not():
    with pytest.raises(InvalidEvidenceCollectionError, match="reference"):
        collect(trigger="audit_conclusion", trigger_ref="")
    with pytest.raises(InvalidEvidenceCollectionError, match="names no triggering event"):
        collect(trigger_ref="inc:1")


def test_articles_left_out_of_scope_are_listed():
    es = collect()
    assert es["scope_articles"] == FIVE
    assert es["articles_not_assessed"] == ["5", "9", "12", "13", "14"]
    assert collect(scope=list(CHAPTER_II))["articles_not_assessed"] == []


def test_scope_is_kept_in_the_regulations_order():
    assert collect(scope=["11", "6", "10", "7", "8"])["scope_articles"] == FIVE


def test_evidence_outside_the_window_is_excluded_and_listed():
    es = collect(records=RECORDS + [rec("ev:old", POSTURE, "2025-12-31T23:59:59Z")])
    assert [r["evidence_ref"] for r in es["records"]] == ["ev:detect", "ev:ir", "ev:posture"]
    assert es["excluded_outside_window"] == ["ev:old"]


def test_an_earlier_attestation_is_not_evidence():
    es = collect(records=RECORDS + [rec("ev:last-year", "playbook.dora_ict_risk_selfassess@v1")])
    assert "ev:last-year" not in [r["evidence_ref"] for r in es["records"]]
    assert es["excluded_own_attestations"] == ["ev:last-year"]
    assert es["excluded_outside_window"] == []


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"records": [rec("ev:1", "posture")]}, "stable id"),
        ({"records": [rec("ev:1", POSTURE), rec("ev:1", DETECT)]}, "twice"),
        ({"scope": ["15"]}, "Chapter II"),
        ({"scope": ["6", "6"]}, "twice"),
        ({"scope": []}, "at least one"),
        ({"trigger": "quarterly"}, "must be one of"),
        ({"at": "2026-12-01T00:00:00Z"}, "before the window closes"),
        ({"start": END, "end": START}, "precedes"),
    ],
)
def test_collection_refusals(kwargs, match):
    with pytest.raises(InvalidEvidenceCollectionError, match=match):
        collect(**kwargs)


def test_the_evidence_set_id_replays_and_tracks_content():
    assert collect()["evidence_set_id"] == collect()["evidence_set_id"]
    assert collect()["evidence_set_id"] != collect(records=RECORDS[:2])["evidence_set_id"]


# --- mapping


def test_every_in_scope_article_is_enumerated_with_its_evidence():
    mp = mapping()
    by = {s["article"]: s for s in mp["sections"]}
    assert list(by) == FIVE
    assert [e["evidence_ref"] for e in by["6"]["evidence"]] == ["ev:posture"]
    assert [e["evidence_ref"] for e in by["11"]["evidence"]] == ["ev:ir", "ev:posture"]
    assert by["7"]["evidence"] == [] and by["8"]["atoms"] == []
    assert by["11"]["evidence"][1]["atoms"] == ["dora:art-11-response-recovery"]


def test_atoms_outside_chapter_ii_are_ignored_and_unbound_evidence_kept():
    es = collect(records=RECORDS + [rec("ev:other", "playbook.vuln_intake@v1")])
    mp = mapping(es)
    assert all("dora:art-19-reporting" not in s["atoms"] for s in mp["sections"])
    assert mp["unbound_evidence"] == ["ev:other"]


def test_out_of_scope_articles_do_not_bind():
    atoms = ATOMS + [
        {"atom_id": "dora:art-9-crypto", "article": "9(2)", "playbook_refs": [POSTURE]}
    ]
    mp = mapping(atoms=atoms)
    assert all(s["article"] != "9" for s in mp["sections"])


def test_paragraph_level_atoms_bind_to_their_article():
    es = collect(scope=["9"], records=[rec("ev:crypto", "playbook.cryptographic_controls@v1")])
    atoms = [
        {
            "atom_id": "dora:art-9-crypto",
            "article": "9(2)",
            "playbook_refs": ["playbook.cryptographic_controls@v1"],
        }
    ]
    assert mapping(es, atoms)["sections"][0]["evidence"][0]["atoms"] == ["dora:art-9-crypto"]


def test_mapping_refusals():
    with pytest.raises(InvalidSectionMappingError, match="twice"):
        mapping(atoms=ATOMS + [ATOMS[0]])
    with pytest.raises(InvalidSectionMappingError, match="read like"):
        mapping(atoms=[{"atom_id": "dora:x", "article": "Art. 6", "playbook_refs": []}])
    multi = mapping(atoms=[{"atom_id": "dora:x", "article": "6; 7", "playbook_refs": [POSTURE]}])
    assert [s["atoms"] for s in multi["sections"][:2]] == [["dora:x"], ["dora:x"]]


def test_the_corpus_atom_index_maps_the_playbooks_own_atoms():
    index = []
    for path in sorted((REPO_ROOT / "content" / "mappings" / "dora").glob("article-*.yaml")):
        for entry in (yaml.safe_load(path.read_text()) or {}).get("entries", []):
            index.append(
                {
                    "atom_id": entry["id"],
                    "article": str(entry["regulation"]["article"]),
                    "playbook_refs": entry.get("playbook_refs") or [],
                }
            )
    own = "playbook.dora_ict_risk_selfassess@v1"
    producers = sorted({p for a in index for p in a["playbook_refs"]} - {own})
    records = [rec(f"ev:{i}", p) for i, p in enumerate(producers)] + [rec("ev:own", own)]
    es = collect(scope=list(CHAPTER_II), records=records)
    assert es["excluded_own_attestations"] == ["ev:own"]
    mp = map_evidence_to_sections(es, index)
    assert all(s["atoms"] for s in mp["sections"])  # every Chapter II article has at least one atom
    # Art. 7's only atom names this playbook alone: no other playbook evidences it yet, so it
    # scores as uncovered unless the operator declares an exception.
    assert {s["article"] for s in mp["sections"] if not s["evidence"]} <= {"7"}


# --- scoring


def test_the_four_buckets():
    sc = score(exceptions=[exc("7")])
    assert buckets(sc) == {
        "6": "present_and_current",
        "7": "absent_with_declared_exception",
        "8": "absent_uncovered",
        "10": "present_but_stale",
        "11": "present_and_current",
    }
    assert BUCKETS[:4] == (
        "present_and_current",
        "present_but_stale",
        "absent_with_declared_exception",
        "absent_uncovered",
    )


def test_freshness_is_per_article():
    f = fresh()
    f["10"] = 400
    assert buckets(score(freshness=f))["10"] == "present_and_current"


def test_an_expired_exception_does_not_cover():
    sc = score(exceptions=[exc("7", expires="2026-12-01T00:00:00Z")])
    assert buckets(sc)["7"] == "absent_uncovered"
    assert sc["sections"][1]["exceptions"][0]["in_force"] is False


def test_an_exception_beside_evidence_changes_nothing():
    sc = score(exceptions=[exc("10")])
    assert buckets(sc)["10"] == "present_but_stale"
    assert sc["sections"][3]["exceptions"][0]["exception_ref"] == "exc:1"


def test_a_missed_deadline_leaves_every_article_unscored():
    sc = score(missed=True)
    assert set(buckets(sc).values()) == {"unscored"} and sc["deadline_missed"] is True


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"freshness": {"6": 90}}, "exactly the in-scope articles"),
        ({"freshness": {a: 0 for a in FIVE}}, "positive integer"),
        ({"exceptions": [exc("9")]}, "does not assess"),
        ({"exceptions": [exc("7"), exc("8")]}, "twice"),
        ({"exceptions": [exc("7", approved="2027-02-01T00:00:00Z")]}, "after the scoring instant"),
        ({"exceptions": [exc("7", expires="2026-05-01T00:00:00Z")]}, "expires before"),
        ({"at": "2026-11-15T00:00:00Z"}, "after the scoring instant"),
    ],
)
def test_scoring_refusals(kwargs, match):
    with pytest.raises(InvalidCoverageScoringError, match=match):
        score(**kwargs)


# --- attestation


def test_the_attestation_carries_the_verdict_and_its_scope():
    a = attest()
    assert a["verdict"] == "partial_coverage_with_gaps" and a["scored"] is True
    assert a["whole_chapter"] is False and a["articles_not_assessed"] == [
        "5",
        "9",
        "12",
        "13",
        "14",
    ]
    assert [s["article"] for s in a["sections"]] == FIVE
    assert a["attestation_id"] == attest()["attestation_id"]


def _attest_with(records, exceptions=None, scope=None, missed=False, freshness=None):
    es = collect(records=records, scope=scope)
    mp = mapping(es)
    sc = score(mp, freshness=freshness or fresh(scope=scope), exceptions=exceptions, missed=missed)
    return compose_attestation(es, mp, sc, "wf:selfassess", "exec:0001", AT)


def test_each_verdict():
    assert _attest_with([rec("ev:p", POSTURE)], scope=["6", "11"])["verdict"] == VERDICTS[0]
    assert (
        _attest_with([rec("ev:p", POSTURE)], scope=["6", "7"], exceptions=[exc("7")])["verdict"]
        == VERDICTS[1]
    )
    assert _attest_with([rec("ev:p", POSTURE)], scope=["6", "7"])["verdict"] == VERDICTS[2]
    assert _attest_with([], scope=["6", "7"], exceptions=[exc("7")])["verdict"] == VERDICTS[3]


def test_unscored_counts_as_uncovered_and_the_record_is_still_emitted():
    a = _attest_with([rec("ev:p", POSTURE)], scope=["6", "11"], missed=True)
    assert a["verdict"] == "uncovered" and a["scored"] is False
    assert {s["bucket"] for s in a["sections"]} == {"unscored"}


def test_a_whole_chapter_review_says_so():
    a = _attest_with([rec("ev:p", POSTURE)], scope=list(CHAPTER_II))
    assert a["whole_chapter"] is True and a["articles_not_assessed"] == []


def test_mismatched_joins_are_refused():
    es, other = collect(), collect(records=RECORDS[:1])
    mp = mapping(es)
    sc = score(mp)
    with pytest.raises(InvalidAttestationError, match="not of this evidence set"):
        compose_attestation(other, mp, sc, "wf:x", "exec:1", AT)
    with pytest.raises(InvalidAttestationError, match="not of this mapping"):
        compose_attestation(es, mapping(es, ATOMS[:1]), sc, "wf:x", "exec:1", AT)
