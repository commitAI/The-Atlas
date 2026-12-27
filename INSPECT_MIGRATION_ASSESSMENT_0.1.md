# Inspect AI Migration Assessment 0.1

**Status:** Source-level feasibility assessment. Not an implementation migration, benchmark result, or dependency adoption.  
**Repository baseline:** `main` at `cf7a7f2de742d36ffefd01da4c801f008beeb55c`.  
**Reviewed implementation:** Research Core 1.1.2.  
**Candidate execution substrate:** Inspect AI 0.3.298 (PyPI release dated 2026-12-16).

## Decision

Proceed to a bounded, non-live migration spike. Do not delete or deprecate the custom runner yet.

Inspect appears capable of replacing most generic execution and persistence infrastructure. It does not replace Atlas-specific prompt construction, schedule provenance, categorical error analysis, or blinded exports without additional task-specific code. The right target is therefore a thin Atlas task/scorer/report adapter around Inspect, not a second general-purpose evaluation framework.

This assessment is based on source inspection and current Inspect documentation. Inspect is not installed in the current execution environment, so no import test, synthetic evaluation, or live model request has been performed. No claim of runtime compatibility is made yet.

## Source inventory

| Current file | Actual responsibility | Migration disposition |
|---|---|---|
| `atlas_research_core/adapters.py` | OpenAI-compatible HTTP request, JSON parsing, timeout, temperature, and provider metadata. | Candidate for replacement by Inspect model providers. Preserve endpoint mapping and exact request semantics during the spike. |
| `atlas_research_core/runner.py` | Four-condition schedule, prompt assembly, seeded randomization, SQLite persistence, per-trial execution, run metadata, summary queries, and blind exports. | Split responsibilities. Inspect Task/Sample/eval/logs can replace generic execution and persistence. Retain the Atlas-specific schedule, prompt contract, metadata manifest, and blind-export rules. |
| `atlas_research_core/scoring.py` | Three-way categorical confusion matrix, unsupported acceptance/rejection, abstention, coverage, selective accuracy, and subgroup summaries. | Retain unless parity tests show Inspect's native metrics plus a smaller custom report cover every required estimand. Built-in accuracy alone is insufficient. |
| `atlas_research_core/cli.py` | Command-line wrapper for run, report, blind export, and condition-key export. | Inspect CLI can replace generic execution commands. A thin Atlas wrapper may remain for fixed task arguments and project-specific reports/exports. |
| `tests/` | Prompt isolation, task-bank validation, schema validation, SQLite migration, scoring denominators, blind export, and synthetic runner checks. | Preserve behavioral contracts. Add parity tests before replacing the runner. |

## Capability mapping

| Research Core function | Inspect capability | Atlas-specific residue |
|---|---|---|
| Dataset/task execution | `Task`, `Sample`, `generate()`, `eval()` | Construct the four-condition schedule and byte-identical prompts. |
| Model providers | Built-in providers and OpenAI-compatible endpoints | Translate existing `ATLAS_OPENAI_*` configuration without exposing credentials. |
| Per-sample persistence | Native evaluation logs | Keep run-level artifact hashes, schedule hash, and any legacy SQLite importer needed for old records. |
| Raw output and model usage | Sample transcripts, output, model usage, timing, errors, and log metadata | Verify returned model/request identifiers and provider usage survive the migration. |
| Exact categorical scoring | Custom Inspect scorer and native accuracy metric | Keep the three-way verdict parser and Atlas-specific error/abstention measures. |
| Condition/frame/task breakdowns | Inspect score metadata and log analysis | Retain a small report adapter; verify all denominators against `scoring.py`. |
| Blinded review | No automatic equivalent to the current Atlas redaction contract | Keep an explicit export that excludes condition, gold label, task ID, and frame ID. Raw Inspect logs are not blind artifacts. |

## Experimental invariants the spike must preserve

1. The four conditions remain exactly `baseline`, `length_matched_control`, `atlas`, and `alternative_framework`.
2. Prompt text must be byte-identical to the existing `build_prompt()` output for every task/frame/condition.
3. The seeded schedule and its SHA-256 must match the current runner for identical inputs, seed, and replicate count.
4. Each task/frame/condition/replicate unit is one independently logged sample with a stable unique ID.
5. Gold labels and condition identifiers remain available for scoring but are excluded from blinded human-review exports.
6. Invalid responses and transport errors remain visible in the trial ledger and are not silently discarded.
7. Accuracy, unsupported acceptance, false rejection, abstention, coverage, selective accuracy, and frame-flip denominators remain identical on the same fixture records.
8. No automatic retry or parallel scheduling may silently change the number or order of model requests in the parity run.

## Inspect settings requiring explicit control

Inspect's defaults are not automatically equivalent to the current runner. The migration must set and record:

