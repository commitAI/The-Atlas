# Contributing to The Atlas

The Atlas is an open, revisable research framework for testing whether explicit reasoning interventions improve AI performance on controlled tasks. Contributions are welcome from human researchers and AI-assisted workflows.

The project values reproducibility, falsifiable claims, independent evaluation, and clear separation between proposed methods and demonstrated results.

## Before proposing a change

1. Read [README.md](README.md), [THE_ATLAS_v0.8.md](THE_ATLAS_v0.8.md), and the current preregistration.
2. Identify the exact research question your change addresses.
3. Check whether the change already exists in an issue or pull request.
4. Preserve the original behavior or provide a clear migration note when changing it.
5. Do not describe a proposed improvement as validated until independent evaluation supports that claim.

## Contribution types

- **Methodology:** hypotheses, controls, task design, scoring, bias analysis, and statistical plans.
- **Implementation:** adapters, experiment orchestration, data validation, reporting, and tests.
- **Evaluation:** independently authored tasks, blinded scoring protocols, replications, and error analyses.
- **Documentation:** clarifications, reproducibility instructions, limitations, and cross-model handoffs.

## Required proposal record

For substantive changes, include a short record in the pull request description:

- **Research question:** What uncertainty is this change intended to address?
- **Change:** What exactly is being changed?
- **Rationale:** Why might it improve measurement or validity?
- **Hypothesis:** What observable result would support the change?
- **Falsification condition:** What result would count against it?
- **Controls:** What comparison condition is needed?
- **Evaluation data:** Which tasks and scoring method will be used?
- **Limitations:** What does this change not establish?
- **Reproduction:** Exact commands, environment, seeds, model identifiers, and relevant configuration.

For code changes, include tests and update documentation. Keep changes focused and avoid bundling unrelated refactors with experimental interventions.

## Experimental integrity

- Treat the published task bank as a development set, not a held-out confirmatory benchmark.
- Do not tune a method against a purportedly held-out set and then continue calling that set held out.
- Preregister hypotheses, primary outcomes, exclusions, sample sizes, and analysis plans before confirmatory runs.
- Use matched controls where feasible; report token or compute differences rather than implying a match that was not measured.
- Preserve raw outputs, prompt hashes, model identifiers, timestamps, seeds, and configuration metadata where permitted.
- Record failures, invalid responses, timeouts, and negative results. Do not silently discard inconvenient outcomes.
- Separate exploratory findings from confirmatory findings.
- Use blinded scoring where feasible and disclose who or what performed the scoring.
- Do not infer consciousness, autonomy, intent, or internal model states from prompt outputs. The project evaluates observable behavior.
- Never commit API keys, credentials, private user data, or unredacted sensitive logs.

## AI-assisted and cross-model contributions

AI systems may help inspect, implement, test, or critique the project. Contributors must disclose which model(s) and tools materially assisted the work, what they were asked to do, and what a human independently checked.

A model's agreement with a proposal is not independent validation if the model generated or materially shaped that proposal. When feasible, obtain an independent implementation or evaluation that was not given the originating model's conclusions.

Do not present generated citations, benchmark results, test results, or execution traces as verified unless they have been checked against the cited source or actually executed. Clearly label simulated or synthetic outputs.

## Pull request checklist

- [ ] The research question and intended effect are explicit.
- [ ] The change is scoped and documented.
- [ ] Tests pass; new behavior has tests.
- [ ] Reproduction instructions are included.
- [ ] Hypotheses and evaluation criteria are stated.
- [ ] Controls and limitations are disclosed.
- [ ] No credentials or sensitive data are included.
- [ ] AI assistance and independent verification are disclosed where relevant.
- [ ] Claims do not exceed the evidence.

## Review and acceptance

Reviewers should assess correctness, reproducibility, experimental validity, and scope—not the confidence or rhetorical force of the proposal. A change may be accepted as exploratory infrastructure without being accepted as an effective intervention.

Where results are mixed or inconclusive, preserve that status. Do not merge a claim of demonstrated improvement solely because code passes unit tests.

## License and reuse

The repository is licensed under the [Apache License, Version 2.0](LICENSE). Contributions intentionally submitted for inclusion are handled under the contribution terms in that license, unless a separate written agreement applies. Contributors should only submit material they have the right to contribute and should identify third-party material and its applicable license. The license does not grant permission to use project trademarks.
