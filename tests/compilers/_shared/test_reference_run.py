"""The execution rules of the reference interpreter, one rule per test.

Every playbook here is built directly as an AST, so each test shows the
whole workflow it exercises. The canonical catalogue is run in
``tests/content/test_reference_runs.py``.
"""
from __future__ import annotations

from typing import Any

import pytest

from compilers._shared.cacao_parser.ast import (
    CoreBody,
    Playbook,
    SecOpsExtensions,
    StepSecOpsExtensions,
    StepType,
    Variable,
    WorkflowStep,
)
from compilers._shared.reference_run import InputError, analyse, run, seam_source

PRIMITIVES = "tests.compilers._shared.reference_run_primitives"


def var(description: str = "", *, external: bool = False, value: Any = None) -> Variable:
    return Variable(type_="string", description=description, external=external, value=value)


def start(to: str) -> WorkflowStep:
    return WorkflowStep("start", StepType.START, "start", on_completion=to)


def end(step_id: str = "end") -> WorkflowStep:
    return WorkflowStep(step_id, StepType.END, step_id)


def bound(
    step_id: str,
    primitive: str,
    in_: dict[str, str],
    out: str,
    *,
    to: str | None = "end",
    out_args: tuple[str, ...] = (),
    on_failure: str | None = None,
) -> WorkflowStep:
    return WorkflowStep(
        step_id,
        StepType.ACTION,
        step_id,
        on_completion=to,
        on_failure=on_failure,
        out_args=out_args or (out,),
        x_secops_ng=StepSecOpsExtensions(
            core_body=CoreBody(primitive=f"{PRIMITIVES}.{primitive}", in_=in_, out=out)
        ),
    )


def operator(
    step_id: str, *, to: str | None = "end", out_args: tuple[str, ...] = ()
) -> WorkflowStep:
    return WorkflowStep(step_id, StepType.ACTION, step_id, on_completion=to, out_args=out_args)


def gate(step_id: str, variable: str, *, true: str, false: str) -> WorkflowStep:
    return WorkflowStep(
        step_id, StepType.IF_CONDITION, step_id,
        on_success=true, on_failure=false, extra={"condition": variable},
    )


def switch(step_id: str, variable: str, cases: dict[str, str]) -> WorkflowStep:
    return WorkflowStep(
        step_id, StepType.SWITCH_CONDITION, step_id,
        extra={"switch": variable, "cases": cases},
    )


def playbook(variables: dict[str, Variable], *steps: WorkflowStep) -> Playbook:
    return Playbook(
        type="playbook",
        spec_version="cacao-2.0",
        id="playbook--00000000-0000-4000-8000-000000000000",
        name="synthetic",
        created_by="identity--00000000-0000-4000-8000-000000000000",
        created="2026-01-01T00:00:00Z",
        modified="2026-01-01T00:00:00Z",
        playbook_types=("investigation",),
        workflow_start="start",
        workflow={step.step_id: step for step in steps},
        x_secops_ng=SecOpsExtensions(
            stable_id="playbook.synthetic@v1", content_version="0.0.0", maturity="draft"
        ),
        playbook_variables=variables,
    )


def codes(pb: Playbook) -> set[tuple[str, str]]:
    return {(f.code, f.variable) for report in analyse(pb) for f in report.findings}


# --------------------------------------------------------------------------- #
# Reading and writing                                                         #
# --------------------------------------------------------------------------- #


def test_a_bound_step_reads_its_inputs_and_writes_its_out_variable() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__b__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__"}, "__b__"), end(),
    )
    result = run(pb, {"__a__": "hello"})
    assert result.completed and result.end == "end"
    assert result.variables["__b__"] == "HELLO"
    assert [(s.name, s.kind, s.wrote) for s in result.steps] == [
        ("start", "start", None), ("s1", "primitive", "__b__"), ("end", "end", None),
    ]


def test_a_dotted_read_takes_an_attribute_then_a_mapping_key() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__r__": var(), "__x__": var(), "__y__": var()},
        start("s1"),
        bound("s1", "make_record", {"value": "__a__"}, "__r__", to="s2"),
        bound("s2", "echo", {"value": "__r__.value"}, "__x__", to="s3"),
        bound("s3", "echo", {"value": "__r__.nested.inner"}, "__y__"),
        end(),
    )
    result = run(pb, {"__a__": "v"})
    assert (result.variables["__x__"], result.variables["__y__"]) == ("v", "v-inner")


