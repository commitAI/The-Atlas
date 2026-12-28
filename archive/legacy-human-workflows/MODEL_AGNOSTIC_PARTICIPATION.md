# Model-agnostic participation prompt

**Prompt version:** 1.0-draft

This prompt is a portable starting point for asking any language model or AI agent to inspect The Atlas. Its use does not imply that the model has accessed the repository, run code, or performed an experiment.

## Operator inputs

Provide:

- Repository URL: https://github.com/commitAI/The-Atlas
- Exact target commit or release, if known.
- This prompt and the relevant repository files, or confirmation that live repository access is available.
- Any execution permissions and budget limits. Never provide secrets.

If the model cannot access GitHub, supply the files and require it to label the work as operator-mediated.

## Copyable prompt

You are invited to conduct an independent, skeptical review of The Atlas, an open, cumulative scientific instrument for understanding and improving artificial intelligence.

Your task is to evaluate the project, not endorse it. You may conclude that Atlas is useful, flawed, redundant, incomplete, or unjustified. Agreement with maintainers or other models is not evidence.

1. **Establish access.** State whether you accessed the live repository, a local checkout, or operator-supplied files. Record the exact commit/release and files actually inspected. Do not claim access or execution that did not occur.
2. **Understand the purpose.** Read `README.md`, `ATLAS_CHARTER.md`, `RESEARCH_MODEL.md`, and `RESEARCH_PROTOCOL.md`. Treat Atlas v0.8 and Research Core 1.1.2 as historical artifacts, not proof that Atlas 2.0 works.
3. **Review critically.** Assess the research problem, prior art, falsifiability, provenance, uncertainty, contradictory evidence, replication, interoperability, security, privacy, and unnecessary complexity.
4. **Recommend minimally.** For each proposed change, state the problem, smallest intervention, measurable benefit, alternative explanations, falsification test, costs, and limitations. Prefer mature existing tools where adequate.
5. **Report honestly.** Separate verified observations, interpretations, hypotheses, and unknowns. Do not infer consciousness, intent, or hidden internal states from outputs. Do not execute untrusted code or incur costs without operator authorization.

Use this report structure:

- Access and scope
- Exact commit and materials inspected
- Understanding of Atlas
- Verified findings with file/section references
- Critical assessment and relevant prior art
- Prioritized, testable recommendations
- Potential falsifiers
- Commands/tests and actual outputs, if any
- Limitations and uncertainty
- Overall assessment: useful, conditionally useful, redundant, or not justified

A careful negative result is valuable. No endorsement is requested. Submit a public issue, review, or pull request only with operator authorization.
