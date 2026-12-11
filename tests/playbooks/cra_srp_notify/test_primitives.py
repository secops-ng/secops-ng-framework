"""Unit coverage for the cra_srp_notify primitives (CORE-PRIM).

Each test pins one rule of the manufacturer's notification cascade under
Regulation (EU) 2024/2847, Art. 14, as the primitives encode it, and the
refusals at the JSON-native boundary.
"""

from __future__ import annotations

import pytest

from content.playbooks.cra_srp_notify.primitives import (
    ARTICLE,
    CONTENT,
    STAGES,
    InvalidCaseError,
    InvalidClockError,
    InvalidSubmissionError,
    compose_submission,
    final_report_due,
    open_case,
    record_receipt,
)

AEV, SI = "actively_exploited_vulnerability", "severe_incident"
AWARE = "2026-10-01T10:15:00Z"


def case(
    kind=AEV,
    evidence="ev:kev-listing",
    grounds=None,
    state="NL",
    basis="main_establishment",
    aware=AWARE,
    opened=AWARE,
    case_id="case:42",
) -> dict:
    if grounds is None:
        grounds = [] if kind == AEV else ["malicious_code"]
    if kind == SI and evidence == "ev:kev-listing":
        evidence = None
    return open_case(case_id, kind, aware, evidence, grounds, state, basis, opened)


def content(kind, stage, **over) -> dict:
    base = {}
    for field, required in CONTENT[(kind, stage)].items():
        if field == "member_states":
            base[field] = ["DE", "NL"]
        elif field == "suspected_unlawful_or_malicious":
            base[field] = True
        else:
            base[field] = f"doc:{field}" if required else None
    return {**base, **over}


def submit(c, stage, previous=None, fr=None, at="2026-10-01T12:00:00Z", **over):
    return compose_submission(c, stage, content(c["clock_kind"], stage, **over), previous, fr, at)


def chain(kind=AEV, ew_at="2026-10-01T12:00:00Z", n_at="2026-10-03T09:00:00Z"):
    c = case(kind)
    ew = record_receipt(submit(c, "early_warning", at=ew_at), "srp:ew-1", ew_at)
    n = record_receipt(submit(c, "notification", previous=ew, at=n_at), "srp:n-1", n_at)
    return c, ew, n


# --- case


def test_awareness_anchors_the_first_two_deadlines():
    c = case()
    assert c["early_warning_due_at"] == "2026-10-02T10:15:00Z"
    assert c["notification_due_at"] == "2026-10-04T10:15:00Z"
    assert case(SI)["notification_due_at"] == "2026-10-04T10:15:00Z"


def test_the_case_is_content_addressed():
    assert case() == case()
    assert case()["case_ref"] != case(state="DE")["case_ref"]


def test_each_clock_needs_its_basis():
    assert case(SI, grounds=["malicious_code", "security_functions_affected"])[
        "incident_grounds"
    ] == ["security_functions_affected", "malicious_code"]
    with pytest.raises(InvalidCaseError, match="not a reference"):
        case(evidence=None)
    with pytest.raises(InvalidCaseError, match="no Art. 14\\(5\\)"):
        case(grounds=["malicious_code"])
    with pytest.raises(InvalidCaseError, match="at least one"):
        case(SI, grounds=[])
    with pytest.raises(InvalidCaseError, match="no exploitation evidence"):
        open_case("case:1", SI, AWARE, "ev:x", ["malicious_code"], "NL", "importer", AWARE)


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"kind": "data_breach"}, "must be one of"),
        ({"state": "CH"}, "EU Member State"),
        ({"state": "EL"}, "EU Member State"),
        ({"basis": "headquarters"}, "must be one of"),
        ({"opened": "2026-10-01T10:14:59Z"}, "before the manufacturer became aware"),
        ({"aware": "2026-10-01T10:15:00+02:00"}, "Zulu"),
        ({"kind": SI, "grounds": ["malicious_code", "malicious_code"]}, "twice"),
        ({"kind": SI, "grounds": ["data_loss"]}, "must be one of"),
    ],
)
def test_case_refusals(kwargs, match):
    with pytest.raises(InvalidCaseError, match=match):
        case(**kwargs)


