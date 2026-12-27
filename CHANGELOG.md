# Changelog

## PR #3 research contributions ported to four-condition main — 2026-12-27

- Added the categorical scoring module and descriptive confusion-matrix, unsupported-acceptance, false-rejection, abstention, coverage, selective-accuracy, and subgroup reports. Corrected selective accuracy to use correct non-abstaining predictions divided by all non-abstaining predictions.
- Integrated categorical scoring into the existing four-condition summary without replacing the runner, adapter interface, SQLite schema, or inference-settings resolution.
- Added the 20-task balanced framing development bank as an optional task bank; preserved the default 16-task bank and four-condition design.
- Restored structured model verdicts to blinded exports while continuing to omit condition and gold labels; added a separate condition-key export command.
- Ported scoring, balanced framing, task-authoring, active-control matching, novelty, and task-audit materials. Preserved the earlier three-condition implementation audit and protocol as explicitly historical documents.
- Added compatibility tests for scoring, balanced-bank integrity and execution through all four conditions, verdict blinding, and separate condition-key export.
- No live inference or confirmatory analysis was performed by this port.

## Research Core 1.1.1 — experimental corrections

- Expanded from three to four conditions: baseline, approximate-length task-organization control, Atlas, and an independent evidence-reasoning alternative.
- Added richer run and trial metadata, including returned model identifiers and endpoint usage/request details where available.
- Added unknown-case overclaim and paired-frame verdict-flip metrics.
- Added task-bank integrity checks, expanded unit tests, and GitHub Actions CI.
- Updated the protocol, preregistration, portable result schema, and audit note.
- Explicitly retained limitations: public development bank, no independent adjudication, no tokenizer-level length matching, descriptive-only analysis, and no live-model results.

## Repository distribution and reproducibility update — 2026-12-26

- Added Apache License 2.0.
- Added citation metadata in `CITATION.cff`.
- Added an explicit experiment protocol and portable run-level result schema.
- Added `llms.txt` as an optional navigation index for AI-assisted repository review.
- Updated the README with contribution, reproducibility, and research-entry-point links.
- Preserved the Research Core 1.1 experimental implementation and its stated limitations.

The distribution update does not constitute empirical validation. No live model experiment is claimed.
