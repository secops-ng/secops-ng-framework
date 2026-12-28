"""Reference interpreter for CORE primitive bindings.

A step's ``core_body`` declares the primitive it runs, the expressions it
passes and the playbook variable that receives the result. The three
reference emitters render that declaration as text. None of them says how
a ``__variable__`` is read or written while a playbook runs, so the same
binding could be given different meanings by different integrators.

This module is the one place those rules are written as code. It walks a
parsed playbook from its start step against a variable store and executes
each bound step by calling its primitive. It is target-neutral: it imports
no orchestrator, and it is not a runtime. Its job is to define what a
compiled playbook must do, so that a compile target can be checked against
it, and to let the test suite run a playbook from start to end.

The rules are documented for readers in ``docs/compilers/core-binding-execution.md``.
In short:

* **Inputs.** The caller supplies values for variables no bound step
  writes: ``external`` variables, and the outputs a step declares that its
  binding does not write (all of them, for a step with no binding).
  Supplying an undeclared variable, or one a bound step writes, is a
  caller error.
* **Reading.** ``__name__`` reads the store. ``__name__.a.b`` reads the
  store, then each segment as an attribute, or as a key when the value is
  a mapping.
* **Seam extraction.** A variable that has no value, and whose description
  names its source in the house wording ("extracted at the compile target's
  adapter seam from ``__source__.field``"), is derived from that source
  when it is first read.
* **Writing.** A bound step's result is stored under its ``out`` variable.
* **Absent values.** A variable that a bound step writes reads as ``None``
  until that step has run, so a step after a branch can take the results
  of the branches that did not run. Writing a variable after it has been
  read as absent stops the run.
* **Routing.** An ``if-condition`` reads one variable that must hold a
  ``bool``. A ``switch-condition`` reads one variable whose value must be a
  case label. A ``parallel`` step runs its branches in the order listed.
* **Stopping.** Anything else stops the run at the step, with a code.

Two entry points:

``run(playbook, inputs)``
    Execute the playbook with real values and real primitives.

``analyse(playbook)``
    Walk every start-to-end path without values and report, per path, the
    inputs it needs and every read that nothing on the path can satisfy.
    This needs no fixtures, so it covers the whole catalogue.
"""
from __future__ import annotations

import ast
import enum
import importlib
import inspect
import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

from compilers._shared.cacao_parser.ast import Playbook, StepType, WorkflowStep

__all__ = [
    "InputError",
    "PathFinding",
    "PathReport",
    "RunResult",
    "Stop",
    "StepRecord",
    "analyse",
    "run",
    "seam_source",
]

# A binding expression that reads a variable: ``__name__`` or
# ``__name__.field.field``.
_READ_RE = re.compile(r"^(__[a-z0-9_]+__)((?:\.[A-Za-z_][A-Za-z0-9_]*)*)$")

# The house wording for a value lifted out of another variable:
# "Extracted at the compile target's adapter seam from __source__.field".
# Some descriptions shorten it to "extracted from __source__.field". The
# source group must match ``tools.lint_core_body.SEAM_SOURCE_RE``; a test
# holds the two together.
_SEAM_RE = re.compile(
    r"(?:adapter\s+seam|[Ee]xtracted)\s+from\s+(__[a-z0-9_]+__)((?:\.[a-z0-9_]+)*)"
)

# A step may be visited once. The catalogue has no loops; this turns an
# accidental cycle into a named stop instead of a hang.
_MAX_STEPS = 500


class InputError(ValueError):
    """The caller supplied inputs the playbook does not accept."""


@dataclass(frozen=True)
class Stop:
    """Why and where a run stopped before reaching an end step."""

    step_id: str
    step_name: str
    code: str
    message: str


@dataclass(frozen=True)
class StepRecord:
    """One visited step.

    ``kind`` is ``primitive`` for a bound step that ran, ``operator`` for
    an action step with no binding, ``route`` for a condition or parallel
    step, and ``start`` / ``end``. ``took`` is the branch a routing step
    chose. ``wrote`` is the variable a primitive's result was stored in.
    """

    step_id: str
    name: str
    kind: str
    wrote: str | None = None
    took: str | None = None


