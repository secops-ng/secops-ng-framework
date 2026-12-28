# How a CORE binding executes

A step's `core_body` declares three things: the primitive it runs, the
expressions passed to it, and the playbook variable that receives the
result.

```json
"core_body": {
  "primitive": "content.playbooks.alert_triage.primitives.prioritisation.prioritise",
  "in": {
    "detection_class": "__detection_class__",
    "context": "__asset_context__"
  },
  "out": "__priority_verdict__"
}
```

The three reference emitters render that declaration as text in their
output. This page says what the text means when a playbook runs. The
rules are implemented once, in
[`compilers/_shared/reference_run.py`](../../compilers/_shared/reference_run.py),
which the test suite uses to run playbooks from start to end.

The reference interpreter is not a runtime. It calls no orchestrator and
performs no step an operator owns. It exists so that a compile target has
something to be checked against.

## The rules

### Inputs

A run starts with the values the caller supplies. A caller may supply any
declared variable that no bound step writes:

- variables declared `external: true`;
- the outputs a step declares in `out_args` that its binding does not
  write. For a step with no binding, that is all of them: the operator
  performs the step and provides what it produces.

Supplying an undeclared variable, or one that a bound step writes, is
refused. A variable declared with a `value` starts with that value.

### Reading

| Expression | Meaning |
|---|---|
| `__name__` | The value of the variable. |
| `__name__.field` | The value, then `field` as an attribute, or as a key if the value is a mapping. Segments chain. |
| `'text'`, `3`, `True` | A literal, passed as written. |

Anything else is not a binding expression and stops the run.

### Seam extraction

Some variables are a single field of another variable's value. The
playbook says so in the variable's description, in the house wording:

> Extracted at the compile target's adapter seam from
> `__priority_verdict__.priority`.

Such a variable is derived from its source the first time it is read. The
description must name the field. A description that names only the source
variable cannot be extracted.

### Writing

A bound step's result is stored under its `out` variable, as the object
the primitive returned.

### Absent values

A variable that a bound step writes reads as `None` until that step has
run. This is what lets a step after a branch receive the results of the
branches that did not run, as `record lifecycle evidence` in
`cryptographic_controls` and `close and archive` in
`dora_major_incident_reporting` do. The parameter that receives the value
must accept `None`.

Writing a variable after it has already been read as absent stops the
run. That covers a step placed before the step that feeds it, and a
binding that reads its own `out` variable.

### Routing

- An `if-condition` reads one variable, which must hold a `bool`. `True`
  takes `on_true`, `False` takes `on_false`. A string such as `"true"` is
  refused.
- A `switch-condition` reads one variable, whose value must be one of the
  case labels. An enum is read by its value. A value with no case takes
  the `default` case when one is declared, and otherwise stops the run.
- A `parallel` step runs its branches one after another in the order
  listed, then continues at its `on_completion`. A branch ends at a step
  that names no next step.

### Steps with no binding

An action step with no `core_body` runs nothing here. Its declared
outputs are inputs to the run.

### Failure

A primitive that raises takes the step's `on_failure` transition when the
step declares one. Otherwise the run stops at that step and reports the
error.

### Stops

A run that cannot continue stops at the step and reports a code:

| Code | Cause |
|---|---|
| `unset_variable` | A read of a variable that has no value and no way to get one. |
| `seam_source_without_field` | A seam description that names no field. |
| `circular_seam_source` | Seam descriptions that lead back to the variable being read. |
| `missing_field` | A dotted read or a seam extraction of a field the value does not have. |
| `unsupported_expression` | An `in` expression that is neither a read nor a literal. |
| `primitive_raised` | The primitive raised and the step declares no `on_failure`. |
| `written_after_read` | A variable written after it was read as absent. |
| `non_boolean_condition` | An `if-condition` variable that does not hold a `bool`. |
| `unmatched_switch_value` | A `switch-condition` value with no case and no default. |
| `no_transition` | A step outside a parallel branch that names no next step. |
| `revisited_step` | The walk reached a step twice. |
| `dangling_transition` | A transition that names a step the workflow does not have. |
| `unsupported_step_type` | A `while-condition` step. |

## Two ways to use it

```python
from compilers._shared.cacao_parser import parse_file
from compilers._shared.reference_run import analyse, run

playbook = parse_file("content/playbooks/alert_triage.cacao.yaml")

# Walk every path without values: what each needs, and what it cannot get.
for report in analyse(playbook):
    print(report.branches, sorted(report.needs), report.findings)

# Run one path with values and the real primitives.
result = run(playbook, inputs)
print(result.completed, result.step_names(), result.stop)
```

`analyse` needs no fixtures, so it runs over the whole catalogue in
`tests/content/test_reference_runs.py`. Its findings are reads the
playbook does not account for:

| Code | Meaning |
|---|---|
| `never_produced` | Read, but not external, written or declared as an output by no step on the path, and described with no seam source. |
| `declared_output_not_written` | An earlier bound step declares it in `out_args`, but that step's binding writes another variable and the description names no seam source. |
| `seam_source_without_field` | The description names a source and no field. |
| `read_before_written` | Read before the bound step that writes it, or by that step itself. |
| `absent_value_not_accepted` | Written on a branch that does not run on this path, and read by a parameter that does not accept `None`, by a dotted read, or by a routing step. |

`run` needs inputs for one playbook at a time. A playbook is covered once
the tests run it to each of its end steps.

## What is not defined here

- Where an operator's inputs come from, and what carries out a directive
  a response step returns.
- `while-condition` steps. No canonical playbook uses one.
- Concurrency. Branches of a `parallel` step run in sequence here.
- How each compile target marshals values to and from its own state. A
  target is correct when a run on it visits the same steps and leaves the
  same variables as the reference does.