def test_a_dotted_read_of_a_missing_field_stops_at_the_step() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__r__": var(), "__x__": var()},
        start("s1"),
        bound("s1", "make_record", {"value": "__a__"}, "__r__", to="s2"),
        bound("s2", "echo", {"value": "__r__.absent"}, "__x__"),
        end(),
    )
    result = run(pb, {"__a__": "v"})
    assert not result.completed
    assert (result.stop.step_name, result.stop.code) == ("s2", "missing_field")


def test_a_literal_expression_is_passed_as_written() -> None:
    pb = playbook(
        {"__b__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "'early_warning'"}, "__b__"), end(),
    )
    assert run(pb).variables["__b__"] == "EARLY_WARNING"


def test_an_expression_that_is_neither_a_read_nor_a_literal_stops() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__b__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__ + 'x'"}, "__b__"), end(),
    )
    assert run(pb, {"__a__": "v"}).stop.code == "unsupported_expression"


def test_a_declared_value_is_the_default() -> None:
    pb = playbook(
        {"__a__": var(external=True, value="preset"), "__b__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__"}, "__b__"), end(),
    )
    assert run(pb).variables["__b__"] == "PRESET"
    assert run(pb, {"__a__": "given"}).variables["__b__"] == "GIVEN"


def test_reading_a_variable_nothing_provides_stops_and_names_the_step() -> None:
    pb = playbook(
        {"__a__": var(), "__b__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__"}, "__b__"), end(),
    )
    result = run(pb)
    assert (result.stop.step_name, result.stop.code) == ("s1", "unset_variable")
    assert codes(pb) == {("never_produced", "__a__")}


# --------------------------------------------------------------------------- #
# Inputs                                                                      #
# --------------------------------------------------------------------------- #


def test_an_undeclared_input_is_a_caller_error() -> None:
    pb = playbook({}, start("end"), end())
    with pytest.raises(InputError, match="not a declared"):
        run(pb, {"__nope__": 1})


def test_supplying_a_variable_a_bound_step_writes_is_a_caller_error() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__b__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__"}, "__b__"), end(),
    )
    with pytest.raises(InputError, match="written by a bound step"):
        run(pb, {"__a__": "v", "__b__": "mine"})


def test_an_operator_step_runs_nothing_and_its_outputs_are_inputs() -> None:
    pb = playbook(
        {"__a__": var(), "__b__": var()},
        start("s1"),
        operator("s1", to="s2", out_args=("__a__",)),
        bound("s2", "needs_text", {"text": "__a__"}, "__b__"),
        end(),
    )
    result = run(pb, {"__a__": "from the operator"})
    assert result.completed
    assert [s.kind for s in result.steps] == ["start", "operator", "primitive", "end"]
    (report,) = analyse(pb)
    assert report.needs == {"__a__"} and not report.findings


# --------------------------------------------------------------------------- #
# Seam extraction                                                             #
# --------------------------------------------------------------------------- #

SEAM = "Extracted at the compile target's adapter seam from __r__.value."


def test_seam_source_reads_the_house_wording() -> None:
    assert seam_source(SEAM) == ("__r__", ("value",))
    assert seam_source("extracted from __r__ as a real boolean") == ("__r__", ())
    assert seam_source("An ordinary description.") is None


def test_a_seam_variable_is_extracted_when_first_read() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__r__": var(), "__v__": var(SEAM), "__x__": var()},
        start("s1"),
        bound("s1", "make_record", {"value": "__a__"}, "__r__", to="s2"),
        bound("s2", "needs_text", {"text": "__v__"}, "__x__"),
        end(),
    )
    result = run(pb, {"__a__": "v"})
    assert result.variables["__v__"] == "v" and result.variables["__x__"] == "V"
    assert not codes(pb)


def test_a_seam_description_that_names_no_field_cannot_be_extracted() -> None:
    pb = playbook(
        {
            "__a__": var(external=True),
            "__r__": var(),
            "__v__": var("extracted from __r__ as a real boolean"),
            "__x__": var(),
        },
        start("s1"),
        bound("s1", "make_record", {"value": "__a__"}, "__r__", to="s2"),
        bound("s2", "needs_text", {"text": "__v__"}, "__x__"),
        end(),
    )
    assert run(pb, {"__a__": "v"}).stop.code == "seam_source_without_field"
    assert codes(pb) == {("seam_source_without_field", "__v__")}


def test_seam_descriptions_that_lead_back_to_the_variable_stop_the_run() -> None:
    pb = playbook(
        {
            "__v__": var("Extracted from __w__.value."),
            "__w__": var("Extracted from __v__.value."),
            "__x__": var(),
        },
        start("s1"), bound("s1", "needs_text", {"text": "__v__"}, "__x__"), end(),
    )
    assert run(pb).stop.code == "circular_seam_source"
    assert codes(pb) == {("circular_seam_source", "__w__")}


