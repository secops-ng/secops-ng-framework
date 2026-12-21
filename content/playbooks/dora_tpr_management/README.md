# dora_tpr_management

`stable` CACAO v2 playbook operationalising **DORA Chapter V ICT
third-party risk management** for an EU financial entity. Anchored on
Regulation (EU) 2022/2554 **Article 28** (general principles for the
use of ICT third-party service providers — the register of
information, pre-contractual risk assessment, criticality
determination, sub-outsourcing surface, and exit-strategy discipline)
and **Article 30** (key contractual provisions — the closed clause set
every ICT third-party contract must carry).

Status: **stable**. Each of the five action steps binds a deterministic
primitive under `primitives/` through `core_body`. See Status below.

## Status

`maturity: stable`, `content_version` 1.0.0. All five action steps
bind a deterministic primitive under `primitives/` through `core_body`,
each executed directly by
`tests/playbooks/dora_tpr_management/test_primitives.py`, and the three
reference targets emit those calls. The graduation checklist recomputes
green: tier A, 5 of 5 real bindings, zero placeholder bodies, zero blank
predicates, zero schema errors, zero predicted n8n TODOs.

| Step | Primitive |
|---|---|
| onboarding risk assessment | `assessment.assess_onboarding_risk` |
| contractual provisions check | `provisions.check_contractual_provisions` |
| register entry | `register.compose_register_entry` |
| periodic review | `review.review_arrangement` |
| exit assessment | `exit.compose_exit_assessment` |

Decisions the primitives fix, each against the text of Regulation (EU)
2022/2554:

- **Criticality is read, not scored.** Whether the arrangement covers
  ICT services supporting a critical or important function (Art. 28(4)(a),
  Art. 3(22)) is looked up in the operator's function register. DORA's
  distinction is binary, so the determination is `critical_or_important`
  or `not_critical_or_important`; a function the register does not list
  is refused.
- **Four preconditions block.** Supervisory conditions not met
  (Art. 28(4)(b)), no due diligence (Art. 28(4)(d)), conflicts of
  interest not assessed (Art. 28(4)(e)), and no information security
  standard (Art. 28(5)). Whether to contract stays the entity's decision;
  the assessment records why the preconditions are not met.
- **Concentration is weighed for a critical or important function**
  (Art. 29): a provider not easily substitutable, other such arrangements
  with the same or a closely connected provider, subcontracting
  permitted, a subcontractor or provider established outside the EU and
  the EEA, and a chain longer than one tier. A planned arrangement on such
  a function owes the competent authority notice (Art. 28(3), fifth
  subparagraph).
- **The clause set is Art. 30, point by point.** Art. 30(1) and the nine
  elements of Art. 30(2) for every arrangement; Art. 30(3)(a)-(f), with
  the four monitoring rights of point (e) separately, for a critical or
  important function. Each clause is present, present with a recorded
  deviation, or absent; `delegated` is accepted only for the access,
  inspection and audit rights of a microenterprise, under the derogation
  in Art. 30(3). A required clause with no status is refused.
- **Every arrangement is registered** (Art. 28(3)), compliant or not, with
  its criticality, preconditions and absent clauses on the row. Mapping
  the row onto the standard templates of Commission Implementing
  Regulation (EU) 2024/2956 is the register sink's work.
- **The review identifies termination grounds and never acts on them.**
  It re-reads criticality (a function that became critical or important
  owes the competent authority notice), records the worst runtime
  supply-chain verdict or `no_runtime_drift`, and lists the Art. 28(7)
  circumstances that occurred: a significant breach (a), a material change
  the entity deems capable of altering performance (b), a
  `confirmed_compromise` verdict read as evidenced weakness in the
  provider's ICT risk management (c), and supervision impeded (d).
- **The exit step runs every cycle.** Without a trigger it attests the
  Art. 28(8) exit strategy's readiness for a critical or important
  function: a tested and reviewed plan within the operator's declared
  period, alternative solutions, a transition plan, contingency measures,
  and the Art. 30(3)(f) transition period in the contract. A trigger names
  its Art. 28(7) or 28(8) basis, or the entity's own election.

The wire binds them, and replaces the SKELETON's contract with what the
primitives implement:

- **Criticality is binary.** `__criticality_determination__` is
  `critical_or_important` or `not_critical_or_important`, read from
  `__function_register__`; the SKELETON's operator buckets are gone.
- **The exit trigger is the Regulation's.** The four Art. 28(7)
  grounds, the two Art. 28(8) risks, or `operator_election`; unset on a
  readiness-only cycle, and the exit step runs every cycle.
- **The clause set is Art. 30's**, read from `__contract_clauses__`
  clause by clause, and the review reads the register row rather than
  re-running the clause check.
- **The contract has 37 variables**: 22 adapter inputs, one envelope
  per step, and the five identifiers plus the criticality extracted
  from those envelopes at the adapter seam. Lists ride as JSON strings
  because CACAO has no list type. The register row and the exit
  attestation take separate instants (`__register_captured_at__`,
  `__exit_captured_at__`), so they never share an identifier.

