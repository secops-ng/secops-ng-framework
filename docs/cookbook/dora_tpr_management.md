# dora_tpr_management — cookbook walkthrough

Operator-side ICT third-party risk management lifecycle a DORA-in-
scope financial entity runs against every ICT third-party service
provider it contracts with — from pre-contractual risk assessment
through register maintenance and periodic re-scoring to a documented
exit — to produce the audit-evident chain the competent authority
reads as the Chapter V discharge. The `playbook.dora_tpr_management@v1`
CACAO playbook operates the onboarding-to-exit chain across the five
steps that pin the DORA Article 28 / 30 obligation set: score the
candidate provider against the operator's documented pre-contractual
risk-assessment rubric, verify the negotiated contract carries the
Article 30(2)/(3) closed clause set, compose and publish the Article
28 register-of-information row, re-score criticality on the operator's
documented periodic-review cadence with the runtime supply-chain-
evidence stream folded in, and emit the dated Article 28(8) exit-
strategy attestation on a documented trigger.

The playbook is the **portable description of the DORA Chapter V
contract-lifecycle spine**. It does not choose the operator's evidence
store, does not embed the operator's pre-contractual risk-assessment
rubric, does not author the Article 30 clause-shape rubric, does not
schedule the periodic-review cadence, and does not ship the register-
row template. It describes the workflow shape the operator's stack
should run so the five-step lifecycle (onboarding → clause-check →
register-entry → periodic-review → exit-assessment) is auditable,
replayable, and restart-safe — as a shipped Digital Commons artifact
for the EU financial-services community.

Distinct from `playbook.supply_chain_security@v1` (the runtime
supply-chain-signal spine anchored on NIS2 Article 21(2)(d) — SBOM
correlation, supplier-attestation lookup, per-execution supply-chain-
evidence emission) and from
`playbook.contractual_obligations_tracker@v1` (the per-obligation
clause-attestation cadence across every declared contractual
obligation regardless of counterparty type): this walkthrough covers
the **whole-lifecycle third-party governance workflow the DORA register
anchors**, keyed on the five DORA Chapter V lifecycle atoms rather
than on the runtime supply-chain signal or the per-obligation
attestation cadence. Also distinct from
`playbook.dora_ict_risk_selfassess@v1` (the whole-Chapter II ICT risk
management self-assessment roll-up on Articles 6/7/8/10/11): DORA
Chapter V third-party risk is deliberately out of scope for the
Chapter II roll-up, and this playbook is the dedicated Chapter V
discharge.

This walkthrough wires the shipped playbook through all three
reference compile targets (n8n, Temporal, LangGraph) and shows where
each lifecycle stage — onboarding, clause-check, register-entry,
periodic-review, exit-assessment — lands in each. Adapter bodies
(critical-or-important-function register, pre-contractual risk-
assessment rubric, contract repository, Article 30 clause-shape
rubric, register sink, runtime supply-chain-evidence source, exit-
strategy discipline) are the operator's surfaces; every step's logic
is a deterministic primitive under
`content/playbooks/dora_tpr_management/primitives/`, bound through
`core_body`, and the three compiled targets under
`examples/{n8n,temporal,langgraph}/dora_tpr_management/` call it.

> The framework is framework-agnostic by construction. n8n /
> Temporal / LangGraph are *three of three* reference targets;
> the same CACAO source compiles into all of them. Operators
> run whichever target already lives in their stack.

## 1. Why this matters

DORA Chapter V (Articles 28 to 44) places ICT third-party risk
management under the same accountability envelope as the Chapter II
ICT risk management framework: the management body of a financial
entity remains ultimately responsible for the risks the entity carries
through its ICT third-party service providers, and Chapter VII (Arts. 46
to 56) gives supervision to the competent authorities.
The five obligation atoms this playbook operates against are:

- **Art. 28(4)** — pre-contractual risk assessment. Before entering
  a contractual arrangement with an ICT third-party service provider,
  the financial entity assesses the risks the arrangement introduces,
  keyed on function criticality, sub-outsourcing chain, data-location,
  and concentration exposure.
