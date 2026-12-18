# nis2_self_assessment

CACAO v2 playbook operationalising the operator-side
**NIS2 Article 21 self-assessment report** an essential or important
entity produces to demonstrate coverage of the ten Article 21(2)(a–j)
cybersecurity risk-management measures in a single dated attestation
artifact.

Distinct from the per-clause playbooks that discharge each Article
21(2) obligation on its own axis (posture, incident-handling, backup,
supply-chain, vulnerability, effectiveness, hygiene, crypto, IAM,
MFA) and from the F-CP-06 effectiveness loop (which emits per-metric
snapshots on an evaluation-window cadence): this playbook is the
**whole-Article roll-up** an operator produces on the self-assessment
cadence they document, keyed on the ten sub-clause atoms rather than
the per-playbook fan-out.

Status: **`stable`**. All four action steps are bound to deterministic
primitives under `primitives/` and compile to the three reference
targets. See Status below.

## Status

`maturity: stable`, `content_version: 1.0.0`. Every action step binds a
deterministic primitive under `primitives/` through `core_body` and
carries its `secops-ng-primitive` command, so the three reference
targets emit a call to it rather than a placeholder. Each primitive is
executed directly by
`tests/playbooks/nis2_self_assessment/test_primitives.py`, and the
attestation it emits is checked against
[`schemas/evidence/nis2-self-assessment.schema.json`](../../../schemas/evidence/nis2-self-assessment.schema.json)
across all four verdicts. The graduation checklist (`catalog.py`) reads
four of four steps bound, no placeholder bodies, no blank predicates,
no schema errors.

| Step | Primitive |
|---|---|
| collect clause evidence | `collection.collect_clause_evidence` |
| map evidence to clauses | `mapping.map_evidence_to_clauses` |
| score per-clause coverage | `scoring.score_clause_coverage` |
| report attestation | `attestation.compose_attestation` |

Decisions the primitives fix, each against the text of Directive (EU)
2022/2555:

- **The whole Article, always.** Art. 21(2) says the measures "shall
  include at least" all ten points, so the atom set is fixed at
  `nis2:art-21-2-a` to `-j` and no run assesses a subset.
- **A run has a reason.** NIS2 sets no self-assessment cadence, so the
  operator documents one. A run is a `scheduled_review` on that cadence,
  an `on_demand` attestation, or a `supervisory_request`: under Art.
  32(2)(e) or (g) for an essential entity, and under Art. 33(2)(d) or
  (f) for an important entity, where Art. 33(1) makes supervision ex
  post. Every trigger but the scheduled review names its request.
- **An attestation is not its own evidence.** Every Art. 21(2) atom
  names this playbook among the ones it anchors, so an earlier run's
  attestation would bind as evidence for all ten points. The collect
  step excludes any record this playbook produced and lists it apart.
- **Evidence binds through the corpus's NIS2 mapping atoms.** A record
  binds to every point whose atoms in `content/mappings/nis2/` name its
  producing playbook, the point's extra atoms included (21(2)(e) has
  three). Atoms outside Art. 21(2) are ignored. The index must carry
  the playbook's own ten atoms, each citing its own point, or the step
  refuses it. Every point is enumerated, and unbound evidence is kept on
  the attestation. Where the operator supplies a producing playbook's
  control, telemetry and metric refs, its records carry them.
- **The rubric is complete, and only exceptions in force cover.** Every
  point has a freshness threshold. A point with no evidence is covered by
  a declared exception only while it is approved and not expired. An
  exception records how the operator meets a point by other means; it
  does not waive the point. A missed scoring deadline leaves every point
  `unscored`, and the verdict counts that as uncovered.
- **The attestation is always emitted**, with one of four verdicts:
  `all_present_and_current`, `mixed_with_declared_exceptions`,
  `partial_coverage_with_gaps`, `uncovered`. It carries the unbound
  evidence, the records outside the window and the excluded earlier
  attestations beside the verdict.

The wire fixes two more:

- **The atom index comes from the corpus, through the adapter.** The
  map step reads `__atom_index__`, which the operator's adapter builds
  from the parsed `content/mappings/nis2/*.yaml` documents with
  `primitives.mapping.atom_index_from_mappings`. The playbook does not
  freeze a copy, which would drift from the corpus with every mapping
  change; a truncated or stale index that lacks one of the playbook's
  own ten atoms is refused by the step. The producing playbooks'
  control, telemetry and metric refs (`__playbook_overlays__`) are
  optional and operator-supplied the same way.
- **The attestation has a schema.**
  `schemas/evidence/nis2-self-assessment.schema.json` types the record
  `compose_attestation` returns, unchanged. Its identifier is SHA-256 of
  the workflow id, execution id and capture instant joined by U+001F, so
  the three targets derive the same value.

The wire binds them:

| Step | Primitive | Reads | Emits |
|---|---|---|---|
| collect clause evidence | `collection.collect_clause_evidence` | the window and its bounds, the trigger and its request, the evidence store's records, `__collected_at__` | `__evidence_set__` |
| map evidence to clauses | `mapping.map_evidence_to_clauses` | `__evidence_set__`, `__atom_index__`, `__playbook_overlays__` | `__clause_mapping__` |
| score per-clause coverage | `scoring.score_clause_coverage` | `__clause_mapping__`, `__freshness_days__`, `__exceptions__`, `__deadline_missed__`, `__scored_at__` | `__clause_scoring__` |
| report attestation | `attestation.compose_attestation` | the three envelopes, `__workflow_id__`, `__execution_id__`, `__attestation_captured_at__` | `__attestation__` |