# --------------------------------------------------------------------------- #
# Routing                                                                     #
# --------------------------------------------------------------------------- #


def _gated() -> Playbook:
    return playbook(
        {"__a__": var(external=True), "__hot__": var(), "__x__": var(), "__y__": var()},
        start("s1"),
        bound("s1", "is_high", {"value": "__a__"}, "__hot__", to="gate"),
        gate("gate", "__hot__", true="yes", false="no"),
        bound("yes", "needs_text", {"text": "__a__"}, "__x__", to="end-yes"),
        bound("no", "needs_text", {"text": "__a__"}, "__y__", to="end-no"),
        end("end-yes"),
        end("end-no"),
    )


@pytest.mark.parametrize(("value", "expected"), [("high", "end-yes"), ("low", "end-no")])
def test_an_if_condition_routes_on_a_bool(value: str, expected: str) -> None:
    assert run(_gated(), {"__a__": value}).end == expected


def test_an_if_condition_refuses_a_value_that_is_not_a_bool() -> None:
    pb = playbook(
        {"__a__": var(external=True)},
        start("gate"), gate("gate", "__a__", true="end", false="end"), end(),
    )
    result = run(pb, {"__a__": "true"})
    assert (result.stop.step_name, result.stop.code) == ("gate", "non_boolean_condition")


def _switched(cases: dict[str, str]) -> Playbook:
    return playbook(
        {"__a__": var(external=True), "__band__": var(), "__x__": var(), "__y__": var()},
        start("s1"),
        bound("s1", "band_of", {"value": "__a__"}, "__band__", to="sw"),
        switch("sw", "__band__", cases),
        bound("lo", "needs_text", {"text": "__a__"}, "__x__", to="end-lo"),
        bound("hi", "needs_text", {"text": "__a__"}, "__y__", to="end-hi"),
        end("end-lo"),
        end("end-hi"),
    )


def test_a_switch_routes_on_a_case_label_and_reads_an_enum_by_its_value() -> None:
    pb = _switched({"low": "lo", "high": "hi"})
    assert run(pb, {"__a__": "high"}).end == "end-hi"
    assert run(pb, {"__a__": "low"}).end == "end-lo"
    assert {report.branches for report in analyse(pb)} == {("low",), ("high",)}


def test_a_switch_value_with_no_case_stops_unless_a_default_is_declared() -> None:
    assert run(_switched({"low": "lo"}), {"__a__": "high"}).stop.code == "unmatched_switch_value"
    assert run(_switched({"low": "lo", "default": "hi"}), {"__a__": "high"}).end == "end-hi"


def test_a_parallel_step_runs_its_branches_in_the_order_listed() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var(), "__y__": var(), "__z__": var()},
        start("par"),
        WorkflowStep(
            "par", StepType.PARALLEL, "par", next_steps=("b1", "b2"), on_completion="after"
        ),
        bound("b1", "needs_text", {"text": "__a__"}, "__x__", to=None),
        bound("b2", "join", {"first": "__a__", "second": "__x__"}, "__y__", to=None),
        bound("after", "join", {"first": "__x__", "second": "__y__"}, "__z__"),
        end(),
    )
    result = run(pb, {"__a__": "v"})
    assert result.step_names() == ("start", "par", "b1", "b2", "after", "end")
    assert result.variables["__z__"] == "V+v+V"
    (report,) = analyse(pb)
    assert report.steps == ("start", "par", "b1", "b2", "after", "end") and not report.findings


def test_a_step_outside_a_branch_must_name_its_next_step() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__"}, "__x__", to=None), end(),
    )
    assert run(pb, {"__a__": "v"}).stop.code == "no_transition"
    assert codes(pb) == {("no_transition", "")}


def test_a_transition_to_a_step_that_does_not_exist_stops_the_run() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var()},
        start("s1"), bound("s1", "needs_text", {"text": "__a__"}, "__x__", to="nowhere"), end(),
    )
    result = run(pb, {"__a__": "v"})
    assert (result.stop.step_name, result.stop.code) == ("s1", "dangling_transition")
    assert codes(pb) == {("dangling_transition", "")}


def test_a_cycle_stops_at_the_step_reached_twice() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var(), "__y__": var()},
        start("s1"),
        bound("s1", "needs_text", {"text": "__a__"}, "__x__", to="s2"),
        bound("s2", "needs_text", {"text": "__a__"}, "__y__", to="s1"),
        end(),
    )
    assert run(pb, {"__a__": "v"}).stop.code == "revisited_step"
    assert codes(pb) == {("revisited_step", "")}