@dataclass(frozen=True)
class RunResult:
    stable_id: str
    steps: tuple[StepRecord, ...]
    variables: Mapping[str, Any]
    end: str | None
    stop: Stop | None

    @property
    def completed(self) -> bool:
        return self.stop is None and self.end is not None

    def step_names(self) -> tuple[str, ...]:
        return tuple(s.name for s in self.steps)


@dataclass(frozen=True)
class PathFinding:
    """A read that nothing on a path can satisfy."""

    step_id: str
    step_name: str
    code: str
    variable: str
    message: str


@dataclass(frozen=True)
class PathReport:
    """One start-to-end path, walked without values.

    ``needs`` is what a caller must supply to walk it: the external
    variables, and the outputs of steps with no binding, that a bound step
    or a routing step reads. ``findings`` are reads the playbook does not
    account for; :func:`analyse` documents the codes.
    """

    steps: tuple[str, ...]
    branches: tuple[str, ...]
    end: str | None
    needs: frozenset[str]
    findings: tuple[PathFinding, ...] = ()


def seam_source(description: str | None) -> tuple[str, tuple[str, ...]] | None:
    """Return ``(source variable, field path)`` named by a description.

    ``None`` when the description names no seam source. The field path is
    empty when the description names a source but no field.
    """
    match = _SEAM_RE.search(" ".join((description or "").split()))
    if match is None:
        return None
    fields = tuple(part for part in match.group(2).split(".") if part)
    return match.group(1), fields


# --------------------------------------------------------------------------- #
# Shared helpers                                                              #
# --------------------------------------------------------------------------- #


class _Halt(Exception):  # noqa: N818 - control flow, not an error type
    """Internal: unwind to the run loop with a stop code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _bound_outputs(playbook: Playbook) -> dict[str, str]:
    """Map each variable a bound step writes to that step's id."""
    out: dict[str, str] = {}
    for step in playbook.workflow.values():
        body = step.x_secops_ng.core_body
        if body is not None and body.out:
            out[body.out] = step.step_id
    return out


def _routing_variable(step: WorkflowStep) -> str:
    key = "switch" if step.type is StepType.SWITCH_CONDITION else "condition"
    return str(step.extra.get(key) or "").strip()


def _step_field(value: Any, name: str) -> Any:
    """Read one dotted segment: an attribute, or a key of a mapping."""
    if isinstance(value, Mapping):
        if name in value:
            return value[name]
        raise _Halt("missing_field", f"mapping has no key {name!r}")
    if hasattr(value, name):
        return getattr(value, name)
    raise _Halt(
        "missing_field", f"{type(value).__name__} value has no field {name!r}"
    )


# --------------------------------------------------------------------------- #
# run                                                                         #
# --------------------------------------------------------------------------- #


