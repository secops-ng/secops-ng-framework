"""F-G03-PARITY EXTEND — drift guard for the n8n dora_tpr_management example.

Mirrors the cloud_misconfiguration / backup_recovery n8n example tests:
parses the canonical CACAO playbook, emits the n8n workflow JSON, and
pins the result byte-for-byte against the committed
``examples/n8n/dora_tpr_management/workflow.n8n.json``. Adds a node-id
<-> CACAO step-id parity check, a Set-node-uplift check, and a mirror
check against the canonical CACAO source so the ``regenerate.sh``
contract (mirror + emit) cannot drift unnoticed.

This closes the n8n end of the cross-target parity ring (G-03) for the
``dora_tpr_management`` playbook, alongside the Temporal and LangGraph
siblings under
``tests/examples/{temporal,langgraph}/dora_tpr_management/``.

Regenerate via::

    ./examples/n8n/dora_tpr_management/regenerate.sh
"""
from __future__ import annotations

import json
from pathlib import Path

from compilers._shared.cacao_parser import parse_file
from compilers.n8n.emit import emit
from compilers._shared.cacao_parser import secops_extension

REPO_ROOT = Path(__file__).resolve().parents[4]
SOURCE = REPO_ROOT / "content" / "playbooks" / "dora_tpr_management" / "playbook.cacao.json"
EXAMPLE = REPO_ROOT / "examples" / "n8n" / "dora_tpr_management"
WORKED_EXAMPLE = EXAMPLE / "workflow.n8n.json"
MIRRORED_CACAO = EXAMPLE / "playbook.cacao.json"


def _serialise(payload: dict) -> str:
    return json.dumps(payload, indent=2) + "\n"


# --------------------------------------------------------------------------- #
# Artefact commits + byte-parity drift guard                                  #
# --------------------------------------------------------------------------- #


def test_example_artifacts_are_committed() -> None:
    for path in (WORKED_EXAMPLE, MIRRORED_CACAO):
        assert path.exists(), f"missing example artifact: {path}"
        assert path.stat().st_size > 0, f"empty example artifact: {path}"


def test_worked_example_matches_emitter_output() -> None:
    playbook = parse_file(SOURCE)
    rendered = _serialise(emit(playbook))
    expected = WORKED_EXAMPLE.read_text(encoding="utf-8")
    assert rendered == expected, (
        "examples/n8n/dora_tpr_management/workflow.n8n.json drifted from the "
        "n8n emitter output. Regenerate via "
        "`./examples/n8n/dora_tpr_management/regenerate.sh` and commit the "
        "new bytes."
    )


def test_mirrored_cacao_matches_canonical_source() -> None:
    assert MIRRORED_CACAO.read_bytes() == SOURCE.read_bytes(), (
        "examples/n8n/dora_tpr_management/playbook.cacao.json drifted from "
        "the canonical content/playbooks/dora_tpr_management/playbook.cacao.json. "
        "Regenerate via `./examples/n8n/dora_tpr_management/regenerate.sh`."
    )


def test_emit_is_deterministic() -> None:
    playbook = parse_file(SOURCE)
    first = _serialise(emit(playbook))
    second = _serialise(emit(playbook))
    assert first == second


# --------------------------------------------------------------------------- #
# Node-id <-> CACAO step-id parity                                            #
# --------------------------------------------------------------------------- #


