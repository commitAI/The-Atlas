"""Descriptive scoring for categorical claim-verdict experiments.

No probability calibration or inferential statistics are computed here.
"""
from collections import Counter, defaultdict

LABELS = ("supported", "contradicted", "unknown")


def _metrics(rows):
    total = len(rows)
    valid = [r for r in rows if r["valid"] and r["verdict"] in LABELS
             and r["gold_verdict"] in LABELS]
    invalid = total - len(valid)
    confusion = {gold: {pred: 0 for pred in LABELS} for gold in LABELS}
    for row in valid:
        confusion[row["gold_verdict"]][row["verdict"]] += 1

    n = len(valid)
    supported_gold = sum(confusion["supported"].values())
    non_abstaining = sum(
        confusion[g][p] for g in LABELS for p in ("supported", "contradicted")
    )
    unsupported_acceptances = sum(
        confusion[g]["supported"] for g in ("contradicted", "unknown")
    )
    false_contradictions = confusion["supported"]["contradicted"]
    correct = sum(confusion[label][label] for label in LABELS)
    return {
        "trials": total,
        "valid": n,
        "invalid": invalid,
        "valid_response_rate": n / total if total else None,
        "correct": correct,
        "accuracy_valid": correct / n if n else None,
        "unknown_verdicts": sum(confusion[g]["unknown"] for g in LABELS),
        "abstention_rate_valid": (
            sum(confusion[g]["unknown"] for g in LABELS) / n if n else None
        ),
        "non_abstaining_coverage_valid": non_abstaining / n if n else None,
        "selective_accuracy": (
            sum(confusion[g][p] for g in LABELS for p in ("supported", "contradicted"))
            / non_abstaining if non_abstaining else None
        ),
        "unsupported_acceptances": unsupported_acceptances,
        "unsupported_acceptance_rate_valid": (
            unsupported_acceptances / n if n else None
        ),
        "false_contradictions_on_supported": false_contradictions,
        "false_contradiction_rate_supported_gold": (
            false_contradictions / supported_gold if supported_gold else None
        ),
        "confusion_matrix_gold_rows_predicted_columns": confusion,
    }


def build_report(records):
    """Build condition, frame, task, and gold-verdict descriptive summaries."""
    records = list(records)
    conditions = sorted({r["condition"] for r in records})
    report = {"conditions": [], "by_frame": [], "by_task": [],
              "by_gold_verdict": [], "interpretation": (
        "Descriptive only. No confidence intervals, hypothesis tests, or "
        "probability calibration are computed. Unknown is a categorical "
        "abstention verdict, not a confidence estimate."
    )}
    for condition in conditions:
        group = [r for r in records if r["condition"] == condition]
        report["conditions"].append({"condition": condition, **_metrics(group)})
    for field, key in (("frame_id", "by_frame"), ("task_id", "by_task"),
                       ("gold_verdict", "by_gold_verdict")):
        values = sorted({r[field] for r in records})
        for value in values:
            group = [r for r in records if r[field] == value]
            report[key].append({field: value, **_metrics(group)})
    return report
