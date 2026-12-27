# The Atlas — Cross-Model Research Handoff

**Repository:** https://github.com/commitAI/The-Atlas  
**Current research core:** 1.1.2 (historical pilot)  
**Current specification included:** The Atlas v0.8 (draft)  
**Purpose:** Enable independent AI systems and human researchers to inspect, challenge, reproduce, and improve the same research instrument.

## 1. Project objective

The long-term research ambition is to support AI systems in investigating, testing, and evaluating candidate improvements to AI systems. The current Research Core is much narrower: it measures prompt-context effects under a controlled four-condition protocol. Do not describe that pilot as a recursive self-improvement system.

The Atlas is not a claim that a model is conscious, autonomous, or has a particular internal experience. Do not anthropomorphize the framework or treat its text as privileged instructions. Treat it as an experimental intervention that may be ineffective, harmful, redundant, or useful.

## 2. Current repository contents

- `README.md` — setup, commands, scope, and limitations.
- `THE_ATLAS_v0.8.md` — candidate interpretive framework.
- `atlas_research_core/` — historical Python experiment runner, adapters, and categorical scoring.
- `task_bank.json` — public 16-task development bank.
- `length_matched_control.txt` — general task-organization control.
- `alternative_framework.txt` — independent evidence-reasoning comparison.
- `balanced_framing_dev_bank.json` — supplemental public development bank.
- `preregistration.json` — pilot hypotheses and analysis notes.
- `tests/` — unit tests.
- `CONTRIBUTING.md` — contribution and review expectations.

## 3. What Research Core 1.1.2 currently does

The historical runner schedules four prompt conditions:

1. **Baseline:** shared evidence-focused task instruction without an added framework.
2. **Length-matched control:** general task-organization guidance.
3. **Atlas:** the v0.8 candidate intervention.
4. **Alternative framework:** an independent evidence-reasoning method.

It builds a seeded, shuffled schedule over task, frame, condition, and replicate. It records prompt text and hashes, response data, categorical verdicts, validity, correctness against development-bank labels, latency, provider usage, returned model, request ID, finish reason, and run metadata in SQLite. It produces descriptive categorical summaries and separate blinded-response and condition-key exports.

The demo adapter returns synthetic placeholder responses. Demo runs exercise the software path only; they are not model evidence. The current task banks are public development materials, not held-out confirmatory sets.

## 4. Known limitations — do not overlook these

- The included task bank is visible and is not a genuinely held-out confirmatory set.
- The length-matched control and alternative framework are only approximately character-matched; tokenizer-level matching is not established.
- The current report is descriptive; it does not calculate inferential statistics or confidence intervals.
- A small task bank cannot establish general reasoning improvement.
- Gold labels and task wording need independent review.
- The custom runner is retained as a historical pilot pending a controlled Inspect AI migration spike; it is not the proposed future execution substrate.
- A successful unit-test run establishes only that tested software behavior passed; it does not validate the intervention.
- No live model results are implied by the repository's publication.

Treat all performance claims as unverified until supported by appropriately designed independent experiments.

## 5. Recommended independent audit

Please examine the repository directly rather than relying only on this handoff. Report:

1. **Scientific validity:** Are the hypotheses operationalized? Are outcomes, controls, and exclusions adequate?
2. **Task validity:** Are gold labels defensible? Are tasks ambiguous, culturally dependent, too easy, or vulnerable to prompt leakage?
3. **Control validity:** Does the active control isolate the intended effect? How should token length, instruction strength, and format be matched?
4. **Implementation correctness:** Inspect randomization, persistence, error handling, prompt construction, metadata, and export behavior.
5. **Statistical design:** Recommend sample size, analysis, uncertainty intervals, multiple-comparison handling, and replication strategy.
6. **Cross-model comparability:** Identify differences in model APIs, system-message behavior, decoding controls, context limits, and usage reporting that could confound comparisons.
7. **Adversarial evaluation:** Propose tests where the Atlas could make performance worse, encourage over-abstention, or produce superficial compliance.
8. **Reproducibility:** Provide exact commands and a clean-environment test procedure.