Lists (`__evidence_records__`, `__atom_index__`, `__exceptions__`)
travel as JSON strings, since CACAO has no list type. Each envelope's
identifier (`__evidence_set_id__`, `__mapping_id__`, `__scoring_id__`,
`__attestation_id__`) is extracted from it. Each step has its own
instant, so the collection, the scoring and the attestation are dated
separately.

## Contents

- `playbook.cacao.json` — the CACAO v2 artifact
  (`playbook.nis2_self_assessment@v1`), authored as JSON per the
  finalisation-marker convention (`.cacao.json` or `.cacao.yaml`
  both counted as finalised).
- `primitives/` — the four step primitives and
  `atom_index_from_mappings`.
- `mappings.yaml` — outbound cross-references to the OSCAL controls,
  MITRE D3FEND techniques, OCSF event classes, and EU regulatory
  clauses this playbook operationalises: all ten Art. 21(2)(a–j)
  sub-clause atoms as outbound backlinks, the OSCAL CA-2 (Control
  Assessments) and CA-7 (Continuous Monitoring) anchors, and the
  D3-OAM D3FEND anchor on the score-per-clause-coverage step.

## Compile targets

`compile_targets` declares `[n8n, temporal, langgraph]`. The reference
outputs live under
`examples/{n8n,temporal,langgraph}/nis2_self_assessment/`; each
`regenerate.sh` rebuilds its target from this playbook. Every action
step compiles to a call to its primitive (an n8n Code node, a Temporal
activity body, a LangGraph tool body). Compiler output is a reference
the operator adapts, not a deployment.

## Step outline

1. **collect clause evidence** — compose the evidence set for the
   window: the reason for the run, the fixed ten atoms, and every
   attributed record captured inside the window. Records outside the
   window and this playbook's own earlier attestations are excluded
   and listed. Emits `__evidence_set__`.
2. **map evidence to clauses** — bind each record to every Art. 21(2)
   point whose atoms name its producing playbook; enumerate all ten
   points; keep unbound records. Emits `__clause_mapping__`.
3. **score per-clause coverage** — one bucket per point:
   `present_and_current`, `present_but_stale`,
   `absent_with_declared_exception`, `absent_uncovered`, or
   `unscored` when the deadline was missed. Emits
   `__clause_scoring__`.
4. **report attestation** — compose the dated attestation with its
   whole-Article verdict. Emits `__attestation__`.

## Regulatory anchors

| Step (playbook axis)              | Clause                                    |
| --------------------------------- | ----------------------------------------- |
| Per-clause evidence collection    | NIS2 Article 21(2)(a–j)                   |
| Evidence-to-clause mapping        | NIS2 Article 21(2)(a–j)                   |
| Per-clause coverage scoring       | NIS2 Article 21(2)(f) (effectiveness)     |
| Dated attestation emission        | NIS2 Article 21(2) whole-Article roll-up  |

Inbound mappings live at
[`content/mappings/nis2/article-21-2-a.yaml`](../../mappings/nis2/article-21-2-a.yaml)
through
[`article-21-2-j.yaml`](../../mappings/nis2/article-21-2-j.yaml).
Each of the ten sub-clause atoms carries an outbound backlink to
`playbook.nis2_self_assessment@v1` so the orphan-CI graph closes
end-to-end on the NIS2 axis without a skip entry. DORA and CRA
axes are recorded as reviewed skips in the respective
`_orphan_skip.yaml` files; rationale is documented there.

## Operator integration notes

The playbook decides; the operator's adapters supply the inputs and
take the record away:

- **Evidence store** — returns the window's records for
  `__evidence_records__`, each attributed to the stable id of the
  playbook that produced it. An unattributed record is refused.
- **Atom index** — built from the corpus's `content/mappings/nis2/`
  documents with `atom_index_from_mappings` and passed as
  `__atom_index__`; rebuild it when the corpus changes.
- **Coverage rubric** — the operator's freshness threshold in days for
  each of the ten points (`__freshness_days__`).
- **Declared-exception register** — the operator's dated exceptions
  under its Art. 21(2)(a) risk-analysis policy, each naming its
  compensating measure (`__exceptions__`).
- **Self-assessment cadence** — NIS2 sets none, so the operator
  documents one; `__trigger__` says whether a run follows it, was asked
  for, or answers a competent authority. The playbook does not schedule
  the cadence.
- **Attestation sink** — stores `__attestation__` as emitted, keyed on
  `attestation_id`.

## Sources

- OASIS CACAO v2.0 specification.
- NIS2 Directive (EU) 2022/2555, Article 21(2) — cybersecurity
  risk-management measures (a–j); Article 21(2)(f) — effectiveness
  assessment.
- NIST SP 800-53 Rev. 5 — CA-2 (Control Assessments), CA-7
  (Continuous Monitoring).
- ENISA — technical implementation guidance for NIS2 Article 21
  cybersecurity risk-management measures.
- OCSF v1.3.0 — API Activity (class_uid 6003) event class.
