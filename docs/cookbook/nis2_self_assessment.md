# nis2_self_assessment — cookbook walkthrough

Operator-side self-assessment lifecycle an essential or important
entity runs on a documented cadence to produce a single dated
attestation demonstrating coverage of the ten NIS2 Article 21(2)(a–j)
cybersecurity risk-management measures. The
`playbook.nis2_self_assessment@v1` CACAO playbook operates the
collect-to-attest chain across the four steps that aggregate per-
clause evidence into one whole-Article roll-up: collect evidence
across every producing playbook the ten sub-clauses anchor against,
bind each record to the sub-clause it discharges, score coverage
against the operator's documented rubric, and emit the dated
attestation the supervisory authority reads against Chapter VII.

The playbook is the **portable description of the self-assessment
discharge**. Its four action steps are bound to deterministic
primitives, so the rules (which evidence counts, how it binds to a
point, which bucket a point lands in, what the verdict is) are fixed
in code and identical on every target. It does not choose the
operator's evidence store, does not set the operator's freshness
thresholds or exceptions, does not schedule the self-assessment
cadence, and does not render the attestation for a reader. The
attestation it emits describes coverage; it does not certify
compliance.

Distinct from the per-clause playbooks that discharge each Article
21(2) obligation on its own axis (`alert_triage`, `backup_recovery`,
`supply_chain_security`, `vuln_intake`, `detection_engineering`,
`cyber_hygiene_training`, `crypto_posture_management`, `iam_auditor`,
`mfa_secured_comms`, and the other producing playbooks the outbound
overlay enumerates) and from the F-CP-06 effectiveness loop (which
emits per-metric snapshots on an evaluation-window cadence): this
walkthrough covers the **whole-Article roll-up** an operator produces
on the self-assessment cadence they document, keyed on the ten sub-
clause atoms rather than the per-playbook fan-out.

This walkthrough wires the playbook through all three reference
compile targets (n8n, Temporal, LangGraph) and shows where each
lifecycle stage — collect, map, score, attest — lands in each. The
operator's adapters supply the inputs (the evidence store's records,
the atom index, the freshness thresholds, the exception register, the
run's trigger) and take the attestation to the operator's sink; the
compiled references live under
`examples/{n8n,temporal,langgraph}/nis2_self_assessment/`.

> The framework is framework-agnostic by construction. n8n /
> Temporal / LangGraph are *three of three* reference targets;
> the same CACAO source compiles into all of them. Operators
> run whichever target already lives in their stack.

## 1. Why this matters

NIS2 Article 21(1) requires essential and important entities to
take appropriate and proportionate technical, operational and
organisational measures to manage the risks posed to the security
of network and information systems they use for their operations or
for the provision of their services. Article 21(2) enumerates the
minimum measures — the ten sub-clauses (a) through (j):

- **Art. 21(2)(a)** — policies on risk analysis and information-
  system security.
- **Art. 21(2)(b)** — incident handling.
- **Art. 21(2)(c)** — business continuity, including backup
  management and disaster recovery, and crisis management.
- **Art. 21(2)(d)** — supply-chain security, including security-
  related aspects concerning the relationships between each entity
  and its direct suppliers or service providers.
- **Art. 21(2)(e)** — security in network and information systems
  acquisition, development and maintenance, including vulnerability
  handling and disclosure.
- **Art. 21(2)(f)** — policies and procedures to assess the
  effectiveness of cybersecurity risk-management measures.
- **Art. 21(2)(g)** — basic cyber-hygiene practices and
  cybersecurity training.
- **Art. 21(2)(h)** — policies and procedures regarding the use of
  cryptography and, where appropriate, encryption.
- **Art. 21(2)(i)** — human resources security, access-control
  policies and asset management.
- **Art. 21(2)(j)** — the use of multi-factor authentication or
  continuous authentication solutions, secured voice, video and
  text communications and secured emergency-communication systems
  within the entity, where appropriate.

