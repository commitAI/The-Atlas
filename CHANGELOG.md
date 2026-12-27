# Changelog

## Descriptive scoring and gold-label persistence — 2026-12-26

- Added a categorical scoring module with condition-level confusion matrices, accuracy, invalid-response accounting, unsupported acceptance, false rejection of supported claims, and unsupported rejection of unknown cases, abstention, non-abstaining coverage, and selective accuracy.
- Added descriptive breakdowns by frame, task, and gold verdict, while retaining the frame-sensitive task/replicate count.
- Persisted each trial's gold verdict in the research database, with a forward-only nullable SQLite migration. Gold labels remain excluded from blinded exports.
- Distinguished invalid model responses from legacy valid responses that cannot be scored because their gold label was not persisted.
- Added synthetic unit tests for metric definitions, denominators, abstention semantics, missing labels, and breakdowns.
- Documented the scoring rules and limitations in `SCORING_SPEC.md`.
- No probability calibration, confidence intervals, hypothesis tests, live inference, or confirmatory claims were added.

## Runner reproducibility and blinding iteration — 2026-12-26

- Made seeded assignment schedules reproducible and stored a canonical schedule SHA-256 in run metadata. Blind identifiers are run-scoped (not reused across repeated runs with the same seed).
- Added a separate condition-key export command; the blinded scoring export continues to omit condition and gold labels. Restrict access to the key until scoring is locked.
- Captured provider-returned model IDs, request IDs when exposed, and normalized input/output token counts as separate nullable trial columns while preserving raw usage JSON.
- Added forward-only SQLite migrations so existing databases gain the new nullable trial columns without losing prior runs.
- Added tests for assignment reproducibility, provider usage/request metadata, usage normalization, condition-key separation, and old-database migration. Reduced the condition key to the minimal blind-ID-to-condition mapping.
- No live inference was performed; provider usage fields are optional and provider-specific.

## Active control design iteration — 2026-12-26

- Added a provisional general task-execution active-control candidate with sectioning and structured examples intended to control for general instruction organization without reproducing Atlas-specific evidence-analysis operations.
- Added a matching protocol requiring tokenizer-specific measurement for each exact model revision, a predeclared tolerance, independent contamination/effort review, and a development-only pilot.
- Added a manifest template for recording model/tokenizer provenance and measured counts; it intentionally contains no fabricated measurements.
- Candidate length is approximately 1,285 words versus approximately 1,300 words for Atlas v0.8, but word-count similarity is not token matching. No tokenizer-specific counts, independent review, or live pilot have been completed.
- Retained the original `active_control.txt` unchanged for provenance; it remains unsuitable for confirmatory causal comparisons.

## Run metadata improvement — 2026-12-26

- Expanded run-level metadata with Python version, platform, adapter configuration, endpoint host/path, requested model, fixed temperature, response format, and timeout where applicable.
- Explicitly excludes API keys and URL query strings from persisted metadata.
- Added tests for metadata capture and credential exclusion.
- Returned model identifiers and usage remain in each stored response; token usage is still provider-reported and may be absent.

## Development-bank internal audit — 2026-12-26

- Added a task-by-task internal consistency review of the 20-task balanced framing development bank. This is model-assisted review, not independent human adjudication.
- Corrected `partial_02`: the prior evidence did not contain a temporal comparison and therefore did not justify its `partial_support` relation. The revised evidence shows a one-factory year-over-year decrease while leaving company-wide emissions unknown.
- Added a regression assertion for the revised evidence and retained unknown gold verdict.
- Retained all other task labels provisionally, with assumptions and review caveats documented.
- Kept the bank public and development-only; no confirmatory evaluation or live model inference was performed.

## Balanced framing design iteration — 2026-12-26

- Added a separate 20-task public development bank crossing decisive, partial, irrelevant, absent, and conflicting evidence with neutral, pro-claim, and anti-claim framing.
- Balanced decisive gold labels between supported and contradicted; insufficient-evidence categories use unknown labels.
- Added tests for bank size, category counts, verdict counts, frame coverage, matched frame wording, and execution of the 180-trial development-bank schedule through the runner.
- Added a draft protocol defining candidate hypotheses, control requirements, task construction, blinding, outcomes, analysis considerations, and falsification conditions.
- Added task authoring and scoring review notes.
- Explicitly retained the bank as development-only; it is public, small, and not suitable as a held-out confirmatory set.
- No live model evaluation or confirmatory preregistration was performed.

## Research design audit — 2026-12-26

- Added a preliminary prior-art and novelty audit covering evaluation infrastructure, evidence sufficiency, abstention, prompt sensitivity, and framing research.
- Added a source-level implementation audit for Research Core 1.1, including blinded-export, metadata, framing, task-bank, control, reporting, validation, and run-lifecycle findings.
- Corrected the blinded CSV export to include the recorded model verdict while withholding experimental condition and gold label.
- Added a regression test for blinded-export fields and condition/gold-label omission; verified by GitHub Actions on Python 3.10–3.13.
- Added a GitHub Actions unit-test workflow for Python 3.10–3.13 on pushes and pull requests.
- Linked both audit documents from the README.
- Kept the Research Core package version at 1.1; this audit is not a new release and reports no live model results.

## Repository distribution and reproducibility update — 2026-12-26

- Added Apache License 2.0.
- Added citation metadata in `CITATION.cff`.
- Added an explicit experiment protocol and portable run-level result schema.
- Added `llms.txt` as an optional navigation index for AI-assisted repository review.
- Updated the README with contribution, reproducibility, and research-entry-point links.
- Preserved the Research Core 1.1 experimental implementation and its stated limitations.

## Research Core 1.1

- Portable runner for baseline, Atlas intervention, and active-control conditions.
- SQLite persistence, OpenAI-compatible adapter, task bank, preregistration, blinded export, and descriptive reporting.
- Synthetic demo mode and unit tests.

The distribution update does not constitute a new experimental-core version or a claim of new empirical results.