- **Art. 30(2)/(3)** — key contractual provisions. Every ICT third-
  party contract must carry a closed clause set (service description,
  data-processing locations, exit-strategy obligations, audit rights,
  termination rights, sub-contracting conditions, service-level
  descriptions, insolvency and resolution provisions). Article 30(3)
  adds heightened clauses for contracts supporting critical or
  important functions.
- **Art. 28(3)** — register of information. The financial entity
  maintains a register of information on all its contractual
  arrangements with ICT third-party service providers, on the shape
  Commission Implementing Regulation (EU) 2024/2956 (ITS on the
  standard templates for the register of information) fixes.
- **Art. 28(1)(a)** — monitoring cadence. The financial entity
  monitors the ICT third-party risk of its arrangements on a
  documented cadence, so that the register reflects the current
  criticality and current runtime posture, not the position at
  contract signature.
- **Art. 28(8)** — exit strategy. For contracts supporting critical
  or important functions, the financial entity maintains a
  documented exit strategy and discharges it on election, provider
  failure, contractual termination, provider insolvency, or
  regulatory direction.

A financial entity that maintains a per-provider spreadsheet plus a
folder of signed contracts still owes a coherent, dated, replayable
lifecycle when the competent authority asks *how did you decide this
provider was fit for use, where does the current contract carry the
Article 30 clause set, when did you last re-score criticality, and
what is your documented exit posture?* This playbook is that
lifecycle. Wiring the five steps into an orchestration surface that
survives worker restart, records each step as durable evidence, and
closes on a dated exit attestation is the audit-evident discharge of
the Chapter V obligation set; assembling the answer from four
spreadsheets and a mailbox at the request-response deadline is not.

## 2. When to run each step

The lifecycle is not a single-shot workflow: the five steps land on
different cadences and different operator triggers.

- **Onboarding risk assessment.** Fires once per candidate ICT
  third-party service provider, before contract signature. The
  operator's procurement or vendor-onboarding surface enqueues the
  run against `__provider_handle__` and `__function_supported__`.
- **Contractual provisions check.** Fires once per negotiated
  contract instance, before signature. The operator's contract-
  management surface enqueues the run against `__contract_ref__`
  once the counterparty has returned the negotiated draft. Re-runs
  are enqueued on every amendment.
- **Register entry.** Fires immediately after both the risk
  assessment and the clause check have closed successfully. The
  register row is content-addressed against the derived
  `artifact_id`, so a replay of the same window re-emits byte-
  identical bytes — the register is idempotent by construction.
- **Periodic review.** Fires on the operator's documented review
  cadence (`__review_window__`). Article 28(1)(a) fixes the
  monitoring obligation without fixing the interval; typical
  operator practice is quarterly for critical-function providers
  and annually for the remainder. A review is also enqueued on
  material change signalled by the operator's contract-management
  surface (amendment, sub-outsourcing declaration, function
  reassignment) and on drift signalled by the runtime supply-
  chain-evidence stream (a `watch` or `confirmed_compromise`
  verdict from `playbook.supply_chain_security@v1` against the
  provider handle).
- **Exit assessment.** Runs every cycle, after the review. It
  attests whether the Art. 28(8) exit strategy is ready (for a
  critical or important function it is required, and its gaps are
  listed), and records an exit only when the entity sets
  `__exit_trigger__`. Never invoked from the review: the review
  identifies Art. 28(7) termination grounds and sets
  `exit_decision_due`, and the decision stays with the entity's
  governance.

The workflow is idempotent against the derivation inputs at each
step: two register-entry runs on the same
`(workflow_id, execution_id, captured_at)` triple re-derive an
identical `__register_row_id__`, byte-identical across compile
targets, and the same holds for `__exit_attestation_id__` on the
exit-assessment step (§ 9). The two steps take separate instants,
`__register_captured_at__` and `__exit_captured_at__`, so the row and
the attestation never share an identifier.

## 3. Source of truth

```
content/playbooks/dora_tpr_management/
├── README.md                    # workflow-local overview and status
├── playbook.cacao.json          # canonical CACAO v2 source (playbook.dora_tpr_management@v1)
└── mappings.yaml                # outbound OSCAL / OCSF / DORA overlay

content/mappings/dora/
├── article-19-and-28.yaml       # dora:art-28-third-party-register inbound anchor
└── article-30.yaml              # dora:art-30-contractual-clauses (Art. 30 axis)
```