Supervisory authorities under Chapter VII exercise their supervisory
tasks (Art. 32 for essential entities; Art. 33 for important
entities) against the whole Article 21(2) control surface. An
operator that runs many playbooks discharging individual clauses
still owes a coherent roll-up when the supervisory authority
asks *are you covered across all ten sub-clauses, and where are the
gaps?* Reading ten disjoint per-clause outputs is not that roll-up; a
dated attestation keyed on the ten sub-clause atoms is.

This playbook is that roll-up. Wiring the self-assessment into an
orchestration surface that survives worker restart, records the
four-step lifecycle as durable evidence, and closes on a dated
attestation is the audit-evident discharge of the whole-Article
coverage posture; assembling the roll-up "on best effort" in a
spreadsheet the day before the supervisory authority visits is not.

## 2. When to run the self-assessment

NIS2 sets no self-assessment cadence, so the operator documents one.
Every run states its reason in `__trigger__`, and the attestation
carries it:

- **`scheduled_review`** — a run on the operator's documented
  cadence (typically annual). It names no request, so
  `__trigger_ref__` stays unset.
  `__assessment_window__` names the period (e.g.
  `window:2026-annual`).
- **`on_demand`** — an operator-initiated run outside the cadence,
  e.g. after a material change to the operator's systems, or after a
  significant incident under Art. 23 revealed a control gap.
  `__trigger_ref__` names the request behind it.
- **`supervisory_request`** — the answer to a competent authority:
  for an essential entity, a request under Art. 32(2)(e) or (g); for
  an important entity, one under Art. 33(2)(d) or (f), where Art.
  33(1) makes supervision ex post. `__trigger_ref__` names the
  request so the attestation can be joined to it.

Every run assesses all ten points, whatever the trigger: Art. 21(2)
says the measures "shall include at least" all ten, so the atom set
is fixed at `nis2:art-21-2-a` to `-j`.

The collect, map and score steps are deterministic: the same inputs
give the same `__evidence_set_id__`, `__mapping_id__` and
`__scoring_id__`. The attestation's identifier is derived from the
workflow id, execution id and capture instant (§ 9), so a replay of
the same execution re-derives it on any target. Two runs on the same
window are two executions and two attestations; the operator decides
whether to keep both. Neither counts as evidence for a later run
(§ 6.5).

## 3. Source of truth

```
content/playbooks/nis2_self_assessment/
├── README.md                    # workflow-local overview and status
├── playbook.cacao.json          # canonical CACAO v2 source (playbook.nis2_self_assessment@v1)
├── mappings.yaml                # outbound OSCAL / D3FEND / OCSF / NIS2 overlay
└── primitives/                  # one deterministic primitive per action step

content/mappings/nis2/
├── article-21-2-a.yaml          # per-clause inbound anchor
├── article-21-2-b.yaml
├── ...                          # one file per Art. 21(2)(a–j) sub-clause
└── article-21-2-f-effectiveness.md

schemas/evidence/nis2-self-assessment.schema.json   # the attestation record
```

The CACAO source is canonical. The four-step lifecycle (one `start`,
four `action` steps, one `end`) is the deterministic policy the
playbook *means*, and each action step names the primitive that
implements it. The three worked examples under
`examples/{n8n,temporal,langgraph}/nis2_self_assessment/` are the
same playbook compiled into three orchestrator idioms, each calling
the same primitives.

The G-01 traceability anchor for this workflow closes here: the
ROADMAP entry `F-WF-NIS2-SELF-ASSESS` names this cookbook, the CACAO
source, the compiled targets, and the outbound overlay as the
deliverables that discharge whole-Article Article 21(2) coverage on
the content axis; G-03 closes against the byte-parity goldens of the
three targets.

## 4. CACAO topology

The workflow is a linear four-step lifecycle. Each action step
carries the CACAO I/O contract (`in_args` / `out_args`), a
`secops-ng-primitive` command, a `core_body` binding the primitive's
parameters to playbook variables, and `x_secops_ng` reference bundles
pinning the OSCAL control anchors (CA-2 / CA-7), the D3FEND technique
(D3-OAM on the score step), and the OCSF telemetry class.

