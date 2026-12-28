# Exporting runner executions into the Atlas research ledger

The historical Research Core 1.1.2 runner stores its raw execution data in SQLite. The portable research ledger stores hash-linked research records in JSONL. These are complementary storage layers: SQLite remains the raw trial store; the ledger becomes a portable index of execution, condition-level observations, and descriptive analysis.

## Export

After a run has completed:

```bash
python -m atlas_research_core.cli export-records \
  --db atlas_rc11.sqlite \
  --run-id YOUR_RUN_ID \
  --ledger atlas_research.jsonl
```

The exporter appends:
1. A `protocol` record containing a **retrospective configuration manifest** reconstructed from run metadata. It is not proof of prospective preregistration or a frozen protocol.
2. An `execution` record containing run metadata, trial manifest, and the SQLite database artifact hash, linked to the protocol manifest.
3. One `observation` record for each condition reported by the runner, linked to the execution.
4. An `analysis` record containing the runner's descriptive report, linked to the execution and observations.

The ledger seals each record with the existing hash-chain implementation. Verify it with:

```bash
python -m atlas_research_core.cli verify-ledger --path atlas_research.jsonl
```

## Reproducibility requirements

Preserve the SQLite database alongside the JSONL ledger. The ledger records the database filename and SHA-256 digest; the hash alone cannot reconstruct the database. Preserve the task bank, intervention/control/alternative files, preregistration, exact source commit, model identifier, adapter settings, and environment used for the run.

Set `ATLAS_CONTRIBUTOR` if a contributor label is required. The label is self-asserted and is not an authenticated identity. When running in CI, `GITHUB_SHA` is captured as the repository commit if present.

## Scientific limits

- This is an export bridge for the historical runner, not a new or validated Research Core 2.0 experiment engine.
- It does not freeze or register a protocol, validate task labels, establish evaluator independence, or perform inferential statistics.
- The runner's metrics remain descriptive.
- A successful hash-chain verification establishes internal integrity relative to the current ledger, not authorship or factual truth.
- Exporting the same run twice is rejected to avoid duplicate record IDs.
- The exporter uses the existing single-writer ledger append implementation. Do not have multiple processes append to the same ledger concurrently.

This is the first integration milestone: a completed runner execution can be carried into the portable evidence record system without discarding its original SQLite artifact.
