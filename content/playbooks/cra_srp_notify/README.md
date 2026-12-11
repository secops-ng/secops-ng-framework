# cra_srp_notify

CACAO v2 starter playbook operationalising the Cyber Resilience Act
Article 14 notification cascade for manufacturers of products with
digital elements: a shared 24-hour early-warning / 72-hour full
notification / 14-day-or-1-month final report chain addressed to the
manufacturer's main-establishment CSIRT through the EU Single
Reporting Platform (SRP), with simultaneous availability to ENISA per
Article 14. Fired by a sibling incident-handling or vulnerability-
intake playbook when the operator's classification step trips the
Article 14(2) actively-exploited-vulnerability clock or the Article
14(3) severe-incident clock; this playbook is the shared regulator-
notification chain those upstream playbooks hand off to.

Status: **CORE-PRIM**. Each step has a deterministic primitive under
`primitives/`; the steps are not bound to them yet. See Status below.

## Status

`maturity: experimental`. Every step has a deterministic primitive under
`primitives/`, each executed directly by
`tests/playbooks/cra_srp_notify/test_primitives.py`. The steps do not
bind them yet: binding them through `core_body`, regenerating the three
reference targets and recomputing the graduation checklist is the wire,
the next stage.

| Step | Primitive |
|---|---|
| early_warning | `case.open_case`, then `submissions.compose_submission` and `submissions.record_receipt` |
| wait until 72h deadline | `notification_due_at` on the case |
| full_notification | `submissions.compose_submission` and `submissions.record_receipt` |
| wait until final-report deadline | `clocks.final_report_due` |
| final_report | `submissions.compose_submission` and `submissions.record_receipt` |

Decisions the primitives fix, each against the text of Regulation (EU)
2024/2847:

- **Two clocks, each with its basis.** An actively exploited
  vulnerability (Art. 14(1), stages in 14(2)) needs its exploitation
  evidence. A severe incident (Art. 14(3), stages in 14(4)) needs at least
  one Art. 14(5) ground: an effect on the product's ability to protect
  the availability, authenticity, integrity or confidentiality of
  sensitive or important data or functions, or malicious code introduced
  or executed.
- **One coordinator CSIRT for the whole case.** The case records the
  Member State and the Art. 14(7) basis that selected it (main
  establishment, its most-employees fallback, or for a manufacturer
  without one in the Union its authorised representative, importer,
  distributor or most users). Every stage is addressed to that CSIRT and
  to ENISA, and must follow the previous stage's receipt for the same
  case.
- **Each final report runs from its own event, never from awareness.**
  The early warning is due 24 hours and the notification 72 hours after
  awareness, on both clocks. A vulnerability's final report is due 14
  days after a corrective or mitigating measure is available (14(2)(c)).
  A severe incident's is due one calendar month after the incident
  notification was submitted (14(4)(c)). Until that event has happened
  the deadline is `None` and the wait step knows what it is waiting for.
  Deadlines are exact offsets, which never fall later than the same
  periods reckoned under Regulation (EEC, Euratom) No 1182/71.
- **The content is the Article's.** Each stage carries the items its
  point lists, as references into the operator's case file: required ones
  refused when missing, "where available" ones carried as `None`. The
  incident early warning states whether the incident is suspected of
  being caused by unlawful or malicious acts.
- **All three stages are sent.** Points (b) and (c) apply "unless the
  relevant information has already been provided"; the playbook always
  submits all three, which the text permits.
- **Late is recorded, never refused.** A receipt after the deadline is
  `on_time: false` with the delay in seconds.

Owed to the wire:

- The SKELETON's step and variable descriptions date the severe-incident
  final report from awareness (`__awareness_ts__` + 1 month); Art. 14(4)(c)
  dates it from the incident notification's submission. The text is
  compiled into the three reference targets, so the correction lands with
  the wire that regenerates them.
- The single reporting platform's intake format is not modelled: a
  submission is the JSON-native record a target's adapter maps onto it.

## Contents

- `playbook.cacao.json` — the CACAO v2 artifact
  (`playbook.cra_srp_notify@v1`).
- `mappings.yaml` — outbound cross-references to the OSCAL controls,
  MITRE D3FEND techniques, OCSF event classes, and EU regulatory
  clauses this playbook operationalises. The inbound CRA entries live
  at `content/mappings/cra/article-14-and-annex-i.yaml`.

## Compile targets

`compile_targets` declares `["n8n", "temporal", "langgraph"]`.
Emitted artifacts under
`examples/{n8n,temporal,langgraph}/cra_srp_notify/` carry the
durable-timer scaffolding for the three clock legs on each reference
runtime.

## Regulatory anchors

- **Cyber Resilience Act (EU) 2024/2847, Article 14** — manufacturer
  reporting obligations: 24-hour early warning, 72-hour full
  notification, then a final report: 14 days after a corrective or
  mitigating measure is available for an actively exploited
  vulnerability (Art. 14(2)), one month after the incident notification
  for a severe incident (Art. 14(3)-(4)).
- **CRA Annex I §2** — essential cybersecurity requirements the
  reporting chain evidences (vulnerability-handling process,
  coordinated disclosure, security-update dissemination).
- **European Commission — CRA reporting obligations** — the Single
  Reporting Platform address surface, applicable 11 September 2026.

## Sources

- OASIS CACAO v2.0 specification
- Cyber Resilience Act (EU) 2024/2847, Article 14 and Annex I §2
- European Commission — CRA reporting obligations
  (https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)
- ENISA — Threat Landscape and Good Practices for Incident
  Notification
- OCSF v1.3.0 — Compliance Finding (2003) event class
