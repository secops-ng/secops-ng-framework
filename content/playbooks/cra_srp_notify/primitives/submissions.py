"""The three Art. 14 submissions of the cra_srp_notify playbook.

Backs the ``early_warning``, ``full_notification`` and ``final_report``
steps: :func:`compose_submission` builds each submission before dispatch,
and :func:`record_receipt` records its confirmed receipt after.

* **The content is the Article's.** Each stage carries what Regulation (EU)
  2024/2847 asks of it, as references into the operator's case file:

  - the early warning (Art. 14(2)(a), 14(4)(a)) lists, where applicable,
    the Member States where the manufacturer knows the product is made
    available; for a severe incident it also states at least whether the
    incident is suspected of being caused by unlawful or malicious acts;
  - the vulnerability notification (14(2)(b)) carries the general nature of
    the exploit and of the vulnerability, and where available the product
    information, the corrective or mitigating measures taken, the measures
    users can take, and how sensitive the manufacturer considers it;
  - the incident notification (14(4)(b)) carries an initial assessment, and
    where available the nature of the incident, the measures taken, the
    measures users can take, and the sensitivity;
  - the vulnerability final report (14(2)(c)) carries the description of the
    vulnerability with its severity and impact, details of the security
    update or other corrective measure, and where available information on
    the malicious actor;
  - the incident final report (14(4)(c)) carries the detailed description
    with severity and impact, the type of threat or likely root cause, and
    the applied and ongoing mitigation measures.

  A required reference is refused when missing; an optional one is carried
  as ``None``, so a reviewer sees it was not available rather than absent.
* **In order, to one CSIRT.** The notification needs the early warning's
  receipt and the final report the notification's, all of the same case,
  so every stage goes to the coordinator CSIRT the case names, and to ENISA
  through the single reporting platform (Art. 14(1), 14(3), 14(7)).
* **Every stage is submitted.** Points (b) and (c) apply "unless the
  relevant information has already been provided"; the playbook always
  sends all three, which the text permits.
* **Late is recorded, never refused.** A receipt after the deadline is
  ``on_time: false`` with the delay in seconds; the submission still
  counts.

The SRP's intake format is not modelled: a submission is the JSON-native
record the target's adapter maps onto it.
"""

from __future__ import annotations

from ._common import (
    boolean,
    canonical,
    digest,
    exact_keys,
    items,
    member_state,
    optional_pointer,
    pointer,
    step_output,
    zulu,
)

__all__ = [
    "ARTICLE",
    "CONTENT",
    "STAGES",
    "InvalidSubmissionError",
    "compose_submission",
    "record_receipt",
]

STAGES: tuple[str, ...] = ("early_warning", "notification", "final_report")
_AEV, _SI = "actively_exploited_vulnerability", "severe_incident"
ARTICLE: dict[tuple[str, str], str] = {
    (_AEV, "early_warning"): "14(2)(a)",
    (_AEV, "notification"): "14(2)(b)",
    (_AEV, "final_report"): "14(2)(c)",
    (_SI, "early_warning"): "14(4)(a)",
    (_SI, "notification"): "14(4)(b)",
    (_SI, "final_report"): "14(4)(c)",
}
# Per clock and stage: each content field and whether it is required. ``member_states`` and
# ``suspected_unlawful_or_malicious`` are typed apart; every other field is a reference.
CONTENT: dict[tuple[str, str], dict[str, bool]] = {
    (_AEV, "early_warning"): {"member_states": True},
    (_SI, "early_warning"): {"member_states": True, "suspected_unlawful_or_malicious": True},
    (_AEV, "notification"): {
        "exploit_and_vulnerability_ref": True,
        "product_info_ref": False,
        "corrective_measures_taken_ref": False,
        "user_measures_ref": False,
        "sensitivity_ref": False,
    },
    (_SI, "notification"): {
        "initial_assessment_ref": True,
        "incident_nature_ref": False,
        "corrective_measures_taken_ref": False,
        "user_measures_ref": False,
        "sensitivity_ref": False,
    },
    (_AEV, "final_report"): {
        "vulnerability_description_ref": True,
        "corrective_measure_ref": True,
        "malicious_actor_ref": False,
    },
    (_SI, "final_report"): {
        "incident_description_ref": True,
        "root_cause_ref": True,
        "mitigation_ref": True,
    },
}
_CASE_KEYS = {
    "case_ref",
    "case_id",
    "clock_kind",
    "coordinator_member_state",
    "early_warning_due_at",
    "notification_due_at",
}
_RECEIPT_KEYS = {"receipt_ref", "case_ref", "stage", "submitted_at"}
_DUE_KEYS = {"case_ref", "final_report_due_at"}
_SUBMISSION_KEYS = {"submission_ref", "case_ref", "stage", "due_at", "composed_at"}


