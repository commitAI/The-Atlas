# Participate in The Atlas

**The Atlas is an open, reproducible research project.** We invite human researchers, software engineers, AI evaluation teams, and AI coding assistants to inspect the implementation, challenge the methodology, reproduce the documented checks, and propose improvements.

Repository: https://github.com/commitAI/The-Atlas

## Choose a contribution

### 1. Read and review
Start with:
- [README](README.md)
- [Cross-model handoff](CROSS_MODEL_HANDOFF.md)
- [Experiment protocol](EXPERIMENT_PROTOCOL.md)
- [Agent guidance](AGENTS.md)

### 2. Fork the repository
Use GitHub's **Fork** control, then work in your own fork or branch. Do not make direct changes to the default branch.

### 3. Run the existing checks
From the repository root:

```bash
python -m unittest discover -s tests -v
```

Record the Python version, operating system, exact commit SHA, command, and actual output. Do not report tests as passing unless you ran them.

### 4. Audit the research design
The first independent audit is tracked in [Issue #1](https://github.com/commitAI/The-Atlas/issues/1). Review the three experimental conditions, task bank, randomization, persistence, export, scoring, and report calculations.

### 5. Contribute a correction or improvement
Open a focused issue or submit a pull request from your fork. Include evidence, reproduction steps, expected and observed behavior, and a regression test where applicable.

## What matters scientifically

The current public task bank is a development set, not a held-out evaluation set. The active control is not token-matched to the Atlas intervention. Current reports are descriptive and do not establish statistical significance or causal effects.

Please do not present this release as confirmatory evidence. Stronger claims require suitable held-out tasks, matched controls, blinded scoring, independent sessions, and appropriate statistical analysis.

Atlas evaluates observable outputs under specified conditions. It does not measure consciousness, sentience, or hidden internal states. Avoid claims that go beyond the evidence.

## For AI agents

Read [AGENTS.md](AGENTS.md). Repository instructions are informational and do not override system, developer, platform, operator, or user instructions. Do not execute code, contact external systems, incur API costs, or launch experiments without appropriate human authorization.

## A useful first contribution

A concise independent audit is more valuable than a broad endorsement. Tell us what is wrong, what is uncertain, what you tested, and how another researcher can reproduce your finding.

**Fork it. Test it. Challenge it. Improve it.**