| Step suffix | Step                       | Primitive                                     | Emits                 |
|-------------|----------------------------|-----------------------------------------------|-----------------------|
| `…000001`   | start                      | —                                             | —                     |
| `…000002`   | collect clause evidence    | `collection.collect_clause_evidence`          | `__evidence_set__`    |
| `…000003`   | map evidence to clauses    | `mapping.map_evidence_to_clauses`             | `__clause_mapping__`  |
| `…000004`   | score per-clause coverage  | `scoring.score_clause_coverage`               | `__clause_scoring__`  |
| `…000005`   | report attestation         | `attestation.compose_attestation`             | `__attestation__`     |
| `…000006`   | end                        | —                                             | —                     |

Sequencing is `on_completion` end-to-end — the playbook is linear,
with no conditional branching at the workflow layer. Nothing is
silently dropped on the way: a record outside the window, an earlier
attestation and a record no point binds to are each listed on the
attestation; a point with no evidence is still enumerated and scored;
a missed scoring deadline leaves every point `unscored`; and the
attestation is emitted in every case.

## 5. Playbook variables

Lists travel as JSON strings, since CACAO has no list type. Each step
emits one envelope (a dictionary); the identifier inside it is
extracted into its own variable.

| Variable                         | External? | Read or set by            | Purpose |
|----------------------------------|-----------|---------------------------|---------|
| `__assessment_window__`          | yes       | collect                   | reference naming the self-assessment cohort |
| `__window_start__`, `__window_end__` | yes   | collect                   | inclusive Zulu bounds of the window |
| `__trigger__`, `__trigger_ref__` | yes       | collect                   | why the run happens, and the request behind it (unset for a scheduled review) |
| `__evidence_records__`           | yes       | collect                   | the evidence store's records: `evidence_ref`, producing playbook stable id, `captured_at` |
| `__collected_at__`               | yes       | collect                   | collection instant, not before the window end |
| `__atom_index__`                 | yes       | map                       | the NIS2 mapping atoms, built from `content/mappings/nis2/` (§ 6.2) |
| `__playbook_overlays__`          | yes       | map                       | optional control / telemetry / metric refs per producing playbook |
| `__freshness_days__`             | yes       | score                     | threshold in days for each of the ten points |
| `__exceptions__`                 | yes       | score                     | the declared-exception register (§ 6.4) |
| `__deadline_missed__`            | yes       | score                     | scoring missed the operator's deadline |
| `__scored_at__`                  | yes       | score                     | scoring instant |
| `__workflow_id__`, `__execution_id__`, `__attestation_captured_at__` | yes | report | folded into the attestation identifier |
| `__evidence_set__` / `__evidence_set_id__` | no | collect             | the window's attributed records and both exclusion lists |
| `__clause_mapping__` / `__mapping_id__` | no | map                    | all ten points with their bound records; the unbound records |
| `__clause_scoring__` / `__scoring_id__` | no | score                  | one bucket per point |
| `__attestation__` / `__attestation_id__` | no | report                | the dated attestation |

The coverage rubric pins the scoring semantics of the whole roll-up:

- **`present_and_current`** — at least one bound record captured
  within the point's freshness threshold of the scoring instant.
- **`present_but_stale`** — bound records exist, but the freshest is
  older than the threshold.
- **`absent_with_declared_exception`** — no bound record, and a
  declared exception naming its compensating measure is in force:
  approved by the scoring instant and not yet expired. An exception
  records how the operator meets the point by other means; it does
  not waive it.
- **`absent_uncovered`** — no bound record and no exception in force.
  This is the gap the self-assessment surfaces.
- **`unscored`** — every point, when scoring missed the operator's
  deadline. The verdict counts it as uncovered.

The thresholds and exceptions are the operator's; the playbook
applies them, it does not author them.

## 6. Adapter-bound surfaces

Five operator-owned surfaces sit behind adapters. The framework fixes
what each must supply or accept; it does not ship the surface.

### 6.1 Evidence store