The CACAO source is canonical. The five-step lifecycle (one `start`,
five `action` steps, one `end`) is the deterministic policy the
playbook *means*. The three worked examples under
`examples/{n8n,temporal,langgraph}/dora_tpr_management/` are the same
playbook compiled into three orchestrator idioms. The dated register
row and the dated exit attestation each execution emits are anchored
by a target-agnostic `artifact_id` derivation so a replay under a
different target produces byte-identical bytes (§ 9).

The G-01 traceability anchor for this workflow closes here: the
ROADMAP entry `F-WF-DORA-TPR` names this cookbook, the shipped CACAO
source, the compiled targets, and the outbound overlay as the
deliverables that discharge DORA Chapter V third-party risk on the
content axis.

## 4. CACAO topology

The workflow is a linear five-step lifecycle. Each action step binds
a deterministic primitive through `core_body` in its SecOps-NG
extension and carries the matching `secops-ng-primitive` command,
plus the reference bundles pinning the control anchors and the OCSF
telemetry class each step reads or emits.

| Step suffix | Step | Primitive | What it fixes |
|---|---|---|---|
| `…000001` | dora_tpr_management_start | — | edge wiring only |
| `…000002` | onboarding risk assessment | `assessment.assess_onboarding_risk` | criticality read from the function register (binary, never scored; an unlisted function refused); the Art. 28(4)(b), (d), (e) and 28(5) preconditions blocking; the Art. 29 concentration findings for a critical or important function |
| `…000003` | contractual provisions check | `provisions.check_contractual_provisions` | Art. 30(1) and 30(2)(a)–(i) for every arrangement, 30(3)(a)–(f) for a critical or important function, clause by clause; delegation only for a microenterprise's 30(3)(e)(i) |
| `…000004` | register entry | `register.compose_register_entry` | the Art. 28(3) register row for every arrangement, compliant or not, joined to the assessment and the check it was composed from |
| `…000005` | periodic review | `review.review_arrangement` | criticality re-read, the worst runtime supply-chain verdict, material changes, and the Art. 28(7) termination grounds identified, never acted on |
| `…000006` | exit assessment | `exit.compose_exit_assessment` | Art. 28(8) exit readiness attested every cycle; an exit recorded with its basis only when the entity invokes one |
| `…000007` | dora_tpr_management_end | — | edge wiring only |

Sequencing is `on_completion` end-to-end, with no conditional
branching at the workflow layer. Preconditions not met or an absent
clause do not branch: the register row is still composed, with the
failures on it, because Art. 28(3) asks for a register of *all*
arrangements. A termination ground at the review does not invoke an
exit: it sets `exit_decision_due`, and the exit step records an exit
only when the entity sets `__exit_trigger__`.

## 5. Playbook variables

The contract has 37 variables: 22 adapter inputs, one envelope per
step, and the identifiers extracted from those envelopes at the
adapter seam. Lists ride as JSON strings because CACAO has no list
type; the adapter decodes them. Each variable's description in
`playbook.cacao.json` is the reference; this table groups them.

| Step | Adapter inputs | Envelope | Extracted |
|---|---|---|---|
| onboarding risk assessment | `__provider_handle__`, `__function_supported__`, `__function_register__` (JSON list), `__provider_profile__`, `__existing_arrangements__` (JSON list), `__supervisory_conditions_met__` (boolean), `__due_diligence_ref__`, `__conflicts_of_interest__`, `__information_security_standards__` (JSON list), `__assessed_at__` | `__risk_assessment__` | `__risk_assessment_ref__`, `__criticality_determination__` |
| contractual provisions check | `__contract_ref__`, `__contract_clauses__`, `__microenterprise__` (boolean), `__provisions_checked_at__` | `__provisions_check__` | `__clause_check_ref__` |
| register entry | `__workflow_id__`, `__execution_id__`, `__register_captured_at__` | `__register_row__` | `__register_row_id__` |
| periodic review | `__review_window__`, `__runtime_supply_chain_evidence__` (JSON list), `__material_changes__` (JSON list), `__provider_breaches__` (JSON list), `__supervision_impeded__` (boolean), `__reviewed_at__` | `__periodic_review__` | `__periodic_review_ref__` |
| exit assessment | `__exit_strategy__` (unset when there is none), `__exit_trigger__` (unset on a readiness-only cycle), `__exit_captured_at__` | `__exit_assessment__` | `__exit_attestation_id__` |