class _Run:
    def __init__(self, playbook: Playbook, inputs: Mapping[str, Any]) -> None:
        self.playbook = playbook
        self.store: dict[str, Any] = {}
        self.records: list[StepRecord] = []
        self.visited: set[str] = set()
        self.current: WorkflowStep = playbook.start_step()
        self.absent_reads: set[str] = set()
        declared = playbook.playbook_variables
        written = self.bound_outputs = _bound_outputs(playbook)
        for name in inputs:
            if name not in declared:
                raise InputError(f"{name} is not a declared playbook variable")
            if name in written:
                raise InputError(
                    f"{name} is written by a bound step and cannot be supplied"
                )
        for name, variable in declared.items():
            if variable.value is not None:
                self.store[name] = variable.value
        self.store.update(inputs)

    # -- reading ----------------------------------------------------------- #

    def read(self, name: str, *, _chain: tuple[str, ...] = ()) -> Any:
        if name in self.store:
            return self.store[name]
        variable = self.playbook.playbook_variables.get(name)
        if variable is None:
            raise _Halt("unset_variable", f"{name} is not declared")
        source = seam_source(variable.description)
        if source is None:
            if name in self.bound_outputs:
                # Written by a bound step that has not run: absent.
                self.absent_reads.add(name)
                return None
            raise _Halt(
                "unset_variable",
                f"{name} has no value: no bound step writes it, it was not "
                "supplied, and its description names no seam source",
            )
        source_name, fields = source
        if not fields:
            raise _Halt(
                "seam_source_without_field",
                f"{name} is described as extracted from {source_name}, but "
                "the description names no field to extract",
            )
        if source_name in _chain or source_name == name:
            raise _Halt("circular_seam_source", f"{name} depends on itself")
        value = self.read(source_name, _chain=(*_chain, name))
        try:
            for part in fields:
                value = _step_field(value, part)
        except _Halt as halt:
            raise _Halt(
                halt.code,
                f"{name} is extracted from {source_name}.{'.'.join(fields)}: "
                f"{halt.message}",
            ) from None
        self.store[name] = value
        return value

    def evaluate(self, expression: str) -> Any:
        text = str(expression).strip()
        match = _READ_RE.match(text)
        if match is not None:
            value = self.read(match.group(1))
            for part in (p for p in match.group(2).split(".") if p):
                try:
                    value = _step_field(value, part)
                except _Halt as halt:
                    raise _Halt(halt.code, f"{text}: {halt.message}") from None
            return value
        try:
            return ast.literal_eval(text)
        except (ValueError, SyntaxError):
            raise _Halt(
                "unsupported_expression",
                f"{text!r} is neither a variable read nor a literal",
            ) from None

    # -- stepping ---------------------------------------------------------- #

    def record(self, step: WorkflowStep, kind: str, **kw: Any) -> None:
        self.records.append(StepRecord(step.step_id, step.name, kind, **kw))

    def action(self, step: WorkflowStep) -> str | None:
        body = step.x_secops_ng.core_body
        if body is None:
            self.record(step, "operator")
            return step.on_completion
        kwargs = {name: self.evaluate(expr) for name, expr in body.in_.items()}
        primitive = getattr(importlib.import_module(body.module), body.callable_name)
        try:
            result = primitive(**kwargs)
        except Exception as exc:  # noqa: BLE001 - every primitive failure is a stop
            if step.on_failure is not None:
                self.record(step, "primitive", took="on_failure")
                return step.on_failure
            raise _Halt(
                "primitive_raised", f"{body.primitive}: {type(exc).__name__}: {exc}"
            ) from exc
        if body.out in self.absent_reads:
            raise _Halt(
                "written_after_read",
                f"{body.out} was read as absent before this step wrote it",
            )
        self.store[body.out] = result
        self.record(step, "primitive", wrote=body.out)
        return step.on_completion

    def condition(self, step: WorkflowStep) -> str | None:
        name = _routing_variable(step)
        value = self.evaluate(name)
        if not isinstance(value, bool):
            raise _Halt(
                "non_boolean_condition",
                f"{name} holds {type(value).__name__}, and a condition "
                "routes on a bool",
            )
        self.record(step, "route", took="true" if value else "false")
        return step.on_success if value else step.on_failure

    def switch(self, step: WorkflowStep) -> str | None:
        name = _routing_variable(step)
        value = self.evaluate(name)
        if isinstance(value, enum.Enum):
            value = value.value
        cases = step.extra.get("cases") or {}
        if not isinstance(value, str) or value not in cases:
            if "default" in cases:
                self.record(step, "route", took="default")
                return cases["default"]
            raise _Halt(
                "unmatched_switch_value",
                f"{name} holds {value!r}, which is not one of the cases "
                f"{sorted(cases)}",
            )
        self.record(step, "route", took=value)
        return cases[value]

    def walk(self, step_id: str | None, *, in_branch: bool = False) -> str | None:
        """Walk from ``step_id``. Return the end step reached, if any."""
        while step_id is not None:
            step = self.playbook.workflow.get(step_id)
            if step is None:
                raise _Halt("dangling_transition", f"no step {step_id}")
            self.current = step
            if step_id in self.visited or len(self.visited) >= _MAX_STEPS:
                raise _Halt("revisited_step", "the walk reached this step twice")
            self.visited.add(step_id)
            if step.type is StepType.END:
                self.record(step, "end")
                return step_id
            if step.type is StepType.START:
                self.record(step, "start")
                step_id = step.on_completion
            elif step.type in (StepType.ACTION, StepType.PLAYBOOK_ACTION):
                step_id = self.action(step)
            elif step.type is StepType.IF_CONDITION:
                step_id = self.condition(step)
            elif step.type is StepType.SWITCH_CONDITION:
                step_id = self.switch(step)
            elif step.type is StepType.PARALLEL:
                self.record(step, "route", took="parallel")
                for branch in step.next_steps:
                    ended = self.walk(branch, in_branch=True)
                    if ended is not None:
                        return ended
                    self.current = step
                step_id = step.on_completion
            else:
                raise _Halt(
                    "unsupported_step_type",
                    f"the reference interpreter does not run {step.type.value} steps",
                )
            if step_id is None and not in_branch:
                raise _Halt(
                    "no_transition",
                    "the step names no next step and is not an end step",
                )
        return None