class InvalidSubmissionError(ValueError):
    """Inputs are malformed, incomplete, out of order or of another case."""


def _content(kind: str, stage: str, value: object, err: type[ValueError]) -> dict:
    spec = CONTENT[(kind, stage)]
    exact_keys(value, set(spec), "content", err)
    out = {}
    for field, required in spec.items():
        v, f = value[field], f"content.{field}"
        if field == "member_states":
            states = [member_state(s, f"{f}[{i}]", err) for i, s in enumerate(items(v, f, err))]
            if len(set(states)) != len(states):
                raise err(f"{f} lists a Member State twice")
            out[field] = sorted(states)
        elif field == "suspected_unlawful_or_malicious":
            out[field] = boolean(v, f, err)
        else:
            out[field] = pointer(v, f, err) if required else optional_pointer(v, f, err)
    return out


def compose_submission(
    case: dict,
    stage: str,
    content: dict,
    previous_receipt: dict | None,
    final_report: dict | None,
    composed_at: str,
) -> dict:
    """Compose one Art. 14 submission for dispatch.

    Parameters
    ----------
    case
        The ``open_case`` output.
    stage
        One of :data:`STAGES`.
    content
        Exactly the fields :data:`CONTENT` names for the case's clock and
        this stage.
    previous_receipt
        The ``record_receipt`` output of the stage before; unset for the
        early warning.
    final_report
        The ``final_report_due`` output, with its deadline known; for the
        final report only.
    composed_at
        Zulu instant.
    """
    err = InvalidSubmissionError
    c = step_output(case, _CASE_KEYS, "case", err)
    if stage not in STAGES:
        raise err(f"stage must be one of {list(STAGES)}, got {stage!r}")
    at = zulu(composed_at, "composed_at", err)
    index = STAGES.index(stage)
    if index == 0:
        if previous_receipt is not None:
            raise err("the early warning follows no earlier stage")
    else:
        p = step_output(previous_receipt, _RECEIPT_KEYS, "previous_receipt", err)
        if p["case_ref"] != c["case_ref"] or p["stage"] != STAGES[index - 1]:
            raise err(f"the {stage} needs this case's {STAGES[index - 1]} receipt")
        if at < zulu(p["submitted_at"], "previous_receipt.submitted_at", err):
            raise err(f"the {stage} is composed before the {STAGES[index - 1]} was submitted")
    if stage == "final_report":
        fr = step_output(final_report, _DUE_KEYS, "final_report", err)
        if fr["case_ref"] != c["case_ref"]:
            raise err("final_report is of another case")
        if fr["final_report_due_at"] is None:
            raise err("the final report's deadline has not started: its anchor event is awaited")
        due = fr["final_report_due_at"]
    else:
        if final_report is not None:
            raise err(f"the {stage} takes no final-report deadline")
        due = c[f"{stage}_due_at"]

    kind = c["clock_kind"]
    record = {
        "case_ref": c["case_ref"],
        "case_id": c["case_id"],
        "clock_kind": kind,
        "stage": stage,
        "article": ARTICLE[(kind, stage)],
        "addressees": {
            "coordinator_csirt_member_state": c["coordinator_member_state"],
            "enisa": True,
        },
        "content": _content(kind, stage, content, err),
        "due_at": due,
        "composed_at": composed_at,
    }
    return {"submission_ref": digest("submission", canonical(record)), **record}


def record_receipt(submission: dict, receipt_ref: str, submitted_at: str) -> dict:
    """Record the platform's confirmed receipt of a submission.

    Parameters
    ----------
    submission
        The ``compose_submission`` output.
    receipt_ref
        The receipt identifier the single reporting platform returned.
    submitted_at
        Zulu instant of confirmed receipt, not before composition.
    """
    err = InvalidSubmissionError
    s = step_output(submission, _SUBMISSION_KEYS, "submission", err)
    ref = pointer(receipt_ref, "receipt_ref", err)
    at = zulu(submitted_at, "submitted_at", err)
    if at < zulu(s["composed_at"], "submission.composed_at", err):
        raise err("a submission cannot be received before it is composed")
    late = int((at - zulu(s["due_at"], "submission.due_at", err)).total_seconds())
    return {
        "receipt_ref": ref,
        "submission_ref": s["submission_ref"],
        "case_ref": s["case_ref"],
        "stage": s["stage"],
        "submitted_at": submitted_at,
        "due_at": s["due_at"],
        "on_time": late <= 0,
        "late_by_seconds": max(late, 0),
    }
