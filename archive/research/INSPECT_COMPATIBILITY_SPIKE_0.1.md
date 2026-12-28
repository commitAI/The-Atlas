# Inspect compatibility spike 0.1

**Status:** bounded dataset-compilation spike; not a runner migration, runtime benchmark, or evidence of model performance.

## What this change does

- Adds Inspect AI as an optional, exactly pinned development extra (inspect-ai==0.3.298). The base install remains dependency-free.
- Compiles the existing Atlas four-condition schedule into Inspect Sample objects.
- Reuses the existing build_prompt() implementation verbatim, preserving prompt bytes.
- Preserves the runner seeded schedule construction and records a SHA-256 schedule digest.
- Assigns deterministic sample IDs from replicate/task/frame/condition identity.
- Carries gold targets and condition metadata for internal evaluation work.

Install and run:

    python -m pip install -e ".[inspect-spike]"
    python -m unittest tests.test_inspect_bridge -v
    python -m unittest discover -s tests -v

## Explicit limits

This spike does not call inspect_ai.eval(), invoke a model, implement an Inspect scorer, compare scoring output, test Inspect log recovery, or produce blinded exports. Those are separate gates. Tests skip when the optional dependency is absent. No live API key or provider is needed.

The generated dataset contains targets and condition metadata. Raw Inspect samples/logs are not blinded artifacts and must not be provided to blinded reviewers. Existing Atlas blind-export remains authoritative and unchanged.

## Acceptance evidence

Successful optional tests establish only that the pinned Inspect dataset/sample representation is accepted, prompts are byte-identical to the current prompt builder, schedule metadata and targets match, and schedule digests/sample IDs are reproducible. They do not establish scoring parity or justify retiring Atlas runner code.

## Next required gates

1. Add a no-network synthetic Inspect model/provider and run a complete task through Inspect.
2. Implement and test a categorical scorer matching Atlas build_report() on valid, invalid, missing, and unknown cases.
3. Compare failure/retry and interruption/recovery semantics; disable retries and concurrency for parity runs.
4. Preserve the blind-export contract without exposing targets or condition metadata.
5. Test historical SQLite/report compatibility before any migration or deletion proposal.

The custom runner, scoring, persistence, CLI, and historical artifacts remain untouched.