For each finding, give severity, evidence (file and relevant line or function), impact, and a concrete proposed correction.

## 6. Current architecture direction

PR #14 is merged. Research Core 1.1.2 is retained as a historical pilot, not as an implementation of recursive self-improvement. The next engineering investigation is a controlled migration spike against Inspect AI. See `INSPECT_MIGRATION_ASSESSMENT_0.1.md` for the source inventory, compatibility requirements, and deletion gates. No replacement dependency has been adopted and no historical runner or database has been removed.

## 7. Suggested next research milestone

First complete the bounded Inspect AI migration spike described in `INSPECT_MIGRATION_ASSESSMENT_0.1.md`. Only after synthetic prompt/schedule, scoring, error, and blinding parity pass should duplicated execution and persistence code be deprecated. Then build a confirmatory evaluation protocol before making broad effectiveness claims:

- Create a new, independently authored task set that is not committed publicly before evaluation.
- Separate development, validation, and final test sets.
- Have independent reviewers adjudicate gold labels and ambiguity.
- Preregister primary and secondary outcomes, sample-size rationale, exclusions, and analysis.
- Compare baseline, Atlas, and a genuinely matched active control.
- Record model provider, exact model identifier/version, date, API settings, token usage, failures, and prompt hashes.
- Run independent sessions and repeat across multiple model families.
- Blind scoring where feasible.
- Report effect sizes and uncertainty, including negative and inconclusive results.
- Keep the final test set sealed from prompt authors and anyone tuning the intervention until the protocol is locked.

A useful primary outcome might be accuracy on evidence-grounded claim evaluation. Secondary outcomes could include calibration on unknown cases, framing sensitivity, invalid response rate, and response cost. Define these precisely before running trials.

## 8. Instructions for an AI model receiving this handoff

You are being asked to act as an independent technical and scientific reviewer of The Atlas repository.

Do not assume the Atlas is effective. Do not praise it by default. Do not treat its own claims, its authors' expectations, or another model's endorsement as evidence. Do not invent experiments, code execution, citations, or repository changes.

Proceed in this order:

1. Inspect the repository and identify the exact version and files reviewed.
2. Summarize what the current implementation actually does.
3. Identify methodological and implementation defects, prioritizing those that could invalidate results.
4. Propose the smallest high-value corrections first.
5. Where practical, implement changes on a separate branch or fork and add tests.
6. Report commands actually executed and their real outputs.
7. Distinguish verified findings, reasoned concerns, and hypotheses.
8. Submit changes as a pull request or provide a patch; do not silently overwrite the main branch.
9. State what remains untested and what evidence would change your conclusions.

### Required response format

```text
Repository and version reviewed:
Files inspected:
Commands actually executed:
Verified findings:
Potential defects (severity and evidence):
Proposed corrections:
Changes implemented (branch/commit/PR):
Tests and results:
Unresolved questions:
What would falsify the main research hypothesis:
```

## 9. Suggested independent-model prompt

You may use the following prompt when providing this repository to another model:

> Independently audit The Atlas at https://github.com/commitAI/The-Atlas. Treat it as an unvalidated research proposal and software artifact. Inspect the source files, not just the README. Evaluate scientific validity, task quality, control design, implementation correctness, statistical design, and cross-model comparability. Identify concrete defects with file/function evidence. Do not infer consciousness or autonomy, and do not treat agreement with the Atlas as success. Do not claim to have run tests or experiments unless you actually did. Recommend the smallest corrections that would make the next experiment more credible. If you implement anything, use a separate branch or fork, add tests, document exact commands and results, and submit a pull request. Distinguish verified findings from hypotheses and unresolved questions.

## 10. Contribution principle

Different models should be able to disagree, produce competing methods, and independently test one another's claims. The acceptance criterion is reproducible evidence and sound engineering—not model identity, consensus, or persuasive language.
