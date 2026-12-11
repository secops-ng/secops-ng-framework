# examples/n8n/dora_tpr_management

Worked example: the `playbook.dora_tpr_management@v1` CACAO v2
playbook compiled by the n8n reference compiler. Operators can import
`workflow.n8n.json` directly into an n8n instance to see the topology
the emitter produces. Each of the five action steps is a Code node that
calls its primitive; feeding the adapter inputs (function register,
provider profile, contract clauses, review inputs, exit strategy) and
connecting the register and exit-attestation sinks is the operator's
job.

## Source

Canonical CACAO playbook:

    ../../../content/playbooks/dora_tpr_management/playbook.cacao.json

Scenario, workflow, regulatory anchors (DORA Art. 28 / 30), and
OSCAL / D3FEND control bindings are documented in that folder's
`mappings.yaml`. This folder holds the emitted artifact, a co-located
byte-identical copy of the CACAO source for easy diff inspection, and
the regeneration script.

## Layout

| Path                  | Source compiler | Format            |
|-----------------------|-----------------|-------------------|
| `playbook.cacao.json` | (input mirror)  | CACAO v2 JSON     |
| `workflow.n8n.json`   | `compilers.n8n` | n8n workflow JSON |
| `regenerate.sh`       | (tooling)       | bash script       |

## How to import

1. In your own n8n instance, open the workflows list and choose
   **Import from File**.
2. Select `workflow.n8n.json` from this directory.
3. n8n loads the nodes wired into the topology described in the
   canonical playbook. The workflow is **inactive** by default —
   review and bind it to your own connectors before activating.

The emitted workflow is a *snapshot of intent*, not a deployable
playbook. Each Code node imports its primitive from
`content.playbooks.dora_tpr_management.primitives` and binds the step's
envelope to the call; the inputs it reads are the CACAO I/O contract
(`in_args`), which the operator's connectors supply.

## Regeneration

The n8n emitter is deterministic: same input bytes in, same output
bytes out. From the repo root:

    ./examples/n8n/dora_tpr_management/regenerate.sh

The script mirrors the canonical CACAO source into this folder and
re-emits `workflow.n8n.json` via `tools.compile --target n8n`.
Equivalent direct invocation:

    PYTHONPATH=. python -m tools.compile \
        content/playbooks/dora_tpr_management/playbook.cacao.json \
        --target n8n \
        --out examples/n8n/dora_tpr_management/workflow.n8n.json

The canonical playbook under
`content/playbooks/dora_tpr_management/playbook.cacao.json` is the
single source. The drift guard between the committed worked example
and the emitter output is pinned by the dora_tpr_management example
test suite under `tests/examples/dora_tpr_management/`.

## Sovereignty note

The artifact emitted here is a description of what the operator's own
n8n instance should do. No telemetry, no execution traces, no
identifying data flows to this repository or to the SecOps-NG project.
n8n is open source (Sustainable Use License) and runs as a Node.js
process: hosting it on EU sovereign infrastructure (Nebul, OVHcloud,
Scaleway, Hetzner) is a deployment choice, not a vendor decision. The
operator runs n8n on infrastructure they control — we ship the
structure, they own the data plane.