Later steps read earlier envelopes, not the extracted identifiers: the
provisions check reads `__risk_assessment__`, the register entry both
envelopes, the review and the exit assessment `__register_row__`, and
the exit assessment `__periodic_review__` too. Each primitive checks
that the envelopes it joins belong together.

Criticality is binary, as DORA's is: `__criticality_determination__`
is `critical_or_important` or `not_critical_or_important`, read from
`__function_register__` (Art. 3(22), Art. 28(4)(a)). The framework
does not grade providers into buckets; what the entity weighs beyond
the register (concentration, substitutability, subcontracting) is
recorded as Art. 29 findings, not folded into the determination.

The exit trigger vocabulary is the Regulation's: the four Art. 28(7)
grounds (`significant_breach`, `material_change`,
`ict_risk_weakness`, `supervision_impeded`), the Art. 28(8) risks
(`provider_failure`, `service_deterioration`), and
`operator_election`.

## 6. Adapter-bound surfaces

Seven operator-owned surfaces sit behind adapter shims in the
lifecycle. The framework describes the CACAO contract each surface
writes into; it does not ship the surface.

### 6.1 Critical-or-important-function register

`onboarding risk assessment` and `periodic review` read the
operator's register of functions, each marked critical or important
or not under DORA Article 3(22), as `__function_register__`. A
function the register does not list is refused, not defaulted; the
operator's governance surface authors and maintains the register.

### 6.2 Pre-contractual assessment inputs

`onboarding risk assessment` reads what the entity has established
about the provider (`__provider_profile__`: establishment, service
and data locations, substitutability, closely connected providers,
subcontracting) and its own determinations: supervisory conditions
met, due diligence, conflicts of interest assessed, information
security standards named. The primitive records which Art. 28(4) and
28(5) preconditions block and which Art. 29 findings apply; it fixes
no threshold, and whether to contract stays the entity's decision.

### 6.3 Contract repository

`contractual_provisions_check` reads the negotiated ICT third-party
contract instance (`__contract_ref__`) against the operator's contract
repository. The framework declares the read-only contract; the store
may be a document-management system, an S3-compatible object store on
EU sovereign infrastructure, a contract-lifecycle-management platform
export surface, or a git repository of signed PDFs. What the framework
requires is that the reference resolves to a durable, addressable
contract artifact for the negotiation instance being verified.

### 6.4 Reading the contract against Article 30