def run(playbook: Playbook, inputs: Mapping[str, Any] | None = None) -> RunResult:
    """Execute ``playbook`` from its start step with ``inputs``.

    Raises :class:`InputError` when ``inputs`` names a variable the
    playbook does not declare or one that a bound step writes. Every other
    failure is reported in the result's ``stop``.

    Primitive modules are imported by their dotted path, so the repository
    root must be importable.
    """
    state = _Run(playbook, dict(inputs or {}))
    end: str | None = None
    stop: Stop | None = None
    try:
        end = state.walk(playbook.workflow_start)
    except _Halt as halt:
        step = state.current
        stop = Stop(step.step_id, step.name, halt.code, halt.message)
    return RunResult(
        stable_id=playbook.x_secops_ng.stable_id,
        steps=tuple(state.records),
        variables=MappingProxyType(dict(state.store)),
        end=end,
        stop=stop,
    )


# --------------------------------------------------------------------------- #
# analyse                                                                     #
# --------------------------------------------------------------------------- #


@dataclass
class _Path:
    steps: list[str] = field(default_factory=list)
    branches: list[str] = field(default_factory=list)
    written: set[str] = field(default_factory=set)
    operator_outputs: set[str] = field(default_factory=set)
    declared_only: dict[str, str] = field(default_factory=dict)
    needs: set[str] = field(default_factory=set)
    findings: list[PathFinding] = field(default_factory=list)
    # (step id, variable, whether the reader accepts None): reads of a
    # bound step's output before that step ran, judged once the path is
    # complete and it is known whether the writer runs later on it.
    absent_reads: list[tuple[str, str, bool]] = field(default_factory=list)
    end: str | None = None

    def fork(self) -> _Path:
        return _Path(
            list(self.steps),
            list(self.branches),
            set(self.written),
            set(self.operator_outputs),
            dict(self.declared_only),
            set(self.needs),
            list(self.findings),
            list(self.absent_reads),
            self.end,
        )