def test_node_ids_mirror_cacao_step_ids() -> None:
    """Every CACAO step id appears once as an n8n node id, and vice versa."""
    playbook_raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    cacao_step_ids = set(playbook_raw["workflow"].keys())

    workflow = json.loads(WORKED_EXAMPLE.read_text(encoding="utf-8"))
    node_ids = {
        node["id"] for node in workflow["nodes"]
        if node["type"] != "n8n-nodes-base.stickyNote"  # the playbook card is not a step
    }

    missing_nodes = cacao_step_ids - node_ids
    assert not missing_nodes, (
        f"CACAO step ids without a matching n8n node id: {sorted(missing_nodes)}"
    )
    extra_nodes = node_ids - cacao_step_ids
    assert not extra_nodes, (
        f"n8n node ids without a matching CACAO step id: {sorted(extra_nodes)}"
    )
    assert len([n for n in workflow["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"]) == len(cacao_step_ids), (
        "duplicate node ids in n8n workflow"
    )


def test_node_labels_mirror_cacao_step_names() -> None:
    """Each n8n node's label is the corresponding CACAO step ``name``."""
    playbook_raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    cacao_names = {
        step_id: step["name"]
        for step_id, step in playbook_raw["workflow"].items()
    }

    workflow = json.loads(WORKED_EXAMPLE.read_text(encoding="utf-8"))
    for node in workflow["nodes"]:
        if node["type"] == "n8n-nodes-base.stickyNote":
            continue  # the playbook card is not a step
        expected = cacao_names[node["id"]]
        assert node["name"] == expected, (
            f"n8n node {node['id']} label {node['name']!r} does not "
            f"match CACAO step name {expected!r}"
        )


def test_worked_example_has_valid_n8n_shape() -> None:
    workflow = json.loads(WORKED_EXAMPLE.read_text(encoding="utf-8"))
    for key in ("name", "nodes", "connections", "active", "settings"):
        assert key in workflow, f"n8n workflow missing required key: {key}"
    assert isinstance(workflow["nodes"], list) and workflow["nodes"], (
        "worked example has no nodes"
    )
    for node in workflow["nodes"]:
        for key in ("id", "name", "type", "typeVersion", "position", "parameters"):
            assert key in node, (
                f"node {node.get('name')!r} missing required n8n field: {key}"
            )
    meta = workflow.get("meta") or {}
    assert "secops_ng" in meta, "meta.secops_ng missing — content metadata dropped"
    assert "secops_ng_notes" in meta, (
        "meta.secops_ng_notes missing — lossy translation log dropped"
    )


# --------------------------------------------------------------------------- #
# Set-node uplift — CACAO I/O contract surfaces on action-without-commands.  #
# --------------------------------------------------------------------------- #


def _action_without_commands_steps() -> dict[str, dict]:
    """Action steps without ``commands`` AND without a CORE primitive binding.

    Steps that carry ``x_secops_ng.core_body`` would compile to an n8n Code
    node rendering the primitive call (CORE-MECH-EMIT-N8N) rather than the
    Set-node uplift, so they are excluded from the Set-node contract checks.

    Since the CORE-WIRE change all five action steps are bound and emit Code
    nodes, so the Set-node checks are vacuous here. They are kept rather than
    deleted: they start asserting the moment a step is unbound again. The
    live check for the bound steps is ``test_core_body_steps_emit_code_nodes``.
    """
    raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    return {
        step_id: step
        for step_id, step in raw["workflow"].items()
        if step.get("type") == "action"
        and all(c.get("type") == "manual" for c in step.get("commands") or ())
        and not (secops_extension(step) or {}).get("core_body")
    }


def _nodes_by_id() -> dict[str, dict]:
    workflow = json.loads(WORKED_EXAMPLE.read_text(encoding="utf-8"))
    return {node["id"]: node for node in workflow["nodes"]}


def test_action_without_commands_steps_emit_set_nodes() -> None:
    """No `noOp` placeholders left for steps that should carry intent."""
    nodes_by_id = _nodes_by_id()
    for step_id in _action_without_commands_steps():
        node = nodes_by_id[step_id]
        assert node["type"] == "n8n-nodes-base.set", (
            f"step {step_id!r} is an action-without-commands and must emit "
            f"an n8n Set node carrying the CACAO contract, "
            f"not {node['type']!r}"
        )


def test_set_nodes_surface_cacao_in_and_out_args() -> None:
    """`in_args` and `out_args` from the CACAO step appear as Set rows."""
    nodes_by_id = _nodes_by_id()
    for step_id, step in _action_without_commands_steps().items():
        node = nodes_by_id[step_id]
        assignments = node["parameters"]["assignments"]["assignments"]
        names = {row["name"] for row in assignments}

        for raw_in in step.get("in_args", []) or []:
            expected = f"in.{raw_in.strip('_')}"
            assert expected in names, (
                f"step {step_id!r}: expected Set assignment {expected!r} "
                f"for CACAO in_arg {raw_in!r}, got {sorted(names)}"
            )

        for raw_out in step.get("out_args", []) or []:
            expected = f"out.{raw_out.strip('_')}"
            assert expected in names, (
                f"step {step_id!r}: expected Set assignment {expected!r} "
                f"for CACAO out_arg {raw_out!r}, got {sorted(names)}"
            )


def test_set_nodes_surface_x_secops_ng_refs() -> None:
    """Every `x_secops_ng.<key>` bundle on the CACAO step appears as a Set row."""
    nodes_by_id = _nodes_by_id()
    for step_id, step in _action_without_commands_steps().items():
        x = secops_extension(step) or {}
        if not x:
            continue
        node = nodes_by_id[step_id]
        assignments = node["parameters"]["assignments"]["assignments"]
        names = {row["name"] for row in assignments}
        for key, value in x.items():
            if not value:
                continue
            expected = f"x_secops_ng.{key}"
            assert expected in names, (
                f"step {step_id!r}: x_secops_ng.{key} dropped from Set node; "
                f"present assignments: {sorted(names)}"
            )


def test_only_end_step_emits_noop() -> None:
    """Post Set-node uplift, the only `noOp` left is the end sentinel."""
    raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    workflow = json.loads(WORKED_EXAMPLE.read_text(encoding="utf-8"))
    for node in workflow["nodes"]:
        if node["type"] != "n8n-nodes-base.noOp":
            continue
        step_type = raw["workflow"][node["id"]]["type"]
        assert step_type == "end", (
            f"node {node['id']!r} is a noOp but its CACAO step type is "
            f"{step_type!r}; only `end` steps may emit noOp post-uplift"
        )


def test_core_body_steps_emit_code_nodes() -> None:
    """Every bound step compiles to an n8n Code node that imports its
    primitive and binds the declared ``out`` variable to the call.

    Catches an emitter regression (a Set node, or a Code node that imports
    the primitive without calling it), which byte-parity alone misses once a
    careless regenerate bakes it into the golden. The count is asserted so a
    broken selector cannot pass vacuously.
    """
    raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    steps = raw["workflow"]
    nodes_by_id = _nodes_by_id()
    bound = {sid: s for sid, s in steps.items() if (secops_extension(s) or {}).get("core_body")}
    assert len(bound) == 5, f"expected all five action steps bound, found {len(bound)}"
    for step_id, step in bound.items():
        node = nodes_by_id[step_id]
        assert node["type"] == "n8n-nodes-base.code", f"{step_id}: {node['type']}"
        body = node["parameters"].get("pythonCode", "")
        core = secops_extension(step)["core_body"]
        module, _, fn = core["primitive"].rpartition(".")
        assert f"from {module} import {fn}" in body, f"{step_id}: primitive not imported"
        assert f"{core['out']} = {fn}(" in body, f"{step_id}: call not bound"


def test_exit_assessment_runs_every_cycle() -> None:
    """The topology stays linear: the exit assessment is on the only path, so
    every cycle attests exit readiness, whether or not an exit is invoked."""
    steps = json.loads(SOURCE.read_text(encoding="utf-8"))["workflow"]
    assert not [s for s in steps.values() if s.get("type") == "if-condition"]
    names = {s.get("name"): s for s in steps.values()}
    assert steps[names["periodic review"]["on_completion"]] is names["exit assessment"]
    assert steps[names["exit assessment"]["on_completion"]]["type"] == "end"