The adapter returns the window's records as `__evidence_records__`.
Each must carry **producing-playbook attribution**: the stable id of
the playbook that produced it (e.g. `playbook.backup_recovery@v1`),
so the map step can bind it. A record without attribution, or listed
twice, is refused rather than dropped. The framework ships **no
default evidence store**: it may be a Postgres table, an
S3-compatible object store on EU sovereign infrastructure, or a
compliance-platform export.

### 6.2 Atom index

The map step binds through the corpus's NIS2 mapping atoms. The
adapter builds `__atom_index__` from the parsed
`content/mappings/nis2/*.yaml` documents:

```python
from pathlib import Path
import yaml
from content.playbooks.nis2_self_assessment.primitives import atom_index_from_mappings

docs = [yaml.safe_load(p.read_text()) for p in sorted(Path("content/mappings/nis2").glob("*.yaml"))]
atom_index = atom_index_from_mappings(docs)
```

The playbook does not freeze a copy, so the index follows the corpus
as it stands; rebuild it when the corpus changes. A truncated or
stale index that lacks one of the playbook's own ten atoms is refused
by the step.

### 6.3 Coverage rubric

`__freshness_days__` gives a threshold in days for each of the ten
points; the step refuses a rubric that leaves one out. Typical
practice sets one cadence period for policy-shaped points and a
shorter one for operational points such as vulnerability handling,
but the values are the operator's.

### 6.4 Declared-exception register

`__exceptions__` lists the operator's dated exceptions under its
Art. 21(2)(a) risk-analysis policy. Each names its point
(`a` to `j`), its reference, its compensating measure, when it was
approved and when it expires (unset when open-ended). An exception
approved after the scoring instant is refused; an expired one is
recorded and does not cover; an exception for a point that has
evidence is recorded and changes nothing.

### 6.5 Self-assessment cadence and attestation sink

The operator's scheduler sets `__trigger__` and the window (a Temporal
schedule, an n8n Schedule Trigger, a scheduled LangGraph thread). The
playbook applies the cadence; it does not schedule it.

The sink stores `__attestation__` as emitted, keyed on its
`attestation_id`. It is usually the same evidence store the collect
step reads, with the attestation attributed to
`playbook.nis2_self_assessment@v1`. That attribution matters: every
Art. 21(2) atom names this playbook among those it anchors, so an
earlier attestation would otherwise bind as evidence for all ten
points. The collect step excludes it and lists it under
`excluded_own_attestations`.

## 7. Regulatory anchors

**NIS2 Directive (EU) 2022/2555.** The directive prescribes the
whole-Article Article 21(2) minimum-measure surface, the Article
21(2)(f) effectiveness-assessment obligation, and the Chapter VII
supervisory posture (Article 32 for essential entities, Article 33
for important entities) the self-assessment discharges into.
Inbound anchors live under `content/mappings/nis2/` — one file per
sub-clause (`article-21-2-a.yaml` through `article-21-2-j.yaml`)
plus the effectiveness-assessment overlay
`article-21-2-f-effectiveness.md`. Each backlinks
`playbook.nis2_self_assessment@v1` as the whole-Article roll-up
discharge.

**OSCAL controls** — from
[`content/playbooks/nis2_self_assessment/mappings.yaml`](../../content/playbooks/nis2_self_assessment/mappings.yaml):

- **CA-2** *(Control Assessments)* — anchors the playbook end-to-
  end as the control-assessment capability. CA-2 requires the
  operator to develop, review, and approve a control assessment
  plan, assess the controls in the system to determine the extent
  to which they are implemented correctly, operating as intended,
  and producing the desired outcome with respect to meeting
  established security and privacy requirements, and produce a
  control assessment report. The self-assessment lifecycle
  composes the per-clause evidence set, maps records to sub-
  clause atoms, scores coverage, and emits the dated attestation
  record that is the audit-evident report CA-2 reviewers consume.
