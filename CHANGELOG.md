# Changelog

All notable changes to the SecOps-NG framework are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- **`alert_triage` says where every value it reads comes from.** Eight
  variables were read by bindings while the playbook declared no source
  for them. `__subject_ref__` and `__asset_ref__` are now extracted
  from the validated payload, which carries them on both source shapes.
  `__detection_rule_id__`, `__classification__`, `__detection_class__`,
  `__detection_severity__`, `__asset_context__` and
  `__correlates_open_case__` are declared `external`: the operator's
  adapter and enrichment supply them, and the descriptions say which
  shape carries which. The test suite now runs the playbook on exactly
  its declared inputs, on both shapes. The workflow graph and the
  bindings are unchanged. The compiled examples change in variable
  descriptions, the content version (1.1.0 to 1.2.0), and the n8n
  card's list of inputs the trigger expects, which gains the six.
- **SecOps-NG data moves into CACAO 2.0 extension slots.** Every
  canonical playbook, and the `_template`, now declares the SecOps-NG
  extension in `extension_definitions` and carries its SecOps-NG payload
  under that id in `playbook_extensions` and each step's `step_extensions`
  (the slots CACAO defines for such data) instead of under a private
  `x_secops_ng` key. This does not make the bindings survive CACAO
  Roaster: a live check found that its export drops extension data it does
  not define as well, so Roaster stays a viewer, not an editor (#1035).
  The payload is unchanged; only its location moved, and every compiled artifact is byte-identical (only
  the CACAO mirrors change). All 49 documents now pass the official schema
  with zero errors under the strict 2020-12 reading too, and the
  conformance ratchet gates on that reading; the Draft-07 reading must stay
  at zero as well. The parser still reads the legacy `x_secops_ng`
  placement for one more release. Code and tests that read a raw playbook
  must use `secops_extension()` rather than indexing `x_secops_ng`.
- **Every canonical playbook now passes the official OASIS CACAO 2.0
  schema.** The 112 unbound action steps (all in experimental or draft
  playbooks) carry one `manual` command whose text is the step's
  description, completing the agents-and-commands representation. The
  conformance baseline is all zeros and the test suite states the floor as
  zero. Compiled output for stable playbooks is unchanged; for experimental
  and draft playbooks the n8n workflows keep their contract nodes with an
  updated note, and the Temporal modules gain the human-in-the-loop
  signal and query scaffolds the emitter has always produced for `manual`
  commands.
- **Switch cases are single step identifiers.** The four playbooks with a
  `switch-condition` step (`alert_triage`, `cryptographic_controls`,
  `phishing_triage`, `vuln_intake`) now write `cases` as case value → one
  step identifier, the shape CACAO 2.0 defines. The n8n and LangGraph
  emitters accept the previous one-element-list form for one more release
  and compile both identically; the list form is rejected after that.
- **Variable values are strings.** `threat_intel_ingest`'s confidence
  threshold is `"70"` rather than `70`; `content-model/playbook.schema.json`
  now requires `value` to be a string or `null`, as CACAO does. The n8n
  emitter coerces integer and float strings back into numbers for its typed
  trigger slots, so compiled output is unchanged.
- **`spec_version` is now `"cacao-2.0"`** on every canonical playbook, the
  `_template`, the content-model examples and the worked-example mirrors.
  The official OASIS CACAO 2.0 JSON schema enumerates that literal; the
  previous `"2.0"` failed it on all 49 documents. `content-model/playbook.schema.json`
  now requires the `cacao-2.` prefix. Consumers that compared the field to
  `"2.0"` must update; the compilers carry the value through unchanged.
- **If-condition branches are `on_true` / `on_false`.** The 18 if-condition
  steps across 14 canonical playbook documents named their branches
  `on_success` / `on_failure`, which CACAO 2.0 defines on every step as the
  step's own execution outcome; the official schema requires `on_true`. The
  parser accepts both spellings on conditional steps for one more release,
  maps them onto the same AST fields, and rejects a step carrying both — so
  every emitter's output is unchanged. Compiled artifacts for the stable
  playbooks are byte-identical apart from the CACAO mirrors and the note
  text on two n8n IF nodes whose descriptions named the old keys.
- **Every if-condition has a `condition`.** Eleven steps, all in experimental
  or draft playbooks, had none. Eight already had a declared boolean
  variable set by an earlier step and now reference it. Two had a declared
  variable that no step set — the enrich step in `cloud_misconfiguration`
  now sets `__known_false_positive__`, and `data_exfil`'s scope assessment
  now sets `__regulator_required__`. One had no variable: `executive_metrics`'s
  evaluation step now sets a new `__breach_band_hit__`. The n8n emitter's "no machine-readable
  expression" placeholder no longer fires anywhere in the catalogue, and
  those eleven steps leave the Maturity ladder's blank-predicate count.
- **Every action step names an agent; bound steps carry a command.** Each
  canonical playbook, and the `_template`, declares one `agent_definitions`
  entry — the group "Security operations team", under the fixed id
  `group--9479ad47-df96-5a3c-831a-f668158e5b9e` — and all 261 action steps
  reference it. The 149 bound steps also carry one command of the
  open-vocabulary type `secops-ng-primitive` whose `command` is the
  `core_body` primitive's dotted path, pinned equal by test. The compilers
  still compile `core_body`, so every compiled artifact is byte-identical;
  only the CACAO mirrors change. The 112 unbound steps carry no command yet.

### Added

- **A reference interpreter for CORE bindings.**
  `compilers/_shared/reference_run.py` defines, as code, what a step's
  `core_body` binding does when a playbook runs: how a `__variable__` is
  read and written, dotted reads, seam extraction, absent values, and
  how condition, switch and parallel steps route.
  `docs/compilers/core-binding-execution.md` states the rules. `run()`
  executes a playbook with real inputs and primitives; `alert_triage`
  now runs from its start step to its end on all five paths in the test
  suite. `analyse()` walks every path of every playbook without values
  and reports reads the playbook does not account for; the ones it
  finds on the current catalogue are pinned in
  `tests/content/test_reference_runs.py`. No compile target's output
  changes (#1095).
- **n8n playbook card, name and tags.** Every compiled n8n workflow ends with
  a sticky-note *playbook card* (identity, maturity, description, regulatory
  sources, expected inputs, Code-node bindings, operator steps, source URL,
  regenerate command), is named `SecOps-NG: <playbook name>`, and carries
  n8n tag objects for the project, maturity, cited regimes and CACAO labels.
  All derived from the document, so mirrors compile identically; the card is
  the last node and has no connections. Goldens regenerated.
- **NIS2 incident-handling rulebooks crosswalk.** `content/mappings/nis2/incident-handling-rulebooks.yaml`
  maps the Luxembourg NIS2 authorities' *Operational guidance for incident
  handling* (Rulebooks 0–8, CC BY 4.0, pinned by revision) to the
  playbooks that exercise each section, with explicit gaps; walkthrough in
  `incident-handling-rulebooks.md`, guarded by
  `tests/content/test_nis2_rulebooks_crosswalk.py`.
- **SecOps-NG data can live in CACAO 2.0 extension slots.** Besides the
  legacy `x_secops_ng` object, the parser now reads the payload from
  `playbook_extensions` and `step_extensions`, keyed by the SecOps-NG
  extension definition (`extension-definition--4f4cc5db-ab05-5939-b7af-58a7082d081a`),
  whose normative schema is `content-model/x-secops-ng.extension.schema.json`.
  Both placements are accepted for one release; an object carrying both
  is rejected, and a payload keyed by an undeclared extension is rejected.
  `content-model/playbook.schema.json` accepts either placement. The lint
  tools and `catalog.py` read through the new `secops_extension()`
  accessor. No playbook moves yet: for every canonical playbook the
  migrated form compiles byte-identically in all three emitters and passes
  the official schema with zero errors under both dialects, including the
  strict one that rejects the legacy root object. This is part 1 of #1027;
  the content move follows.
- **Official-schema conformance ratchet.** `tools/cacao_conformance.py`
  validates every playbook against the vendored OASIS CACAO 2.0 schemas
  (`schemas/vendor/cacao-2.0/`); `tests/content/cacao_conformance_baseline.json`
  records the error count per document and CI fails when any count changes.
  See `docs/concepts/cacao-conformance.md`.

## [0.1.0] — 2026-07-24

First tagged release. Everything below has been on `main` and covered by
CI since the initial content waves; this entry gives operators a version
they can pin and contributors a reference point to work against. The
`0.x` series signals that content stable IDs are settled while the
schema surface may still move before `1.0.0`.

### Added

- **Playbooks** — 45 canonical CACAO v2 playbooks under
  `content/playbooks/`, spanning operational lifecycles (vulnerability
  triage, alert triage, incident management, detection engineering, IAM
  audit, on/offboarding, supply-chain security, patch and asset
  management, network-boundary reconciliation) and regulation-shaped
  lifecycles (DORA Art. 19 major-incident reporting and Chapter V
  third-party risk, CRA Art. 14 SRP notification and coordinated
  vulnerability disclosure, GDPR Art. 35 DPIA and data-subject rights,
  NIS2 Art. 20 governance and Art. 21 self-assessment, EU AI Act Art. 9
  risk management, eIDAS 2.0 identity verification).
- **Reference compilers** — n8n, Temporal and LangGraph emitters reading
  the same CACAO source, with worked examples under
  `examples/{n8n,temporal,langgraph}/` and byte-parity golden tests
  pinning cross-target determinism on every pull request.
- **Regulatory mappings** — nine crosswalk axes under
  `content/mappings/`: NIS2, DORA, CRA, GDPR, EU AI Act, ISO/IEC 27001
  Annex A, NIST CSF 2.0, SOC 2 Trust Services Criteria and MITRE
  D3FEND. Includes OSCAL component definitions for the DORA, CRA, GDPR
  and EU AI Act obligation sets, with per-obligation D3FEND technique
  anchors.
- **Metrics catalogue** — 138 KPI/KRI definitions under
  `content/metrics/`, each carrying thresholds, an OCSF source-data
  binding and a committed reference visualisation. Covers the
  regulator-notification latency families for CRA, DORA, NIS2, GDPR and
  the EU AI Act, plus detection, remediation, coverage and availability
  clusters.
- **Compliance evidence pipeline** — evidence streams for risk analysis,
  incidents, supply chain, vulnerabilities, crypto attestation, control
  effectiveness and access, each with a record schema and per-target
  emitters.
- **Controls and telemetry** — 41 control definitions under
  `content/controls/` and 12 OCSF telemetry class bindings under
  `content/telemetry/`.
- **Patterns** — reusable evidence-collector and incident-timeline
  spines under `patterns/`.
- **Cookbook** — 51 practitioner walkthroughs under `docs/cookbook/`,
  one per shipped playbook plus the regulatory-crosswalk entries.
- **Sovereign defaults** — an EU-resident inference-endpoint guard in the
  shared compiler layer, and OpenTelemetry instrumentation with an
  OTel-free audit-trail mirror emitted by every reference compiler.
- **Community substrate** — Code of Conduct, consent-based
  `GOVERNANCE.md`, a contribution guide with DCO sign-off, the playbook
  authoring quickstart, the `content/playbooks/_template/` scaffold and
  a pull-request template.
- **CI** — hygiene linter, orphan-CI regulatory-coverage matrix,
  three-target byte-parity matrix, GDPR lawful-basis guard,
  playbook-template conformance lint, quickstart gate and USED-BY link
  check, over a 469-file test suite.

### Notes

- Content stable IDs (`playbook.*@v1`, `control.*@v1`, `kpi.*@v1`,
  `kri.*@v1`, `telemetry.ocsf.*@v1`) are the compatibility surface and
  will not change within `0.x` without a changelog entry.
- The framework ships no runtime, agent framework or SOAR. n8n, Temporal
  and LangGraph are three reference compile targets, not the engine.
- Earlier `[Unreleased]` entries covering the DORA and CRA OSCAL
  component-definition layers are folded into the regulatory-mappings
  item above; per-article detail lives in `content/mappings/*/README.md`.

[Unreleased]: https://github.com/secops-ng/secops-ng-framework/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/secops-ng/secops-ng-framework/releases/tag/v0.1.0