# --------------------------------------------------------------------------- #
# Absent values                                                               #
# --------------------------------------------------------------------------- #


def _after_a_branch(reader: WorkflowStep) -> Playbook:
    return playbook(
        {
            "__a__": var(external=True), "__go__": var(external=True),
            "__x__": var(), "__z__": var(),
        },
        start("gate"),
        gate("gate", "__go__", true="write", false="read"),
        bound("write", "needs_text", {"text": "__a__"}, "__x__", to="read"),
        reader,
        end(),
    )


def test_a_branch_output_reads_as_none_when_its_branch_did_not_run() -> None:
    pb = _after_a_branch(bound("read", "join", {"first": "__a__", "second": "__x__"}, "__z__"))
    assert run(pb, {"__a__": "v", "__go__": True}).variables["__z__"] == "v+V"
    assert run(pb, {"__a__": "v", "__go__": False}).variables["__z__"] == "v"
    assert not codes(pb)


def test_an_absent_value_must_be_accepted_by_the_parameter_that_reads_it() -> None:
    pb = _after_a_branch(bound("read", "needs_text", {"text": "__x__"}, "__z__"))
    assert codes(pb) == {("absent_value_not_accepted", "__x__")}
    result = run(pb, {"__a__": "v", "__go__": False})
    assert (result.stop.step_name, result.stop.code) == ("read", "primitive_raised")


def test_reading_a_variable_before_the_step_that_writes_it_is_an_ordering_error() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var(), "__z__": var()},
        start("read"),
        bound("read", "join", {"first": "__a__", "second": "__x__"}, "__z__", to="write"),
        bound("write", "needs_text", {"text": "__a__"}, "__x__"),
        end(),
    )
    assert codes(pb) == {("read_before_written", "__x__")}
    result = run(pb, {"__a__": "v"})
    assert (result.stop.step_name, result.stop.code) == ("write", "written_after_read")


def test_a_step_that_reads_its_own_out_variable_is_an_ordering_error() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var()},
        start("s1"), bound("s1", "join", {"first": "__a__", "second": "__x__"}, "__x__"), end(),
    )
    assert codes(pb) == {("read_before_written", "__x__")}
    assert run(pb, {"__a__": "v"}).stop.code == "written_after_read"


# --------------------------------------------------------------------------- #
# Failure                                                                     #
# --------------------------------------------------------------------------- #


def test_a_primitive_that_raises_stops_the_run_with_its_error() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var()},
        start("s1"), bound("s1", "boom", {"value": "__a__"}, "__x__"), end(),
    )
    stop = run(pb, {"__a__": "v"}).stop
    assert (stop.step_name, stop.code) == ("s1", "primitive_raised")
    assert "RuntimeError: cannot handle v" in stop.message


def test_a_primitive_that_raises_follows_on_failure_when_the_step_declares_it() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__x__": var()},
        start("s1"),
        bound("s1", "boom", {"value": "__a__"}, "__x__", on_failure="end-failed"),
        end(),
        end("end-failed"),
    )
    result = run(pb, {"__a__": "v"})
    assert result.end == "end-failed" and "__x__" not in result.variables


# --------------------------------------------------------------------------- #
# analyse                                                                     #
# --------------------------------------------------------------------------- #


def test_analyse_reports_what_each_path_needs() -> None:
    reports = {report.branches: report for report in analyse(_gated())}
    assert set(reports) == {("true",), ("false",)}
    assert all(report.needs == {"__a__"} and not report.findings for report in reports.values())
    assert reports[("true",)].end == "end-yes" and reports[("false",)].end == "end-no"


def test_an_output_a_bound_step_declares_but_does_not_write_is_reported() -> None:
    pb = playbook(
        {"__a__": var(external=True), "__r__": var(), "__id__": var(), "__x__": var()},
        start("s1"),
        bound(
            "s1", "make_record", {"value": "__a__"}, "__r__",
            to="s2", out_args=("__r__", "__id__"),
        ),
        bound("s2", "needs_text", {"text": "__id__"}, "__x__"),
        end(),
    )
    assert codes(pb) == {("declared_output_not_written", "__id__")}
    # The run accepts it as an input, because no binding writes it.
    assert run(pb, {"__a__": "v", "__id__": "case-1"}).variables["__x__"] == "CASE-1"


def test_supplying_what_a_clean_path_needs_runs_it_to_its_end() -> None:
    pb = _gated()
    for report in analyse(pb):
        assert not report.findings
        hot = report.branches == ("true",)
        result = run(pb, {name: "high" if hot else "low" for name in report.needs})
        assert result.end == report.end
        assert tuple(step.step_id for step in result.steps) == report.steps