## Scope boundary

This playbook is the **contract-lifecycle third-party governance
spine** the DORA register anchors. It composes against the following
sibling playbooks without absorbing their scope:

- **`playbook.supply_chain_security@v1`** — the runtime
  supply-chain-signal spine (SBOM correlation, supplier-attestation
  lookup, per-execution supply-chain-evidence emission). Anchors on
  NIS2 Article 21(2)(d), not DORA. The `periodic_review` step of this
  playbook reads the runtime supply-chain-evidence stream on the
  provider handle so a `watch` or `confirmed_compromise` verdict from
  the runtime workflow re-enters the DORA register.
- **`playbook.contractual_obligations_tracker@v1`** — the per-obligation
  clause-attestation cadence across every declared contractual
  obligation regardless of counterparty type. The `contractual_provisions_check`
  step of this playbook is the DORA-specific Article 30(2)/(3)
  clause-presence check at the contract-onboarding boundary; the
  ongoing per-obligation re-attestation cadence is delegated to the
  contractual_obligations_tracker playbook.
- **`playbook.dora_ict_risk_selfassess@v1`** — the whole-Chapter II
  ICT risk management self-assessment roll-up (Articles 6/7/8/10/11).
  DORA Chapter V (third-party risk) is out of scope for that roll-up
  by construction; this playbook is the dedicated Chapter V discharge.

## Contents

- `playbook.cacao.json` — the CACAO v2 artifact
  (`playbook.dora_tpr_management@v1`): five action steps, each bound to
  its primitive, linear from `onboarding risk assessment` to
  `exit assessment`.
- `primitives/` — the five deterministic primitives the steps bind.
- `mappings.yaml` — outbound playbook-mappings overlay: the OSCAL
  `SR-3` (Supply Chain Controls and Processes) and `SR-6` (Supplier
  Assessments and Reviews) anchors and the OCSF API Activity class.

## Compile targets

`compile_targets` declares `[n8n, temporal, langgraph]`. The compiled
examples under `examples/{n8n,temporal,langgraph}/dora_tpr_management/`
call the primitives: five n8n Code nodes, five Temporal activity
bodies, five LangGraph tools. The cookbook walkthrough is
[`docs/cookbook/dora_tpr_management.md`](../../../docs/cookbook/dora_tpr_management.md).

## Regulatory anchors

| Step (playbook axis)              | Clause                                    |
| --------------------------------- | ----------------------------------------- |
| Pre-contractual risk assessment   | DORA Article 28(4), 28(5) and 29          |
| Contractual provisions check      | DORA Article 30(1), 30(2) and 30(3)       |
| Register-of-information entry     | DORA Article 28(3); Commission ITS 2024/2956 |
| Periodic review + drift detection | DORA Article 28(3) and 28(7)              |
| Exit-strategy attestation         | DORA Article 28(8)                        |

The inbound atoms that name this playbook are
`dora:art-28-third-party-register` in
[`content/mappings/dora/article-19-and-28.yaml`](../../mappings/dora/article-19-and-28.yaml)
and the Art. 30 atom in
[`content/mappings/dora/article-30.yaml`](../../mappings/dora/article-30.yaml).

## Operator integration notes

The operator supplies the adapter inputs and the sinks; the primitives
hold the rules:

- **Function register** — the operator's register of functions, each
  critical or important or not under DORA Article 3(22). Read at
  onboarding and again at every review.
- **What the entity knows about the provider** — establishment,
  service and data locations, substitutability, closely connected
  providers, subcontracting, and its own Art. 28(4) determinations.
- **The contract read against Art. 30** — a status per clause, from
  the operator's reviewer or contract-analysis tool.
- **Register sink** — the evidence store the register row is published
  to; mapping it onto the register of information templates of
  Implementing Regulation (EU) 2024/2956 happens there.
- **Review inputs** — the runtime supply-chain verdicts, material
  changes, provider breaches and whether supervision is impeded.
- **Exit strategy** — the entity's plan for the arrangement and its
  test and review dates; the exit step attests its readiness every
  cycle.

Third-party risk on the DORA Chapter V surface is a governance
infrastructure discipline for EU financial operators: the register,
the pre-contractual assessment, the clause set, the review cadence,
and the exit discipline form one closed lifecycle the regulator
audits end-to-end. This playbook is the operator's agentic spine
against that lifecycle, not a vendor-selection tool.

## Sources

- OASIS CACAO v2.0 specification.
- DORA — Regulation (EU) 2022/2554, Chapter V (Articles 28–44), ICT
  third-party risk management.
- DORA — Regulation (EU) 2022/2554, Article 28, general principles
  for the use of ICT third-party service providers.
- DORA — Regulation (EU) 2022/2554, Article 30, key contractual
  provisions.
- Commission Implementing Regulation (EU) 2024/2956 — ITS on the
  standard templates for the register of information.
- NIST SP 800-53 Rev. 5 — SR-3 (Supply Chain Controls and Processes),
  SR-6 (Supplier Assessments and Reviews).
- OCSF v1.3.0 — API Activity (class_uid 6003) event class.
