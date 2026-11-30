"""Evidence-to-article mapping for the dora_ict_risk_selfassess playbook.

Backs the ``map evidence to sections`` step: each collected record is bound
to the Chapter II articles its producing playbook discharges, read from the
corpus's DORA mapping atoms.

* **The atom index is the join.** Each atom of
  ``content/mappings/dora/`` names its article and the playbooks it
  anchors against; a record binds to every in-scope article whose atoms
  list its producing playbook, and the atoms that bound it are kept. Atoms
  outside Chapter II (Art. 19, Art. 28, ...) are ignored.
* **Every in-scope article is enumerated**, with or without evidence, so
  scoring sees an empty article rather than a missing one.
* **Unbound evidence is kept.** A record whose playbook no in-scope atom
  names is listed as unbound, not dropped.

The identifier is a digest of the evidence set and the mapping.
"""

from __future__ import annotations

import re

from ._common import (
    CHAPTER_II,
    canonical,
    digest,
    exact_keys,
    items,
    playbook,
    pointer,
    step_output,
)

__all__ = ["InvalidSectionMappingError", "map_evidence_to_sections"]

_ARTICLE = re.compile(r"^(\d+)(?:\(.*\))?$")
_SET_KEYS = {"evidence_set_id", "scope_articles", "records"}


class InvalidSectionMappingError(ValueError):
    """Inputs are malformed."""


def map_evidence_to_sections(evidence_set: dict, atom_index: list) -> dict:
    """Bind each collected record to the in-scope articles it discharges.

    Parameters
    ----------
    evidence_set
        The collect-section-evidence output.
    atom_index
        ``[{atom_id, article, playbook_refs}]`` from the DORA mapping atoms;
        ``article`` as the atom states it, such as ``"9"``, ``"9(4)(a)"`` or
        ``"24; 26"`` for an atom that cites two articles.
    """
    err = InvalidSectionMappingError
    es = step_output(evidence_set, _SET_KEYS, "evidence_set", err)
    scope = es["scope_articles"]
    atoms: dict[str, list[tuple[str, set]]] = {a: [] for a in scope}
    ids = set()
    for i, atom in enumerate(items(atom_index, "atom_index", err)):
        f = f"atom_index[{i}]"
        exact_keys(atom, {"atom_id", "article", "playbook_refs"}, f, err)
        aid = pointer(atom["atom_id"], f"{f}.atom_id", err)
        if aid in ids:
            raise err(f"atom_index lists {aid} twice")
        ids.add(aid)
        parts = atom["article"].split(";") if isinstance(atom["article"], str) else [None]
        numbers = set()
        for part in parts:
            m = _ARTICLE.match(part.strip()) if part is not None else None
            if m is None:
                raise err(
                    f"{f}.article must read like '9', '9(4)(a)' or '24; 26': {atom['article']!r}"
                )
            numbers.add(m.group(1))
        refs = {
            playbook(p, f"{f}.playbook_refs[{j}]", err)
            for j, p in enumerate(items(atom["playbook_refs"], f"{f}.playbook_refs", err))
        }
        for number in numbers & set(atoms):
            atoms[number].append((aid, refs))

    sections, bound = [], set()
    for art in scope:
        evidence = []
        for r in es["records"]:
            via = sorted(aid for aid, refs in atoms[art] if r["playbook"] in refs)
            if via:
                evidence.append({**r, "atoms": via})
                bound.add(r["evidence_ref"])
        sections.append(
            {
                "article": art,
                "title": CHAPTER_II[art],
                "atoms": sorted(aid for aid, _ in atoms[art]),
                "evidence": evidence,
            }
        )
    unbound = sorted(r["evidence_ref"] for r in es["records"] if r["evidence_ref"] not in bound)
    record = {
        "evidence_set_id": es["evidence_set_id"],
        "sections": sections,
        "unbound_evidence": unbound,
    }
    return {"mapping_id": digest("mapping", canonical(record)), **record}