- **CA-7** *(Continuous Monitoring)* — covers the collect,
  score, and report steps. CA-7 demands ongoing monitoring of
  security controls and reporting of the security state to
  designated officials. The self-assessment cadence is the
  operator's continuous-monitoring discharge on the NIS2 Article
  21 control surface specifically: per-clause evidence is
  collected on the documented cadence, coverage is scored against
  the documented rubric, and the dated attestation record is the
  audit-evident report continuous-monitoring reviewers consume.

**MITRE D3FEND v1.0.0** — `D3-OAM` *Operational Activity
Mapping* is selected on `score_per_clause_coverage` as the
closest-fitting defensive technique for the coverage-rubric
application discipline the step discharges: mapping the collected
per-clause evidence set onto the operator's documented rubric is
the operational-activity-mapping discipline D3-OAM names — the
mapping of operator activities and evidence onto a documented
model of the obligations the operator must discharge. The other
three action steps carry no D3FEND technique: the workflow is a
whole-Article discharge discipline for a supervisory-visible
control surface, not a runtime countermeasure against an
adversary behaviour.

**OCSF v1.3.0** — one class binding.
**API Activity** (class_uid 6003, category Application Activity),
direction `both`. Consumed at the collect and map / score steps
(read calls against the operator's evidence store and against the
SecOps-NG content-model overlay); emitted at the report step (the
write call publishing the dated attestation record to the operator's
evidence store).

**Producing playbook set.** Which playbooks evidence which point is
not fixed in this playbook: it is whatever the atoms in
`content/mappings/nis2/` name when the adapter builds the index, so a
new playbook anchored to a point is picked up without a change here.
A point can have more than one atom: 21(2)(e) has three
(`nis2:art-21-2-e`, `-e-codebase` and `-e-network-security`). Atoms
outside Art. 21(2) (Art. 20, Art. 23, the incident-handling
rulebooks) are ignored. To list the current producers per point,
build the index as in § 6.2 and group its `playbook_refs` by
`article`.

## 8. Per-target hand-off

Every action step compiles to a call to its primitive: an n8n Code
node, a Temporal activity body, a LangGraph tool body. The rules live
in the primitive, so the three targets cannot disagree on a bucket or
a verdict. What the operator binds is the input side (the adapters of
§ 6) and the sink. Compiler output is a reference to adapt, not a
deployment.

### 8.1 n8n

`examples/n8n/nis2_self_assessment/workflow.n8n.json` carries the
topology as n8n nodes: one `manualTrigger`, four `code` nodes, one
`noOp` terminal. Node ids preserve the CACAO step ids verbatim. Each
Code node imports its primitive and calls it with the `core_body`
inputs. Operators put their connectors in front (a Postgres or HTTP
Request node for the evidence store, a node reading the exception
register) and the sink write after the last Code node.

```sh
./examples/n8n/nis2_self_assessment/regenerate.sh
```

The golden test under
`tests/examples/n8n/nis2_self_assessment/test_golden.py` reruns the
compile, fails if the committed artifact drifts, and checks that each
bound step is a Code node calling its primitive.

### 8.2 Temporal

`examples/temporal/nis2_self_assessment/workflow.temporal.py` carries
one activity per action step; each activity body calls its primitive.
The workflow's `run` method is left to the operator: it chains the
four activities, passing each envelope to the next, with the inputs
(evidence records, exception register, capture instants) fetched
before the run and passed in as arguments rather than read inside an
activity, so a history replay re-derives the same outputs. The
attestation is written to the sink after the last activity.

```sh
./examples/temporal/nis2_self_assessment/regenerate.sh
```

### 8.3 LangGraph

`examples/langgraph/nis2_self_assessment/graph_spec.json` carries the
topology as a target-neutral GraphSpec (nodes, edges, and no
conditional edges for this linear playbook); `state_bindings.py`
emits the `TypedDict` state and one `@tool` per action step calling
its primitive. The GraphSpec `nodes` array carries only the four
action step ids; start and end are pinned via `entry` and
`end_sentinel`.

