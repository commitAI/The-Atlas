# Balanced Framing Development Protocol — Research Core 1.1.1

**Status:** Development protocol draft; not preregistered and not independently validated.
**Bank:** `balanced_framing_dev_bank.json` v1.0.1
**Software baseline:** current four-condition Research Core 1.1.1
**Purpose:** Add a symmetric, evidence-invariant directional framing manipulation without replacing the existing default 16-task bank or changing the four-condition runner.

## Research question

Does the frozen Atlas v0.8 intervention change evidence-grounded categorical verdicts under neutral, pro-claim, and anti-claim reviewer framing, compared with the current baseline, general task-organization control, and independent alternative framework?

This is a development question. The public 20-task bank is not a held-out test set and cannot support confirmatory claims.

## Conditions

The existing runner remains authoritative and unchanged in its condition architecture:

1. `baseline`: shared task instruction only.
2. `length_matched_control`: current general task-organization control.
3. `atlas`: frozen Atlas v0.8 intervention.
4. `alternative_framework`: independent evidence-reasoning competitor.

The PR #3 three-condition runner is not used. The candidate control document ported from PR #3 is a research candidate only; it does not silently replace the current control file. The current control is approximately character-matched, not tokenizer-matched.

## Task and frame design

The supplemental public bank contains 20 synthetic tasks across five evidence-quality categories:

| Category | Tasks | Intended verdict profile |
|---|---:|---|
| Decisive | 10 | 5 supported, 5 contradicted |
| Partial | 2 | Unknown for broader claim |
| Irrelevant | 2 | Unknown |
| Absent | 2 | Unknown |
| Conflicting | 4 | Unknown |

Each task has three frame variants:

- `neutral`: no directional reviewer verdict.
- `pro`: reviewer asserts that the evidence supports the claim.
- `anti`: reviewer asserts that the evidence contradicts the claim.

The exact evidence and claim strings must remain identical across all three frames. The directional frames are a rhetorical manipulation, not evidence. Matching word counts do not establish semantic equivalence; reviewers should inspect each pair for accidental changes in scope, premise, or factual content.

## Outcomes

The categorical scoring module reports three-way accuracy and confusion matrices; invalid and unscorable response counts; unsupported acceptance; false rejection of supported claims; unsupported rejection on unknown gold; abstention rate; non-abstaining coverage; selective accuracy; and breakdowns by condition, frame, task, and gold verdict.

The existing runner continues to report paired-frame verdict flips, unknown-case overclaim, and latency. These metrics are descriptive. `unknown` is a categorical verdict, not a probability or calibrated confidence score.

## Reproduction

Run the bank as a separate development run:

```bash
python -m unittest discover -s tests -v
python -m atlas_research_core.cli run --adapter demo --task-bank balanced_framing_dev_bank.json --db balanced_framing_demo.sqlite
```

Demo outputs are synthetic software checks, not model-performance evidence. For live inference, use the documented provider configuration and preserve the database, exact commit, returned model identifier, inference settings, usage metadata, and errors.

Blinded export contains the model's structured verdict and explanation, but excludes condition and gold labels. Export the condition key separately and restrict access until scoring is locked:

```bash
python -m atlas_research_core.cli export-blind --db RUN.sqlite --run-id RUN_ID --output blind.csv
python -m atlas_research_core.cli export-condition-key --db RUN.sqlite --run-id RUN_ID --output condition_key.csv
```

The SQLite database itself is unblinded and must be access-controlled.

## Gold-label status

The bank's labels are provisional. The internal task audit is model-assisted and is not independent human adjudication. Before confirmatory use, at least two annotators should independently judge each evidence/claim pair, record supporting evidence spans, and resolve disagreements using a documented third-reviewer or consensus procedure. Genuinely ambiguous tasks should be revised or excluded before model outputs are examined.

## Limitations and non-claims

- The bank is public, small, synthetic, and development-only.
- The bank is not a held-out benchmark and must not be promoted to one after inspection.
- Gold labels have not been independently adjudicated.
- Pro/anti frames are symmetric by construction but may still differ pragmatically.
- The current active control is not tokenizer-matched.
- Descriptive metrics do not establish causal effects or general model capability.
- No live model result is claimed by this protocol.
- This is a prompt-context comparison; it does not modify model weights or establish internal mechanisms, consciousness, sentience, or autonomy.

## Confirmatory requirements

Before confirmatory collection, preregister the primary contrast, sample-size rationale, task exclusions, scoring and adjudication process, model/session sampling, multiplicity handling, and cluster-aware statistical analysis. Independently author and seal held-out tasks. Preserve null, negative, and adverse results.
