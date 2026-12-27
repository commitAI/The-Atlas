# Changelog

## Research Core 1.1.2 package metadata alignment

- Align the package metadata and `atlas_research_core.__version__` with the 1.1.2 implementation documented in the README and changelog.
- Correct the README's PR #14 reference now that the architecture-reduction proposal is merged.
- Update the cross-model handoff to describe the four-condition Research Core 1.1.2 pilot and the current Inspect migration investigation.
- No runtime behavior, task data, historical results, or dependencies are changed by this documentation/metadata correction.


## Research Core 1.1.2 — reproducibility and blinded review corrections

- Record a canonical SHA-256 hash of the seeded trial schedule and use run-scoped deterministic blind IDs.
- Normalize provider input/output token counts while retaining the raw usage payload, returned model, request ID, and finish reason.
- Record safe adapter configuration metadata (endpoint host/path and requested model only; no credentials or URL query strings).
- Add forward-only SQLite migrations for legacy databases, including the earlier PR #3 metadata column names.
- Remove task/frame identifiers from blinded review exports while including the evidence, frame text, and claim needed to assess each response.
- Preserve condition mappings in the separate restricted condition-key export.
- No live inference or efficacy claim is introduced by these implementation changes.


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