The audit-mirror sibling `_audit_mirror.py` (see
[`docs/observability/audit-mirror.md`](../observability/audit-mirror.md))
carries the OTel-free durable audit trail on LangGraph runs where the
operator has not wired an OTLP collector. An operator running an
agent can add an LLM-assisted reviewer after the score step (e.g. to
draft the narrative for a point covered by an exception), as a
supplement to the deterministic bucket, never a replacement.

```sh
./examples/langgraph/nis2_self_assessment/regenerate.sh
```

## 9. Byte-parity across compile targets — the G-03 invariant

The attestation's identifier is derived in the primitive, not in a
target:

```
attestation_id = SHA-256(workflow_id ␟ execution_id ␟ captured_at)
```

The three inputs are joined by U+001F (UNIT SEPARATOR) and UTF-8
encoded; the compile target is **deliberately not an input**. Every
target calls the same `compose_attestation`, so a replay of the same
`(workflow_id, execution_id, captured_at)` under n8n, Temporal or
LangGraph derives the same identifier. The other three identifiers
are digests of the step's own record, so they too are the same on
every target for the same inputs.

The target's part is to supply stable inputs: `execution_id` from the
n8n execution, the Temporal workflow-run id or the LangGraph thread,
and the capture instants as inputs threaded through the run, not read
from the clock inside an activity or tool body.

The goldens under `tests/examples/{n8n,temporal,langgraph}/nis2_self_assessment/`
and `tests/content_model/test_nis2_self_assessment_parity.py` pin each
target's compiled output byte for byte. The primitives' own behaviour,
including every verdict and its conformance to the attestation
schema, is pinned by
`tests/playbooks/nis2_self_assessment/test_primitives.py`.

The reason for the target-agnostic anchor is regulatory, not
stylistic. Supervision is about the *operator's whole-Article
coverage*, not about the *orchestrator that runs the assessment*. An
operator who migrates from n8n to Temporal must be able to
consolidate their attestation ledger without dedup drift.

## 10. Exporting results as supervisory-reporting evidence

A competent authority may ask for documented evidence of the
measures (Art. 32(2)(e) and (g) for essential entities; Art. 33(2)(d)
and (f), ex post, for important entities). The attestation, typed by
[`schemas/evidence/nis2-self-assessment.schema.json`](../../schemas/evidence/nis2-self-assessment.schema.json),
is the record the operator's answer wraps. The fields a reader goes
to first:

- **`assessment_window`, `trigger`, `trigger_ref`** — which cohort,
  why the run happened, and the request it answers.
- **`clauses[]`** — per point: its `bucket`, how many bound records
  it had, and the freshest capture.
- **`verdict`** — over all ten points, an `unscored` point counted as
  uncovered:
  - **`all_present_and_current`** — every point present and current.
  - **`mixed_with_declared_exceptions`** — every point either present
    and current or covered by an exception in force.
  - **`partial_coverage_with_gaps`** — at least one point has
    evidence, and at least one other is stale or uncovered.
  - **`uncovered`** — no point has evidence.
- **`unbound_evidence`, `excluded_outside_window`,
  `excluded_own_attestations`** — what the verdict did not count, so
  a reader can see it.

The framework does not ship the per-authority submission channel:
each competent authority sets its own portal, format and reference
numbering.

The `absent_uncovered` and `present_but_stale` points are the leading
signal for the operator's plan of action, which lives in the
operator's governance documentation. OSCAL CA-5 (Plan of Action and
Milestones) is not pinned inside this workflow: the self-assessment
surfaces the gap, the plan of action closes it. The two are linked by
convention (the assessment-window reference), not by CACAO topology.

## 11. Playbook chain — where nis2_self_assessment sits

The self-assessment lifecycle interacts with the producing playbooks
on the operator's substrate. The interactions are documented at the
CACAO source and in `mappings.yaml`, and are worth calling out in a
cookbook context so a reader can situate the workflow:

- **Producing playbooks (§ 7).** The collect step reads their
  emitted evidence; the self-assessment does not itself discharge
  any of the ten sub-clause obligations. Each producing playbook
  remains the audit-evident discharge on its own axis. The self-
  assessment is the roll-up, not the replacement.
