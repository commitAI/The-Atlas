# Changelog

## ASM-001 executable pilot — 2026-12-28

- Add a standard-library-only deterministic sandbox and independent evaluator for a 16-trial capability-availability calibration pilot.
- Add baseline, reflection, Atlas self-model, and Atlas-without-memory conditions; keep evaluator ground truth separate from participant prompts.
- Persist raw participant JSON, prompt/response hashes, evaluator fixture hash, Brier scores, and held-out/base-rate summaries.
- Add a manual participant CLI and Copilot/Gemini quickstart. This is a narrow simulated pilot, not evidence of native tool capability or Atlas effectiveness.
- Add evaluator and protocol tests; no live model runs were performed while implementing this change.


## Documentation cleanup — 2026-12-28

- Shortened the primary README onboarding path and removed repeated deployment guidance.
- Reduced the discovery guide to a concise index and participation invitation.
- Kept root documentation and bundled package resources synchronized.
- Removed a hard-coded historical commit snapshot from the AI Core header; its status summary is explicitly non-authoritative and must be checked against source files.
- No experimental artifacts, task banks, schemas, code, or results were changed.

## Repository-wide documentation consistency pass — 2026-12-27

- Standardized active documentation for clarity, grammar, terminology, and version references.
- Corrected stale deployment status and integration guidance to reflect the merged local MCP server and Agent Skill.
- Clarified the distinction between the Atlas Python distribution version (2.0.0) and the historical runner identifier (1.1.2).
- Corrected active balanced-framing and scoring documentation to identify the Research Core 1.1.2 runner.
- Documented the retrospective protocol record produced by the runner-to-ledger export.
- Synchronized the bundled README and discovery guide with their repository counterparts.
- Added an editorial style guide for future documentation changes.
- No historical intervention, task bank, preregistration, raw result, scoring implementation, or experimental condition was changed.

## Atlas 2.0 research-direction rewrite — 2026-12-27

- Reframed The Atlas as an open, cumulative scientific instrument for understanding and improving artificial intelligence.
- Made the evidence-backed research claim the central unit of the project.
- Added a charter, research model, research protocol, roadmap, and machine-readable research record format.
- Rewrote the repository entry points and AI/contributor guidance to reflect the new purpose.
- Explicitly separated the new research direction from Research Core 1.1.2 and the historical v0.8 intervention.
- Preserved historical code, datasets, protocols, audits, and results for provenance and reproducibility.
- This rewrite does not claim empirical validation, novelty, or improved model capability.

## Research Core 1.1.2

See the Git history and preceding changelog entries for the historical prompt-context pilot and its implementation changes. Those entries describe that pilot, not Atlas 2.0 as a validated system.