# --- final-report clock


def test_a_vulnerability_final_report_runs_from_the_remedy():
    c = case()
    waiting = final_report_due(c, None, None)
    assert waiting["awaiting"] is True
    assert waiting["final_report_due_at"] is None
    assert waiting["anchor"] == "corrective_measure_available"
    due = final_report_due(c, "2026-10-20T08:00:00Z", None)
    assert due["final_report_due_at"] == "2026-11-03T08:00:00Z"
    assert due["awaiting"] is False


def test_an_incident_final_report_runs_from_the_notification_not_awareness():
    c, _, n = chain(SI)
    assert final_report_due(c, None, None)["awaiting"] is True
    due = final_report_due(c, None, n)
    assert due["anchor"] == "incident_notification_submitted"
    assert due["anchor_at"] == "2026-10-03T09:00:00Z"
    assert due["final_report_due_at"] == "2026-11-03T09:00:00Z"  # not 2026-11-01T10:15:00Z


@pytest.mark.parametrize(
    "submitted, due",
    [
        ("2027-01-31T09:00:00Z", "2027-02-28T09:00:00Z"),
        ("2028-01-31T09:00:00Z", "2028-02-29T09:00:00Z"),
        ("2026-12-15T09:00:00Z", "2027-01-15T09:00:00Z"),
        ("2026-08-31T09:00:00Z", "2026-09-30T09:00:00Z"),
    ],
)
def test_one_month_is_a_calendar_month(submitted, due):
    c = case(SI)
    receipt = {"case_ref": c["case_ref"], "stage": "notification", "submitted_at": submitted}
    assert final_report_due(c, None, receipt)["final_report_due_at"] == due


def test_clock_refusals():
    c, ew, n = chain(SI)
    with pytest.raises(InvalidClockError, match="not this case's incident notification"):
        final_report_due(c, None, ew)
    with pytest.raises(InvalidClockError, match="not this case's"):
        final_report_due(c, None, dict(n, case_ref="other"))
    with pytest.raises(InvalidClockError, match="does not run from a remedy"):
        final_report_due(c, "2026-10-20T08:00:00Z", None)
    with pytest.raises(InvalidClockError, match="does not run from the notification"):
        final_report_due(case(), None, n)
    with pytest.raises(InvalidClockError, match="Zulu"):
        final_report_due(case(), "2026-10-20", None)


# --- submissions


def test_the_cascade_in_order():
    c, ew, n = chain()
    fr_due = final_report_due(c, "2026-10-20T08:00:00Z", None)
    fr = submit(c, "final_report", previous=n, fr=fr_due, at="2026-10-25T08:00:00Z")
    assert fr["due_at"] == "2026-11-03T08:00:00Z"
    assert fr["article"] == "14(2)(c)"
    receipt = record_receipt(fr, "srp:fr-1", "2026-10-25T08:00:00Z")
    assert receipt["on_time"] is True
    assert [ew["stage"], n["stage"], receipt["stage"]] == list(STAGES)


def test_every_stage_goes_to_the_case_csirt_and_enisa():
    c = case(state="IE", basis="importer")
    s = submit(c, "early_warning")
    assert s["addressees"] == {"coordinator_csirt_member_state": "IE", "enisa": True}


def test_articles_follow_the_clock():
    assert [ARTICLE[(AEV, s)] for s in STAGES] == ["14(2)(a)", "14(2)(b)", "14(2)(c)"]
    assert [ARTICLE[(SI, s)] for s in STAGES] == ["14(4)(a)", "14(4)(b)", "14(4)(c)"]


def test_an_incident_early_warning_states_whether_malice_is_suspected():
    s = submit(case(SI), "early_warning", suspected_unlawful_or_malicious=False)
    assert s["content"]["suspected_unlawful_or_malicious"] is False
    with pytest.raises(InvalidSubmissionError, match="boolean"):
        submit(case(SI), "early_warning", suspected_unlawful_or_malicious="no")
    with pytest.raises(InvalidSubmissionError, match="exactly"):
        compose_submission(
            case(),
            "early_warning",
            {"member_states": [], "suspected_unlawful_or_malicious": True},
            None,
            None,
            "2026-10-01T12:00:00Z",
        )


