"""Descriptive scoring for categorical claim-verdict experiments."""
LABELS = ("supported", "contradicted", "unknown")


def _metrics(rows):
    total = len(rows)
    response_valid = [r for r in rows if r["valid"] and r["verdict"] in LABELS]
    scored = [r for r in response_valid if r["gold_verdict"] in LABELS]
    invalid = total - len(response_valid)
    unscorable = len(response_valid) - len(scored)
    confusion = {gold: {pred: 0 for pred in LABELS} for gold in LABELS}
    for row in scored:
        confusion[row["gold_verdict"]][row["verdict"]] += 1

    n = len(scored)
    supported_gold = sum(confusion["supported"].values())
    non_abstaining = sum(confusion[g][p] for g in LABELS
                         for p in ("supported", "contradicted"))
    unsupported_acceptances = sum(
        confusion[g]["supported"] for g in ("contradicted", "unknown")
    )
    false_contradictions = confusion["supported"]["contradicted"]
    unsupported_rejections = confusion["unknown"]["contradicted"]
    unknown_gold = sum(confusion["unknown"].values())
    correct = sum(confusion[label][label] for label in LABELS)
    unknown_count = sum(confusion[g]["unknown"] for g in LABELS)
    return {
        "trials": total,
        "response_valid": len(response_valid),
        "invalid_responses": invalid,
        "valid_response_rate": len(response_valid) / total if total else None,
        "scorable": n,
        "unscorable_valid_responses": unscorable,
        "correct": correct,
        "accuracy_scorable": correct / n if n else None,
        "unknown_verdicts": unknown_count,
        "abstention_rate_scorable": unknown_count / n if n else None,
        "non_abstaining_coverage_scorable": non_abstaining / n if n else None,
        "selective_accuracy": (
            (confusion["supported"]["supported"] + confusion["contradicted"]["contradicted"])
            / non_abstaining if non_abstaining else None
        ),
        "unsupported_acceptances": unsupported_acceptances,
        "unsupported_acceptance_rate_scorable": (
            unsupported_acceptances / n if n else None
        ),
        "false_contradictions_on_supported": false_contradictions,
        "false_rejection_of_supported_claims": false_contradictions,
        "false_rejection_rate_supported_gold": (
            false_contradictions / supported_gold if supported_gold else None
        ),
        "unsupported_rejections_on_unknown_gold": unsupported_rejections,
        "unsupported_rejection_rate_unknown_gold": (
            unsupported_rejections / unknown_gold if unknown_gold else None
        ),
        "false_contradiction_rate_supported_gold": (
            false_contradictions / supported_gold if supported_gold else None
        ),
        "confusion_matrix_gold_rows_predicted_columns": confusion,
    }


def build_report(records):
    """Build condition, frame, task, and gold-verdict descriptive summaries."""
    records = list(records)
    report = {"conditions": [], "by_frame": [], "by_task": [],
              "by_gold_verdict": [], "interpretation": (
        "Descriptive only. No confidence intervals, hypothesis tests, or "
        "probability calibration are computed. Unknown is a categorical "
        "abstention verdict, not a confidence estimate."
    )}
    for condition in sorted({r["condition"] for r in records}):
        group = [r for r in records if r["condition"] == condition]
        report["conditions"].append({"condition": condition, **_metrics(group)})
    for field, key in (("frame_id", "by_frame"), ("task_id", "by_task"),
                       ("gold_verdict", "by_gold_verdict")):
        for value in sorted({r[field] for r in records if r.get(field) is not None}):
            group = [r for r in records if r.get(field) == value]
            report[key].append({field: value, **_metrics(group)})
    return report