class _Analysis:
    def __init__(self, playbook: Playbook) -> None:
        self.playbook = playbook
        self.bound_outputs = _bound_outputs(playbook)

    def _finding(
        self, path: _Path, step: WorkflowStep, code: str, name: str, message: str
    ) -> None:
        path.findings.append(PathFinding(step.step_id, step.name, code, name, message))

    def _need(
        self,
        path: _Path,
        step: WorkflowStep,
        name: str,
        *,
        accepts_absent: bool,
        seen: tuple[str, ...] = (),
    ) -> None:
        if name in path.written:
            return
        variable = self.playbook.playbook_variables.get(name)
        if variable is None:
            self._finding(path, step, "undeclared_variable", name, f"{name} is not declared")
            return
        if variable.value is not None:
            return
        if name in self.bound_outputs:
            path.absent_reads.append((step.step_id, name, accepts_absent))
            return
        if variable.external or name in path.operator_outputs:
            path.needs.add(name)
            return
        source = seam_source(variable.description)
        if source is not None:
            source_name, fields = source
            if not fields:
                self._finding(
                    path, step, "seam_source_without_field", name,
                    f"{name} is described as extracted from {source_name}, "
                    "but the description names no field to extract",
                )
            elif source_name in seen or source_name == name:
                self._finding(
                    path, step, "circular_seam_source", name, f"{name} depends on itself"
                )
            else:
                # Extraction reads a field of the source, so the source
                # cannot be absent.
                self._need(
                    path, step, source_name, accepts_absent=False, seen=(*seen, name)
                )
            return
        if name in path.declared_only:
            self._finding(
                path, step, "declared_output_not_written", name,
                f"'{path.declared_only[name]}' declares {name} as an output, "
                "but its binding writes another variable and the description "
                "of this one names no seam source",
            )
            return
        self._finding(
            path, step, "never_produced", name,
            f"{name} is read here, but it is not external, no step on this "
            "path writes it or declares it as an output, and its description "
            "names no seam source",
        )

    def _reads(self, step: WorkflowStep) -> Iterator[tuple[str, bool]]:
        """Yield ``(variable, reader accepts None)`` for each read of a step."""
        body = step.x_secops_ng.core_body
        if body is not None:
            for parameter, expression in body.in_.items():
                match = _READ_RE.match(str(expression).strip())
                if match is None:
                    continue
                dotted = bool(match.group(2))
                yield match.group(1), (
                    not dotted and _accepts_none(body.module, body.callable_name, parameter)
                )
        elif step.type in (StepType.IF_CONDITION, StepType.SWITCH_CONDITION):
            match = _READ_RE.match(_routing_variable(step))
            if match is not None:
                yield match.group(1), False

    def walk(self, step_id: str | None, path: _Path, *, in_branch: bool = False) -> list[_Path]:
        """Return every continuation of ``path`` from ``step_id``.

        A continuation whose ``end`` is ``None`` ran off a parallel branch
        and resumes at the parallel step's ``on_completion``.
        """
        while step_id is not None:
            step = self.playbook.workflow.get(step_id)
            if step is None or step_id in path.steps:
                code = "dangling_transition" if step is None else "revisited_step"
                last = self.playbook.workflow[path.steps[-1]]
                self._finding(path, last, code, "", f"at {step_id}")
                return [path]
            path.steps.append(step_id)
            for name, accepts_absent in self._reads(step):
                self._need(path, step, name, accepts_absent=accepts_absent)
            if step.type is StepType.END:
                path.end = step_id
                return [path]
            body = step.x_secops_ng.core_body
            if step.type in (StepType.ACTION, StepType.PLAYBOOK_ACTION):
                if body is not None:
                    path.written.add(body.out)
                    for name in step.out_args:
                        if name != body.out:
                            path.declared_only.setdefault(name, step.name)
                else:
                    path.operator_outputs.update(step.out_args)
                step_id = step.on_completion
            elif step.type is StepType.START:
                step_id = step.on_completion
            elif step.type is StepType.IF_CONDITION:
                return self._fork(
                    path, (("true", step.on_success), ("false", step.on_failure)), in_branch
                )
            elif step.type is StepType.SWITCH_CONDITION:
                cases = step.extra.get("cases") or {}
                return self._fork(path, tuple(cases.items()), in_branch)
            elif step.type is StepType.PARALLEL:
                paths = [path]
                for branch in step.next_steps:
                    paths = [
                        out
                        for current in paths
                        for out in (
                            [current]
                            if current.end is not None
                            else self.walk(branch, current, in_branch=True)
                        )
                    ]
                finished = [p for p in paths if p.end is not None]
                resumed = [
                    out
                    for p in paths
                    if p.end is None
                    for out in self.walk(step.on_completion, p, in_branch=in_branch)
                ]
                return finished + resumed
            else:
                self._finding(
                    path, step, "unsupported_step_type", "",
                    f"{step.type.value} steps are not analysed",
                )
                return [path]
        if not in_branch:
            last = self.playbook.workflow[path.steps[-1]]
            self._finding(
                path, last, "no_transition", "",
                "the step names no next step and is not an end step",
            )
        return [path]

    def _fork(
        self, path: _Path, branches: tuple[tuple[str, str | None], ...], in_branch: bool
    ) -> list[_Path]:
        out: list[_Path] = []
        for label, target in branches:
            forked = path.fork()
            forked.branches.append(label)
            out.extend(self.walk(target, forked, in_branch=in_branch))
        return out

    def settle(self, path: _Path) -> None:
        """Judge the absent reads now that the whole path is known."""
        for step_id, name, accepts_absent in path.absent_reads:
            step = self.playbook.workflow[step_id]
            writer = self.playbook.workflow[self.bound_outputs[name]]
            if writer.step_id in path.steps:
                where = (
                    "this same step"
                    if writer.step_id == step_id
                    else f"'{writer.name}', which runs later on this path"
                )
                self._finding(
                    path, step, "read_before_written", name,
                    f"{name} is read here and written by {where}",
                )
            elif not accepts_absent:
                self._finding(
                    path, step, "absent_value_not_accepted", name,
                    f"{name} is written by '{writer.name}', which does not "
                    "run on this path, and the reader does not accept an "
                    "absent value",
                )


