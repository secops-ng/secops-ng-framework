# nis2_self_assessment

CACAO v2 SKELETON playbook operationalising the operator-side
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

Status: **CORE-PRIM**. Each of the four action steps has a deterministic
primitive under `primitives/`; the steps are not bound to them yet. See
Status below.

## Status

`maturity: experimental`. All four action steps have a deterministic
primitive under `primitives/`, each executed directly by
`tests/playbooks/nis2_self_assessment/test_primitives.py`. The steps do
not bind them yet: binding them through `core_body`, regenerating the
three reference targets and recomputing the graduation checklist is the
wire, the next stage.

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

Owed to the wire: the step descriptions name a
`schemas/evidence/nis2-self-assessment.schema.json` for the attestation
record, which does not exist yet; the wire lands it from the record
`compose_attestation` emits. Where the target bodies get the atom index
and the overlay refs (read from the corpus when the playbook is
compiled, or supplied by the operator) is also the wire's decision.

## Contents

- `playbook.cacao.json` — the CACAO v2 artifact
  (`playbook.nis2_self_assessment@v1`), authored as JSON per the
  finalisation-marker convention (`.cacao.json` or `.cacao.yaml`
  both counted as finalised).
- `mappings.yaml` — outbound cross-references to the OSCAL controls,
  MITRE D3FEND techniques, OCSF event classes, and EU regulatory
  clauses this playbook operationalises. The SKELETON overlay pins
  all ten Art. 21(2)(a–j) sub-clause atoms as outbound backlinks,
  the OSCAL CA-2 (Control Assessments) and CA-7 (Continuous
  Monitoring) anchors, and the D3-OAM D3FEND anchor on the
  score-per-clause-coverage step.

## Compile targets

`compile_targets` declares `[n8n, temporal, langgraph]`. Emitted
artifacts under `examples/{n8n,temporal,langgraph}/nis2_self_assessment/`
land in a follow-on CORE-FANOUT card once the per-clause evidence-
collection primitive, the mapping primitive, the coverage-scoring
rubric, and the attestation-emission primitive are populated.

## Step outline

1. **collect_clause_evidence** — read the operator's evidence store
   for the current self-assessment window and pull every evidence
   record whose producing playbook is one of the playbooks the ten
   Art. 21(2)(a–j) sub-clauses anchor against. Sets
   `__clause_atoms__` (fixed ten-atom set nis2:art-21-2-a … -j) and
   `__evidence_set_id__`.
2. **map_evidence_to_clauses** — bind each evidence record to (i)
   the sub-clause atom it discharges, (ii) the playbook slug that
   produced it, and (iii) the SecOps-NG content-model overlay refs
   (control, telemetry, metric) that carry across from the
   producing playbook. Records `__clause_mapping__`.
3. **score_per_clause_coverage** — score each of the ten sub-clauses
   against the operator's documented coverage rubric
   (present-and-current / present-but-stale / absent-with-declared-
   exception / absent-uncovered). Records `__clause_scoring__`.
4. **report_attestation** — compose the dated JSON-native NIS2
   Art. 21 self-assessment attestation record and publish it to
   the operator's evidence store. Sets `__attestation_id__`.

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

The SKELETON declares the following adapter-bound surfaces the
operator wires; the CORE card lands the reference bindings:

- **Evidence store** — the operator's declared, addressable
  evidence repository the collect step reads against for the
  current self-assessment window (per-playbook evidence stream
  attribution required so each record can be joined to a producing
  playbook slug).
- **Coverage rubric** — the operator's documented four-bucket
  coverage rubric (present-and-current / present-but-stale /
  absent-with-declared-exception / absent-uncovered) plus the
  per-clause freshness threshold that separates present-and-current
  from present-but-stale.
- **Declared-exception register** — the operator's dated register
  of Art. 21(2)(a) risk-analysis exceptions naming the compensating
  measure for each clause the operator has consciously chosen not
  to discharge with an evidence-producing playbook.
- **Self-assessment cadence** — the operator's documented cadence
  the `__assessment_window__` external variable names against
  (scheduled-cadence, on-demand attestation, supervisory-authority
  request). The playbook does not itself schedule the cadence.
- **Attestation sink** — the operator's evidence store the dated
  attestation record is published to at the report step, with the
  content-addressed filename derived from the artifact_id
  `SHA-256(workflow_id|execution_id|captured_at)`.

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
