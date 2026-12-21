# nis2_self_assessment — n8n worked example

End-to-end demonstration of the SecOps-NG n8n reference compiler on
the `nis2_self_assessment` CACAO playbook (NIS2 Art. 21(2) whole-
Article operator self-assessment roll-up). It is aimed at an
integrator who already runs n8n and wants to adopt a portable
SecOps-NG playbook without re-platforming: the example shows exactly
which workflow shape the compiler produces, how the CACAO contract
surfaces on each node, and where the integrator owns the seams.

This worked example pins the n8n leg (target 1 of 3) of the
cross-target parity lane for the `nis2_self_assessment` playbook. The
Temporal and LangGraph siblings ship under
`../../temporal/nis2_self_assessment/` and
`../../langgraph/nis2_self_assessment/`; together the three folders
pin the full three-target contract for this playbook.

## Files in this directory

| Path                  | Source compiler | Format            |
|-----------------------|-----------------|-------------------|
| `playbook.cacao.json` | (input mirror)  | CACAO v2 JSON     |
| `workflow.n8n.json`   | `compilers.n8n` | n8n workflow JSON |
| `regenerate.sh`       | (tooling)       | bash script       |
| `README.md`           | —               | This file.        |

The canonical input is the CACAO v2 playbook at
`../../../content/playbooks/nis2_self_assessment/playbook.cacao.json`.
Scenario, regulatory anchors, control / metric / telemetry bindings,
and the operator-supplied bindings are documented in that folder's
`README.md`. This folder holds the emitted artifact, a co-located
byte-identical copy of the CACAO source for easy diff inspection, and
the regeneration script.

## How to import

1. In your own n8n instance, open the workflows list and choose
   **Import from File**.
2. Select `workflow.n8n.json` from this directory.
3. n8n loads six nodes wired into the topology described below. The
   workflow is **inactive** by default — review and bind it to your
   own connectors before activating.

The emitted workflow is a *snapshot of intent*, not a deployable
playbook. Each Code node imports its primitive from
`content.playbooks.nis2_self_assessment.primitives` and binds the
step's envelope to the call; the inputs it reads are the CACAO I/O
contract (`in_args`), which the operator's connectors supply (evidence
store, atom index, freshness thresholds, exception register), and the
attestation sink is connected after the last node.

## How to regenerate

The n8n emitter is deterministic: same input bytes in, same output
bytes out. From the repo root:

    ./examples/n8n/nis2_self_assessment/regenerate.sh

The script mirrors the canonical CACAO source into this folder and
re-emits `workflow.n8n.json` via `tools.compile --target n8n`.
Equivalent direct invocation:

```bash
PYTHONPATH=. python -m tools.compile \
    content/playbooks/nis2_self_assessment/playbook.cacao.json \
    --target n8n \
    --out examples/n8n/nis2_self_assessment/workflow.n8n.json
```

The drift guard in
`tests/examples/n8n/nis2_self_assessment/test_golden.py` fails the
suite if the committed `workflow.n8n.json` diverges from a fresh
regeneration, so the worked example stays honest as the compiler
evolves.

## Topology

The nis2_self_assessment playbook is a linear collect-map-score-attest
chain with no conditional branching at the workflow layer. Six n8n
nodes, one per CACAO step:

1. `nis2_self_assessment_start` (`manualTrigger`) — entry point;
   matches the CACAO `start` step. The workflow-scope variables (the
   window, the trigger, the adapter inputs) are flattened onto it.
2. `collect clause evidence` (`code`) — calls
   `collection.collect_clause_evidence`; emits `__evidence_set__`.
3. `map evidence to clauses` (`code`) — calls
   `mapping.map_evidence_to_clauses`; emits `__clause_mapping__`.
4. `score per-clause coverage` (`code`) — calls
   `scoring.score_clause_coverage`; emits `__clause_scoring__`.
5. `report attestation` (`code`) — calls
   `attestation.compose_attestation`; emits `__attestation__`.
6. `nis2_self_assessment_end` (`noOp`) — end sentinel.

The lossy translations the emitter notes (workflow-scope variables
flattened onto the trigger) are recorded in `meta.secops_ng_notes` so
the integrator sees exactly which seams need attention.

## Mirroring policy

The mapping from CACAO to n8n is the same one the compiler implements
for every worked example in this directory:

| CACAO step type    | n8n node type                        |
|--------------------|--------------------------------------|
| `start`            | `n8n-nodes-base.manualTrigger`       |
| `action` bound through `core_body` | `n8n-nodes-base.code` (calls the primitive) |
| `action` (no commands) | `n8n-nodes-base.set` (CACAO I/O contract as assignments) |
| `if-condition`     | `n8n-nodes-base.if`                  |
| `switch-condition` | `n8n-nodes-base.switch`              |
| `end`              | `n8n-nodes-base.noOp`                |

Node ids preserve the CACAO step id verbatim so the two artifacts can
be cross-referenced by id alone. Node labels mirror the CACAO step
`name`. Sequencing (`on_completion` / `on_success` / `on_failure`)
becomes n8n `connections` edges. This playbook is linear: every step
hands off via `on_completion`, so all node-to-node edges land on the
default n8n `main` output.

## What this example deliberately doesn't do

- It does not fetch its inputs or store its output. The Code nodes
  call the primitives, but the evidence records, atom index,
  thresholds and exceptions come from the integrator's connectors, and
  the attestation goes to the integrator's sink.
- It does not ship operator credentials, secrets, or environment-
  specific endpoints. Secrets stay with the operator.
- It does not encode the operator's freshness thresholds, exceptions
  or the rendering of the attestation for a reader — these are values
  the operator sets when binding the workflow to their environment.

## Status

`stable`. All four action steps compile to Code nodes calling their
primitives, byte-deterministic from the canonical CACAO source; the
golden test also checks each bound step's node calls its primitive.

## Sovereignty note

The artifact emitted here is a description of what the operator's own
n8n instance should do. No telemetry, no execution traces, no
identifying data flows to this repository or to the SecOps-NG project.
n8n is open source (Sustainable Use License) and runs as a Node.js
process: hosting it on EU sovereign infrastructure (Nebul, OVHcloud,
Scaleway, Hetzner) is a deployment choice, not a vendor decision. The
operator runs n8n on infrastructure they control — we ship the
structure, they own the data plane.