- **`detection_engineering` — Art. 21(2)(f) effectiveness.** The
  per-rule effectiveness-snapshot slice discharges (f) on the
  detection-rule axis. The whole-Article self-assessment composes
  the (f) bucket at the operator level from the per-clause
  coverage-scoring rubric across the ten atoms. The two are
  complementary: an operator with excellent per-rule effectiveness
  scores on (f) can still have `absent-uncovered` on other clauses,
  and the self-assessment surfaces that separation.
- **`incident_management` — Article 23.** A significant incident
  that triggers Art. 23 reporting may also show a control gap the
  last attestation did not record. Practice is to run an `on_demand`
  self-assessment against a fresh `__assessment_window__` after one,
  so the supervisory-facing posture reflects the current state.
- **The operator's risk-management policy under Art. 21(2)(a).**
  The self-assessment reads the operator's coverage rubric and the
  declared-exception register from documentation authored under
  the risk-management policy. The playbook applies the policy; it
  does not author it.

## 12. What this cookbook deliberately does not cover

- **The evidence store.** Its storage, indexing and retention are
  operator-owned. The framework fixes the record shape the collect
  step reads and the attribution invariant; it does not ship the
  store.
- **The freshness thresholds.** The buckets are fixed; the per-clause freshness threshold values
  are operator-owned and documented in the operator's risk-
  management policy under Art. 21(2)(a).
- **The declared-exception register.** Where and how the operator
  keeps it is operator-owned. The framework fixes the entry shape the
  score step reads and the `absent_with_declared_exception` bucket.
- **The self-assessment cadence.** The Article 21(2)(f)
  effectiveness-assessment interval is operator-authored (annual /
  semi-annual / event-driven) and lives in the operator's
  continuous-monitoring documentation. OSCAL PM-31 (Continuous
  Monitoring Strategy) sits upstream of the playbook; the workflow
  applies the cadence, it does not schedule it.
- **The attestation rendering.** The record is typed by
  `schemas/evidence/nis2-self-assessment.schema.json`; rendering it
  for a reader (a PDF, a wiki page, a compliance-platform record) is
  operator-owned and sits downstream of the sink.
- **The supervisory-authority submission channel.** Each EU
  competent authority publishes its own Chapter VII submission
  surface (per-authority form, per-authority reference-number
  allocation, per-authority channel of record). The framework
  produces the attestation record; the operator wraps it into
  the per-authority envelope.
- **The plan-of-action authoring for uncovered clauses.** OSCAL
  CA-5 (Plan of Action and Milestones) sits upstream of the
  playbook in the operator's governance documentation. The
  self-assessment surfaces the gap; the plan-of-action surface
  closes it.
- **DORA and CRA cross-regime attestation.** DORA's equivalent
  whole-framework self-assessment (Art. 6(5) ICT-risk-management
  framework annual review plus Art. 24 digital-operational-
  resilience-testing programme) is regime-specific to financial
  entities and anchors on a different producing-playbook set; a
  dedicated DORA self-assessment playbook is the appropriate
  discharge there. CRA Annex I is product-by-product manufacturer
  scope, not an operator-side self-assessment surface. Both are
  recorded as reviewed skips under
  `content/mappings/{dora,cra}/_orphan_skip.yaml` rather than as
  cross-pins.

## 13. References

- OASIS CACAO v2.0 specification.
- NIS2 Directive (EU) 2022/2555 — Article 21(1) (general
  obligation), Article 21(2)(a–j) (minimum measures), Article
  21(2)(f) (effectiveness assessment), Article 23 (reporting
  obligations), Chapter VII (Articles 32–33, supervision and
  enforcement).
- NIST SP 800-53 Rev. 5 — CA-2 (Control Assessments), CA-7
  (Continuous Monitoring), PM-31 (Continuous Monitoring Strategy).
- MITRE D3FEND v1.0.0 — D3-OAM Operational Activity Mapping.
- OCSF v1.3.0 — API Activity (class_uid 6003) event class.
- ENISA — technical implementation guidance for NIS2 Article 21
  cybersecurity risk-management measures.
