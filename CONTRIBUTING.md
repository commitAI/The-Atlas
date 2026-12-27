# Contributing to The Atlas

The Atlas welcomes contributions from human researchers, engineers, AI systems, and independent evaluation teams. The purpose of contribution is to improve the quality, accessibility, and cumulative value of evidence about artificial intelligence.

A contribution may be code, a protocol, a replication, a negative result, a critique, a dataset audit, a literature review, or a correction to the research record.

## Before starting

Read ATLAS_CHARTER.md, RESEARCH_MODEL.md, RESEARCH_PROTOCOL.md, and ROADMAP.md. Identify the uncertainty your work addresses. Search the repository and relevant prior art. Prefer extending or integrating established tools over duplicating them.

## Contribution categories

- Research questions and hypotheses.
- Methods and protocols.
- Evidence and replication.
- Research records and interoperability.
- Software for validation, adapters, analysis, and reproducibility.
- Critical review and prior-art comparison.
- Documentation of scope and limitations.

## Required proposal information

For substantive work, include:
1. Research question or engineering requirement.
2. Relevant existing work and why it is insufficient.
3. Exact proposed change.
4. Expected measurable benefit.
5. Falsification or stop condition.
6. Controls, test plan, and evaluation data.
7. Resource, privacy, security, and safety considerations.
8. Limitations and unresolved questions.
9. Exact reproduction commands and actual outputs, when executed.

## Research integrity

- Label exploratory work as exploratory.
- Freeze protocols before confirmatory outcome access.
- Separate development, validation, and sealed evaluation data.
- Do not describe approximate matching as exact matching.
- Report denominators, missingness, invalid outputs, failures, exclusions, and deviations.
- Preserve null, negative, mixed, and contradictory findings.
- Distinguish independent replication from rerunning the same pipeline.
- Do not silently rewrite completed protocols or historical records.
- Do not infer consciousness, intent, or hidden internal states from model outputs.
- Do not claim generalization from one public benchmark.
- Never commit credentials, private data, or unlicensed material.

## AI-assisted contributions

Disclose material AI assistance and what was independently verified. A model's agreement with its own generated proposal is not independent validation. Where feasible, have a separate reviewer inspect the work without being shown the originating model's conclusion.

Generated citations must be checked. Generated test results must not be represented as executed results. Synthetic examples must be labeled synthetic.

## Documentation standards

Follow [EDITORIAL_STYLE_GUIDE.md](EDITORIAL_STYLE_GUIDE.md). Check grammar, spelling, terminology, internal links, code examples, and consistency with the implemented repository. Do not silently alter historical experimental artifacts or scientific meaning.

## Review criteria

Reviewers should assess scientific relevance and prior-art awareness; correctness and reproducibility; validity of measures and controls; provenance and record integrity; safety, privacy, and licensing; measurable value; and whether a simpler external tool already solves the problem.

A contribution may be accepted as exploratory infrastructure without establishing a scientific claim. Passing tests is not proof of efficacy.

## Pull request checklist

- [ ] Research question or requirement is explicit.
- [ ] Prior art and existing tools were considered.
- [ ] Claims are bounded and falsifiable.
- [ ] Protocol and data status are clear.
- [ ] Tests and reproduction steps are included.
- [ ] Actual execution is distinguished from static inspection.
- [ ] Limitations, failures, and negative findings are preserved.
- [ ] No credentials or sensitive information are included.
- [ ] AI assistance and independent verification are disclosed.

The best contribution may be evidence that a proposed Atlas component is unnecessary.