`contractual provisions check` takes the contract read clause by
clause as `__contract_clauses__`: a status for each Art. 30 clause id,
`present`, `present_with_deviation` (with the deviation's reference)
or `absent`. Reading the document and assigning those statuses is the
operator's work, by a reviewer or a contract-analysis tool; the
primitive holds the clause set to the Article and decides which
clauses are required from the criticality the assessment determined.

### 6.5 Register sink

`register_entry` publishes the emitted register row into the
operator's evidence store as the durable Article 28 register-of-
information artifact. The row shape follows Commission Implementing
Regulation (EU) 2024/2956 (ITS on the standard templates for the
register of information); the operator's sink typically is the same
evidence store other Chapter II / V evidence lands in, though the
per-authority submission surface (where the register is periodically
handed to the competent authority) sits downstream.

### 6.6 Runtime supply-chain-evidence source

`periodic review` reads the verdicts
`playbook.supply_chain_security@v1` has emitted on
`__provider_handle__` since the last review, as
`__runtime_supply_chain_evidence__`. The join key is the
provider handle: because both playbooks share the same
`provider.<id>@v<n>` vocabulary (F-CP-03 dependencies surface), no
re-canonicalisation is needed. A `watch` or `confirmed_compromise`
verdict from the runtime stream re-enters the DORA register on this
join.

### 6.7 Exit-strategy discipline

`exit assessment` reads the entity's exit strategy for the
arrangement as `__exit_strategy__`: the plan, when it was last tested
and reviewed against the declared period, the alternatives, and the
transition plan and contingency references. The attestation it emits
lands in the operator's evidence store, typically beside the register
row; the exit plan itself stays on the operator's exit-plan surface.

## 7. Regulatory anchors

**DORA — Regulation (EU) 2022/2554.** The regulation prescribes the
Chapter V ICT third-party risk management surface, the Article 28
register-of-information obligation, the Article 30(2)/(3) closed
clause set, and the competent authority's supervision the lifecycle
discharges into. Inbound anchors live under `content/mappings/dora/`:

- `content/mappings/dora/article-19-and-28.yaml` carries the
  `dora:art-28-third-party-register` atom that backlinks
  `playbook.dora_tpr_management@v1` (alongside
  `playbook.contractual_obligations_tracker@v1` and
  `playbook.supply_chain_security@v1`) for the Article 28 register
  discipline.
- `content/mappings/dora/article-30.yaml` carries the
  `dora:art-30-contractual-clauses` atom that backlinks
  `playbook.dora_tpr_management@v1` and
  `playbook.contractual_obligations_tracker@v1` for the Article 30
  closed clause set.

**OSCAL controls** — from
[`content/playbooks/dora_tpr_management/mappings.yaml`](../../content/playbooks/dora_tpr_management/mappings.yaml):

- **SR-3** *(Supply Chain Controls and Processes)* — anchors the
  playbook end-to-end as the supply-chain controls-and-processes
  capability. SR-3 requires the organisation to establish a process
  for identifying and addressing weaknesses or deficiencies in the
  supply chain elements and processes, employ acquisition strategies
  and contract tools, and document supply-chain processes. The DORA
  Chapter V lifecycle composes the pre-contractual risk assessment,
  the Article 30 clause-presence check, the Article 28 register row,
  the periodic-review cycle, and the Article 28(8) exit-strategy
  attestation into one closed operator-side process.
- **SR-6** *(Supplier Assessments and Reviews)* — covers the
  onboarding-risk-assessment, contractual-provisions-check, periodic-
  review, and exit-assessment steps. SR-6 demands the organisation
  assess and review the supply-chain-related risks associated with
  suppliers and the services they provide, at a defined frequency.
  The DORA Article 28(1)(a) monitoring cadence, the Article 28(4)
  pre-contractual risk assessment, and the Article 28(8) exit-strategy
  discipline are the DORA-specific discharge of the same SR-6
  assessment-and-review discipline, narrowed to the ICT third-party
  service provider surface financial entities are obligated against.

**MITRE D3FEND v1.0.0** — no per-step D3FEND pin. The DORA Chapter V
contract-lifecycle steps are governance-side disciplines (pre-
contractual risk assessment, clause-presence check, register-row
composition, periodic review, exit-strategy attestation) rather than
defensive-technique discharges against the operator's deployed estate.
D3FEND v1.0.0 does not currently carry a third-party-governance
technique atom that matches these steps without stretching the
taxonomy; a subsequent extension may lift `D3-OAM` (Operational
Activity Mapping) onto the periodic-review drift-detection slice
once a documented mapping is authored upstream.

**OCSF v1.3.0** — one class binding. **API Activity** (class_uid
6003, category Application Activity), direction `both`. Consumed at
the onboarding-risk-assessment step (reads against the critical-or-
important-function register and the pre-contractual rubric), the
contractual-provisions-check step (reads against the contract
repository), and the periodic-review step (reads against the register
sink for the standing row plus the runtime supply-chain-evidence
stream). Emitted at the register-entry step (write call publishing
the Article 28 register row) and the exit-assessment step (write call
publishing the dated Article 28(8) exit-strategy attestation).

**Commission Implementing Regulation (EU) 2024/2956** — the ITS on
the standard templates for the register of information. The register-
entry step composes rows on the shape this ITS fixes; the operator's
evidence-store sink retains them as the durable Article 28 record and
the operator's supervisory-reporting surface aggregates them for
periodic submission to the competent authority.

## 8. Per-target hand-off

All three compilers read the same bound steps. n8n compiles them into
a linear workflow (`manualTrigger`, five Code nodes, `noOp`);
Temporal into a workflow with five activities whose bodies call the
primitives; LangGraph into a `StateGraph` whose five tools call them.

### 8.1 n8n — Code nodes over the five-step lifecycle

`examples/n8n/dora_tpr_management/workflow.n8n.json` carries one
`manualTrigger`, five `n8n-nodes-base.code` nodes and a `noOp`
terminal. Node ids preserve the CACAO step ids. Each Code node
imports its primitive and binds the step's envelope to the call. The
operator feeds the adapter inputs of § 5, decodes the JSON-list
inputs, extracts the identifiers from each envelope, and connects the
register and exit-attestation sinks.

To regenerate the compiled workflow artifact from the repo root:

```sh
./examples/n8n/dora_tpr_management/regenerate.sh
```

### 8.2 Temporal — activities over the five-step lifecycle

`examples/temporal/dora_tpr_management/workflow.temporal.py` carries
one activity per action step; each activity body imports and calls
its primitive. The workflow's `run` method still leaves control flow
to the integrator, as it does for every playbook: it raises
`NotImplementedError` until the integrator chains the activities and
supplies the adapter inputs. `execution_id` and the two capture
instants come from workflow inputs, not from the clock inside an
activity, so a history replay re-derives the same identifiers.

```sh
./examples/temporal/dora_tpr_management/regenerate.sh
```

### 8.3 LangGraph — nodes and state over the five-step lifecycle

`examples/langgraph/dora_tpr_management/graph_spec.json` carries the
topology as a target-neutral GraphSpec (no conditional edges for this
linear playbook); `state_bindings.py` emits the `TypedDict` state and
one `@tool` per action step whose body calls the primitive, plus the
agentic-extension hook, which raises `NotImplementedError` until an
integrator supplies one. An LLM-assisted reviewer attached there can
supplement a step, for example by drafting the narrative around an
assessment's findings; it does not replace the primitive's result.

The GraphSpec `nodes` array carries the five action step ids; start
and end sentinels are pinned through `entry` and `end_sentinel`. The
audit-mirror sibling `_audit_mirror.py` (see
[`docs/observability/audit-mirror.md`](../observability/audit-mirror.md))
carries the OTel-free durable audit trail on LangGraph runs where the
operator has not wired an OTLP collector.

```sh
./examples/langgraph/dora_tpr_management/regenerate.sh
```

## 9. Byte-parity across compile targets — the G-03 invariant

The register row emitted at `register_entry` and the exit attestation
emitted at `exit_assessment` are each anchored by a deterministic
`artifact_id` derivation:

```
artifact_id = SHA-256(workflow_id | execution_id | captured_at)
```

The input is UTF-8, with single pipe separators and no surrounding
whitespace, and the `compile_target` is **deliberately not part of
the input**. A replay of the same
`(workflow_id, execution_id, captured_at)` triple under n8n,
Temporal, or LangGraph produces byte-identical register-row bytes and
byte-identical exit-attestation bytes.

Concretely, across the three targets:

- **n8n** — the register-entry and exit-assessment Code nodes read
  `execution_id` from `__execution_id__` and the instants from
  `__register_captured_at__` and `__exit_captured_at__`. The
  derivation is in the primitive, not in the node, so re-executions
  and n8n version changes do not drift the hash.
- **Temporal** — the register-entry and exit-assessment activities
  read `execution_id` as the Temporal workflow-run id and
  `captured_at` from a workflow-local timestamp threaded through the
  activity call, not from `datetime.utcnow()` inside the activity
  body. A history-replay re-derives the identical hash.
- **LangGraph** — the register-entry and exit-assessment tools read
  `execution_id` from the LangGraph thread/checkpoint id and
  `captured_at` from state, not from `time.time()` inside the tool
  body. A checkpoint reload re-derives the identical hash.

The reason for the target-agnostic anchor is regulatory, not
stylistic. The supervisory posture is a posture about the
*financial entity's register-of-information and exit-strategy
discipline*, not about the *orchestrator that runs the workflow*. A
financial entity that migrates from n8n to Temporal (or runs two
provider populations concurrently on different targets during a
migration) must be able to consolidate their register and their
exit-attestation ledger without dedup drift; the framework refuses
the drift-shape by construction.

## 10. Exporting results as supervisory-reporting evidence

Under DORA Art. 28(3) the financial entity makes the full register of
information, or the sections asked for, available to the competent
authority on request, reports at least yearly on new arrangements, and
informs it in a timely manner of a planned arrangement on a critical or
important function. Fields on the emitted register row and
exit attestation are the supervisory-facing surface:

- **`provider_handle`** (register row + exit attestation) — the
  stable operator-side identifier. Supervisory correspondence quotes
  this reference so the financial entity's response can be joined
  against the ITS-shape register aggregation submitted to the
  competent authority.
- **`function_supported`** and **`critical_or_important`** (register
  row) — the function the provider supports and whether it is critical
  or important, with `notify_competent_authority` carrying the duty to
  inform the authority of a planned arrangement on such a function.
- **`provisions_compliant`**, **`absent_clauses`** and
  **`deviating_clauses`** (register row) — the Art. 30 check rolled
  up: compliant only when no required clause is absent, deviations
  listed either way.
- **`exit_ready`**, **`gaps`**, **`exit_trigger`** and
  **`attestation_id`** (exit attestation) — the Art. 28(8) readiness
  and its gaps every cycle, the basis of an exit when one was invoked,
  and the attestation's content-addressed identifier.

The register row and the exit attestation are the audit-evident
artifacts retained on the operator's evidence store. Wiring them into
the competent-authority-facing envelope is a financial-entity
responsibility: the framework does not ship the per-authority
submission channel (each national competent authority under DORA
publishes its own reporting portal, submission format, and reference-
number allocation, and the ITS on the register of information fixes
the aggregation shape rather than the per-authority handoff). What
the framework produces is the canonical, dated, byte-deterministic
record the entity's submission wraps.

The `clause_incomplete`-flagged register rows are the leading signal
for the operator's contract-renegotiation surface, which lives
upstream of the playbook in the operator's ICT risk management
framework. Analogously, the `criticality`-threshold crosses surfaced
by `periodic_review` are the leading signal for the operator's exit-
plan surface. Neither drives the exit decision automatically — exit
stays on the operator per Article 28(8) — but both are the durable
inputs the governance surface reads against.

## 11. Playbook chain — where dora_tpr_management sits

The five-step lifecycle interacts with several sibling playbooks on
the operator's substrate. The interactions are documented at the
CACAO source and in `mappings.yaml`, and are worth calling out in a
cookbook context so a reader can situate the workflow:

- **`playbook.supply_chain_security@v1` — runtime supply-chain-signal
  spine.** The `periodic_review` step joins against the runtime
  supply-chain-evidence stream this playbook emits against the
  provider handle. A `watch` or `confirmed_compromise` verdict on the
  runtime stream re-enters the DORA register on this join. The two
  playbooks are separate: `supply_chain_security` is the runtime
  spine anchored on NIS2 Art. 21(2)(d); `dora_tpr_management` is the
  contract-lifecycle spine anchored on DORA Chapter V. They share the
  `provider.<id>@v<n>` handle vocabulary (F-CP-03) so the join is
  clean.
- **`playbook.contractual_obligations_tracker@v1` — per-obligation
  clause-attestation cadence.** The `contractual_provisions_check`
  step is the DORA-specific Article 30(2)/(3) clause-presence check at
  the contract-onboarding boundary; the ongoing per-obligation
  re-attestation cadence across every declared contractual obligation
  (regardless of counterparty type) is delegated to the
  `contractual_obligations_tracker` playbook. The DORA
  `dora:art-30-contractual-clauses` inbound atom backlinks both.
- **`playbook.dora_ict_risk_selfassess@v1` — whole-Chapter II ICT
  risk management roll-up.** DORA Chapter V (third-party risk) is
  deliberately out of scope for the Chapter II self-assessment
  roll-up; the two playbooks are the Chapter II discharge and the
  Chapter V discharge respectively. A financial entity discharges
  both on their respective cadences into the same supervisory
  envelope.
- **`playbook.incident_management@v1` — DORA Article 19 major-
  incident reporting.** A material ICT-related incident against a
  third-party provider re-enters `periodic_review` on the operator's
  material-change surface; the incident report itself is a distinct
  Chapter III discharge and stays outside this workflow.
- **The operator's ICT risk management framework under Article 6.**
  The pre-contractual rubric, the criticality vocabulary, the
  clause-shape rubric, the review-cadence declaration, and the
  exit-strategy discipline are all authored under the framework the
  Chapter II lifecycle documents. The playbook applies them; it does
  not author them.

## 12. What this cookbook deliberately does not cover

- **The evidence-store schema.** The per-record shape, indexing,
  and retention posture are operator-owned. The framework describes
  the read/write contract and the per-record attribution invariant;
  it does not ship the store.
- **The decision to contract or to exit.** The assessment records
  which preconditions block and which Art. 29 findings apply; the
  review identifies termination grounds. Both decisions stay with the
  entity's governance.
- **Reading the contract.** The Art. 30 clause set is fixed by the
  primitive; assigning each clause its status from the document is the
  operator's reviewer or tool.
- **The periodic-review cadence.** Article 28(1)(a) fixes the
  monitoring obligation; the operator's declared interval (typically
  quarterly for critical-function providers, annually for the
  remainder) lives in the operator's continuous-monitoring
  documentation.
