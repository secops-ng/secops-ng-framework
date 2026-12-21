# examples/temporal/nis2_self_assessment

Worked example: the `nis2_self_assessment` CACAO v2 playbook compiled
by the Temporal reference compiler. Operators who already run Temporal
can import `workflow.temporal.py` into their worker module to see the
topology the emitter produces. Each activity body calls its step's
primitive; chaining the activities in the workflow's `run` method,
feeding the adapter inputs (evidence records, atom index, freshness
thresholds, exception register) and connecting the attestation sink is
the operator's job.

This worked example pins the Temporal leg (target 1 of 3) of the
cross-target parity lane for the `nis2_self_assessment` playbook
(NIS2 Art. 21(2) whole-Article self-assessment roll-up), alongside the
n8n and LangGraph siblings under `../../n8n/nis2_self_assessment/` and
`../../langgraph/nis2_self_assessment/`. Together the three folders
pin the full three-target contract for this playbook.

## Source

Canonical CACAO playbook:

    ../../../content/playbooks/nis2_self_assessment/playbook.cacao.json

Scenario, workflow, regulatory anchors, control / metric / telemetry
bindings, and the operator-supplied bindings are documented in that
folder's `README.md`. This folder holds only the emitted artifact, a
co-located copy of the CACAO source, and the regeneration command.

## Layout

| Path                    | Source compiler      | Format                |
|-------------------------|----------------------|-----------------------|
| `playbook.cacao.json`   | (input)              | CACAO v2 JSON         |
| `workflow.temporal.py`  | `compilers.temporal` | Python (`temporalio`) |

## Regeneration

Deterministic emitter; re-running yields byte-identical output. From
the repo root:

    ./examples/temporal/nis2_self_assessment/regenerate.sh

The script mirrors the canonical CACAO source into this folder and
re-emits `workflow.temporal.py` via `tools.compile --target temporal`.

## Status

`stable`. All four activity bodies call their primitive; the workflow's
`run` method stays a stub for the operator to chain them. The artifact
is byte-deterministic from the canonical CACAO source, and the golden
test fails the suite if it drifts.
