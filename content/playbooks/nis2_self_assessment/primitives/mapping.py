"""Evidence-to-clause mapping for the nis2_self_assessment playbook.

Backs the ``map evidence to clauses`` step: each collected record is bound
to the Art. 21(2) points its producing playbook discharges, read from the
corpus's NIS2 mapping atoms.

* **The atom index is the join.** Each atom of ``content/mappings/nis2/``
  names its article and the playbooks it anchors against; a record binds
  to every point whose atoms list its producing playbook, and the atoms
  that bound it are kept. A point can have more than one atom (21(2)(e)
  has three). Atoms outside Art. 21(2) (Art. 20, Art. 23, the incident
  handling rulebooks) are ignored.
* **The index covers the playbook's own atoms or is refused.** Each of
  ``nis2:art-21-2-a`` to ``-j`` must be in it and cite its own point, so a
  truncated index cannot leave a point that nothing could bind to.
* **Every point is enumerated**, with or without evidence, so scoring sees
  an empty point rather than a missing one.
* **Unbound evidence is kept.** A record whose playbook no Art. 21(2) atom
  names is listed as unbound, not dropped.
* **The index comes from the corpus.** :func:`atom_index_from_mappings`
  builds it from the parsed ``content/mappings/nis2/*.yaml`` documents, so
  the operator's adapter supplies the corpus as it stands rather than the
  playbook freezing a copy that drifts from it.
* **The overlay rides along.** Where the operator supplies a producing
  playbook's content-model refs (control, telemetry, metric), each of its
  records carries them; a record whose playbook has none carries ``None``.

The identifier is a digest of the evidence set and the mapping.
"""

from __future__ import annotations

import re

from ._common import (
    CLAUSE_ATOMS,
    CLAUSES,
    canonical,
    digest,
    exact_keys,
    items,
    playbook,
    pointer,
    step_output,
)

__all__ = [
    "OVERLAY_KEYS",
    "InvalidClauseMappingError",
    "atom_index_from_mappings",
    "map_evidence_to_clauses",
]

OVERLAY_KEYS: tuple[str, ...] = ("control_refs", "telemetry_refs", "metric_refs")
_POINT = re.compile(r"^21\(2\)\(([a-j])\)$")
_SET_KEYS = {"evidence_set_id", "clause_atoms", "records"}


class InvalidClauseMappingError(ValueError):
    """Inputs are malformed, or the index lacks one of the playbook's atoms."""


def _overlays(value: object, err: type[ValueError]) -> dict:
    if not isinstance(value, dict):
        raise err("playbook_overlays must be an object keyed by playbook stable id")
    out = {}
    for pb, overlay in value.items():
        playbook(pb, "playbook_overlays key", err)
        exact_keys(overlay, set(OVERLAY_KEYS), f"playbook_overlays[{pb}]", err)
        out[pb] = {
            k: sorted(
                {
                    pointer(r, f"playbook_overlays[{pb}].{k}", err)
                    for r in items(overlay[k], f"playbook_overlays[{pb}].{k}", err)
                }
            )
            for k in OVERLAY_KEYS
        }
    return out


def atom_index_from_mappings(documents: list) -> list:
    """Build the ``atom_index`` from parsed NIS2 mapping documents.

    ``documents`` is each ``content/mappings/nis2/*.yaml`` file as parsed
    YAML, in any order; a document without ``entries`` contributes nothing.
    Each entry gives ``{atom_id, article, playbook_refs}``, with the article
    as the entry states it. Pure: reading the files is the caller's work.
    """
    err = InvalidClauseMappingError
    index = []
    for i, doc in enumerate(items(documents, "documents", err)):
        if not isinstance(doc, dict):
            continue
        for j, entry in enumerate(items(doc.get("entries") or [], f"documents[{i}].entries", err)):
            f = f"documents[{i}].entries[{j}]"
            if not isinstance(entry, dict) or not isinstance(entry.get("regulation"), dict):
                raise err(f"{f} must carry an id and a regulation")
            index.append(
                {
                    "atom_id": entry.get("id"),
                    "article": str(entry["regulation"].get("article")),
                    "playbook_refs": list(entry.get("playbook_refs") or []),
                }
            )
    return sorted(index, key=lambda a: str(a["atom_id"]))


def map_evidence_to_clauses(evidence_set: dict, atom_index: list, playbook_overlays: dict) -> dict:
    """Bind each collected record to the Art. 21(2) points it discharges.

    Parameters
    ----------
    evidence_set
        The collect-clause-evidence output.
    atom_index
        ``[{atom_id, article, playbook_refs}]`` from the NIS2 mapping atoms;
        ``article`` as the atom states it, such as ``"21(2)(e)"``.
    playbook_overlays
        ``{playbook: {control_refs, telemetry_refs, metric_refs}}`` for the
        producing playbooks whose overlay the operator supplies; may be
        empty.
    """
    err = InvalidClauseMappingError
    es = step_output(evidence_set, _SET_KEYS, "evidence_set", err)
    overlays = _overlays(playbook_overlays, err)
    atoms: dict[str, list[tuple[str, set]]] = {c: [] for c in CLAUSES}
    ids = set()
    for i, atom in enumerate(items(atom_index, "atom_index", err)):
        f = f"atom_index[{i}]"
        exact_keys(atom, {"atom_id", "article", "playbook_refs"}, f, err)
        aid = pointer(atom["atom_id"], f"{f}.atom_id", err)
        if aid in ids:
            raise err(f"atom_index lists {aid} twice")
        ids.add(aid)
        if not isinstance(atom["article"], str):
            raise err(f"{f}.article must be a string, got {atom['article']!r}")
        refs = {
            playbook(p, f"{f}.playbook_refs[{j}]", err)
            for j, p in enumerate(items(atom["playbook_refs"], f"{f}.playbook_refs", err))
        }
        m = _POINT.match(atom["article"].strip())
        if aid in CLAUSE_ATOMS and (m is None or aid != f"nis2:art-21-2-{m.group(1)}"):
            raise err(f"{aid} must cite Art. 21(2)({aid[-1]}), not {atom['article']!r}")
        if m is not None:
            atoms[m.group(1)].append((aid, refs))
    missing = [a for a in CLAUSE_ATOMS if a not in ids]
    if missing:
        raise err(f"atom_index lacks the playbook's own atoms {missing}")

    clauses, bound = [], set()
    for point, title in CLAUSES.items():
        evidence = []
        for r in es["records"]:
            via = sorted(aid for aid, refs in atoms[point] if r["playbook"] in refs)
            if via:
                evidence.append({**r, "atoms": via, "overlay": overlays.get(r["playbook"])})
                bound.add(r["evidence_ref"])
        clauses.append(
            {
                "clause": point,
                "atom_id": f"nis2:art-21-2-{point}",
                "title": title,
                "atoms": sorted(aid for aid, _ in atoms[point]),
                "evidence": evidence,
            }
        )
    unbound = sorted(r["evidence_ref"] for r in es["records"] if r["evidence_ref"] not in bound)
    record = {
        "evidence_set_id": es["evidence_set_id"],
        "clauses": clauses,
        "unbound_evidence": unbound,
    }
    return {"mapping_id": digest("mapping", canonical(record)), **record}
