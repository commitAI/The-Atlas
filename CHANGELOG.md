# Changelog

## Research design audit — 2026-12-26

- Added a preliminary prior-art and novelty audit covering evaluation infrastructure, evidence sufficiency, abstention, prompt sensitivity, and framing research.
- Added a source-level implementation audit for Research Core 1.1, including blinded-export, metadata, framing, task-bank, control, reporting, validation, and run-lifecycle findings.
- Corrected the blinded CSV export to include the recorded model verdict while withholding experimental condition and gold label.
- Added a regression test for blinded-export fields and condition/gold-label omission; runtime execution is pending CI.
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