- `temperature=0` and the same JSON response-format contract.
- `timeout=90` seconds (or the exact frozen timeout chosen for the comparison).
- `GenerateConfig.max_retries=0` so provider request retries do not silently add attempts.
- `retry_on_error=0` for sample-level retries.
- `fail_on_error=False`, `continue_on_fail=True`, and `score_on_error=True` so one failed request does not erase later trials and failed samples remain represented.
- `max_samples=1` and `max_connections=1` for the serial parity run.
- `sample_shuffle=False`; randomization is performed by the existing seeded schedule builder, not by an additional framework shuffle.
- Explicit stable sample IDs. Inspect documents that externally shuffled datasets need explicit IDs for correct sample reuse on retry.
- A pinned Inspect version and recorded provider/model configuration.

For the existing OpenAI-compatible pilot, Inspect's `GenerateConfig.extra_body` can carry the JSON-object response format. Provider-specific structured-output behavior must not be assumed equivalent across all model families.

## Migration risks

### 1. Scoring semantics

Inspect's built-in accuracy metric can represent correct/incorrect verdicts, but it does not by itself reproduce Atlas's unknown-case overclaim, unsupported rejection, frame-flip, and denominator-specific reports. A custom scorer can parse the three-way JSON response and store the predicted verdict and validity in score metadata. A thin report adapter should continue using the existing scoring specification until parity is demonstrated.

### 2. Blinding

Inspect logs retain the sample input, target, metadata, output, and score. That is desirable for reproducibility but means the native log is not suitable as a blinded reviewer artifact. The separate redacted export remains necessary. Never hand raw Inspect logs to blinded reviewers.

### 3. Failure and retry semantics

Inspect can retain failed samples and continue an evaluation, but its defaults and retry layers differ from the current one-request-per-trial loop. Both model request retries and sample retries must be explicitly disabled for the parity spike. Failed samples should be scored as unscored/invalid rather than disappearing from the analysis denominator.

### 4. Scheduling and concurrency

The current runner serially executes a pre-shuffled schedule. Inspect supports concurrent samples and its own shuffling. For the first parity run, set concurrency to one and disable framework shuffling. Only after exact parity is demonstrated should concurrency be varied as a separate performance test.

### 5. Cross-provider comparability

Inspect supports multiple provider families and OpenAI-compatible APIs, but provider APIs differ in tokenization, JSON-mode support, system/message handling, sampling controls, usage reporting, and model aliases. A common interface does not make those behaviors experimentally equivalent. Cross-model studies must record provider-specific limitations and avoid treating the same nominal settings as identical computation.

## Bounded spike plan

### A. Synthetic compatibility test

Use only a local/mock model provider. No API key, external model request, or paid inference is needed.

- Build the same default 16-task and supplemental 20-task datasets.
- Compare every Inspect sample input against the current runner's prompt bytes.
- Compare schedule records and schedule hashes.
- Verify sample IDs are unique and deterministic within a supplied run ID.
- Verify a valid JSON response, invalid JSON response, invalid verdict, and missing output are all represented correctly.

### B. Report parity test

Feed the same fixed fixture responses into the current scorer and the Inspect log/report adapter. Require exact equality for the categorical confusion matrix and all named error/abstention measures. Include missing/invalid responses and unknown-gold cases.

### C. Persistence and recovery test

Verify that the Inspect log preserves prompt, output, target, sample metadata, model usage, timing, and errors. Interrupt a synthetic run and confirm completed samples remain recoverable without duplicating or silently dropping trials.

### D. OpenAI request parity

Only after A-C pass, compare a single non-billable/mock OpenAI-compatible request or a deliberately authorized minimal request. Check the exact endpoint path, request body, temperature, response format, timeout, and returned metadata. Do not launch a full live experiment as part of the migration spike.

## Deletion gate

Do not remove `adapters.py`, the SQLite schema, `runner.py`, or the historical CLI until all of the following are true:

- Synthetic schedule and prompt parity passes.
- Scoring/report parity passes on fixed fixtures.
- Failure and recovery semantics are documented and tested.
- Existing SQLite databases and historical reports remain readable, either through a retained importer or a documented export.
- The Inspect path has been exercised in CI on the pinned version.
- A separate pull request proposes the exact deletions and lists what project-specific code remains.

If any Atlas-specific capability requires a substantial parallel framework to survive the migration, reconsider whether Inspect is the right substrate rather than rebuilding Inspect inside Atlas.

## Evidence and references

- Inspect overview and task model: https://inspect.aisi.org.uk/
- Tasks and dataset samples: https://inspect.aisi.org.uk/tasks
- Scorers and custom scoring: https://inspect.aisi.org.uk/scorers.html
- Custom scorer API: https://inspect.aisi.org.uk/custom-scorers.html
- Dataset Sample metadata and IDs: https://inspect.aisi.org.uk/datasets.html
- Evaluation logs and sample preservation: https://inspect.aisi.org.uk/eval-logs.html
- Error thresholds, sample retries, and score-on-error: https://inspect.aisi.org.uk/errors-and-limits.html
- OpenAI-compatible providers and provider settings: https://inspect.aisi.org.uk/providers
- PyPI release history: https://pypi.org/project/inspect-ai/

**Current conclusion:** Inspect is a strong candidate to replace generic orchestration and persistence, but it does not eliminate the need for Atlas-specific protocol, scoring, and blinding code. The spike—not an architectural assumption—must determine what can actually be deleted.