def test_member_states_are_where_applicable():
    assert submit(case(), "early_warning", member_states=[])["content"]["member_states"] == []
    assert submit(case(), "early_warning", member_states=["NL", "AT"])["content"][
        "member_states"
    ] == ["AT", "NL"]
    with pytest.raises(InvalidSubmissionError, match="twice"):
        submit(case(), "early_warning", member_states=["NL", "NL"])
    with pytest.raises(InvalidSubmissionError, match="EU Member State"):
        submit(case(), "early_warning", member_states=["NO"])


def test_optional_content_is_carried_as_none_and_required_content_is_refused():
    c, ew, _ = chain()
    n = submit(c, "notification", previous=ew)
    assert n["content"]["product_info_ref"] is None
    with pytest.raises(InvalidSubmissionError, match="not a reference"):
        submit(c, "notification", previous=ew, exploit_and_vulnerability_ref=None)
    with pytest.raises(InvalidSubmissionError, match="not a reference"):
        submit(c, "notification", previous=ew, product_info_ref="has spaces")


def test_incident_final_report_requires_all_three_items():
    c, _, n = chain(SI)
    due = final_report_due(c, None, n)
    for field in ("incident_description_ref", "root_cause_ref", "mitigation_ref"):
        with pytest.raises(InvalidSubmissionError, match="not a reference"):
            submit(c, "final_report", previous=n, fr=due, at="2026-10-20T00:00:00Z", **{field: ""})


def test_stages_cannot_skip_or_cross_cases():
    c, ew, n = chain()
    with pytest.raises(InvalidSubmissionError, match="corresponding step output"):
        submit(c, "notification", previous=None)
    with pytest.raises(InvalidSubmissionError, match="notification receipt"):
        submit(c, "final_report", previous=ew, fr=final_report_due(c, AWARE, None))
    other = case(case_id="case:43")
    with pytest.raises(InvalidSubmissionError, match="early_warning receipt"):
        submit(other, "notification", previous=ew)
    with pytest.raises(InvalidSubmissionError, match="follows no earlier stage"):
        submit(c, "early_warning", previous=ew)
    with pytest.raises(InvalidSubmissionError, match="before the early_warning was submitted"):
        submit(c, "notification", previous=ew, at="2026-10-01T11:00:00Z")


def test_the_final_report_waits_for_its_anchor():
    c, _, n = chain()
    later = "2026-10-25T08:00:00Z"
    with pytest.raises(InvalidSubmissionError, match="anchor event is awaited"):
        submit(c, "final_report", previous=n, fr=final_report_due(c, None, None), at=later)
    elsewhere = final_report_due(case(case_id="x:1"), AWARE, None)
    with pytest.raises(InvalidSubmissionError, match="another case"):
        submit(c, "final_report", previous=n, fr=elsewhere, at=later)
    with pytest.raises(InvalidSubmissionError, match="takes no final-report deadline"):
        submit(c, "early_warning", fr=final_report_due(c, AWARE, None))


def test_late_is_recorded_not_refused():
    c = case()
    s = submit(c, "early_warning", at="2026-10-02T11:00:00Z")
    r = record_receipt(s, "srp:ew-late", "2026-10-02T11:15:00Z")
    assert r["on_time"] is False
    assert r["late_by_seconds"] == 3600
    at_composition = record_receipt(s, "srp:ew", s["composed_at"])
    assert at_composition["late_by_seconds"] == 2700


def test_receipt_refusals():
    s = submit(case(), "early_warning")
    with pytest.raises(InvalidSubmissionError, match="before it is composed"):
        record_receipt(s, "srp:1", "2026-10-01T11:59:59Z")
    with pytest.raises(InvalidSubmissionError, match="not a reference"):
        record_receipt(s, "", "2026-10-01T12:00:00Z")
    with pytest.raises(InvalidSubmissionError, match="corresponding step output"):
        record_receipt({"submission_ref": "x"}, "srp:1", "2026-10-01T12:00:00Z")


def test_unknown_stage_is_refused():
    with pytest.raises(InvalidSubmissionError, match="stage must be one of"):
        compose_submission(case(), "intermediate_report", {}, None, None, AWARE)