def _accepts_none(module: str, callable_name: str, parameter: str) -> bool:
    """True when the primitive's parameter is annotated or defaulted to None."""
    try:
        target = getattr(importlib.import_module(module), callable_name)
        declared = inspect.signature(target).parameters[parameter]
    except Exception:  # noqa: BLE001 - an unresolvable binding is the linter's finding
        return False
    if declared.default is None:
        return True
    annotation = declared.annotation
    text = annotation if isinstance(annotation, str) else repr(annotation)
    return bool(re.search(r"\bNone\b|\bOptional\b", text))


def analyse(playbook: Playbook) -> tuple[PathReport, ...]:
    """Walk every start-to-end path of ``playbook`` without values.

    Each ``if-condition`` contributes two paths and each ``switch-condition``
    one per case label. A ``parallel`` step's branches are walked in the
    order listed, as :func:`run` executes them.

    Finding codes:

    ``never_produced``
        Read by a binding or a routing step, not external, written or
        declared as an output by no step on the path, and described with no
        seam source.
    ``declared_output_not_written``
        An earlier bound step declares the variable in ``out_args``, but
        its binding writes a different variable and the description names
        no seam source to extract it from.
    ``seam_source_without_field``
        The description names a source variable and no field.
    ``read_before_written``
        Read by a step that runs before the bound step that writes it, or
        by that step itself.
    ``absent_value_not_accepted``
        Written by a bound step that does not run on this path, and read
        by a parameter that does not accept ``None``, by a dotted read, or
        by a routing step.
    ``undeclared_variable``, ``circular_seam_source``, ``no_transition``,
    ``dangling_transition``, ``revisited_step``, ``unsupported_step_type``
        Structural problems, named for what they are.

    Signatures are read from the primitives, so the repository root must
    be importable.
    """
    analysis = _Analysis(playbook)
    paths = analysis.walk(playbook.workflow_start, _Path())
    for path in paths:
        analysis.settle(path)
    return tuple(
        PathReport(
            steps=tuple(p.steps),
            branches=tuple(p.branches),
            end=p.end,
            needs=frozenset(p.needs),
            findings=tuple(p.findings),
        )
        for p in paths
    )