- **The exit-strategy documentation.** Article 28(8) fixes the
  discipline; the transition-of-service plan, alternative-provider
  identification, and contractual-termination artifacts sit
  downstream of the emitted exit attestation on the operator's exit-
  plan surface.
- **The competent-authority submission channel.** Each national
  competent authority under DORA publishes its own
  submission surface (per-authority form, per-authority reference-
  number allocation, per-authority channel of record). The framework
  produces the register row and the exit attestation; the entity
  wraps them into the per-authority envelope.
- **The Article 29 entity-level concentration-risk assessment.**
  Article 29 is a distinct whole-portfolio concentration surface (the
  operator's whole-book view of concentration risk across every
  provider), not the per-provider onboarding view this playbook
  covers. A sibling playbook may lift Article 29 once the whole-
  portfolio scope is authored.
- **Articles 31–44 — Union oversight of critical ICT third-party
  service providers.** These articles govern ESA / Lead Overseer
  actions against critical ICT third-party service providers
  themselves and are not the operational object of an operator-side
  playbook.
- **The GDPR Article 28 data-processor arrangement axis.** GDPR
  Article 28 (data-processor arrangements) sits inside ICT third-
  party contracts where personal data is processed but is a distinct
  obligation surface discharged by a sibling GDPR-axis mapping
  closure. Cross-pinning this DORA playbook onto GDPR Art. 28 would
  conflate the DORA financial-entity ICT-service-provider surface
  with the GDPR data-processor surface.

## 13. Community contribution

Improvements to this walkthrough — clarifications, worked examples,
additional regulatory-reference tightening — are welcome via the
community contribution flow described in
[`CONTRIBUTING.md`](../../CONTRIBUTING.md). The CACAO source, the
compiled examples, and the byte-parity goldens are the source of
truth; the cookbook is the connective narrative and evolves as the
playbook set around it evolves.

## 14. References

- OASIS CACAO v2.0 specification.
- DORA — Regulation (EU) 2022/2554, Chapter V (Articles 28 to 44),
  ICT third-party risk management; Article 28 general principles for
  the use of ICT third-party service providers (register of
  information, pre-contractual risk assessment, criticality, sub-
  outsourcing, exit strategy); Article 30 key contractual provisions.
- Commission Implementing Regulation (EU) 2024/2956 — ITS on the
  standard templates for the register of information under DORA
  Article 28(9).
- NIST SP 800-53 Rev. 5 — SR-3 (Supply Chain Controls and
  Processes), SR-6 (Supplier Assessments and Reviews).
- OCSF v1.3.0 — API Activity (class_uid 6003) event class.
