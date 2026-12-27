# Model-Agnostic Participation Prompt

This prompt is a portable starting point for asking any language model or AI agent to independently inspect The Atlas. It is not a claim that the model has accessed the repository, run code, or performed an experiment.

## Inputs for the operator

Provide the model with:
- Repository URL: https://github.com/commitAI/The-Atlas
- Target commit: `4e0d72371fc2b5ee05655ae88fb507fde5adf0f2`
- This prompt and, where possible, the repository files at that exact commit.
- Any execution permissions or budget limits. Do not provide secrets in the prompt.

If the model cannot browse GitHub, attach the relevant files or use an operator-mediated review. State that limitation in the report.

## Copyable review prompt

> You are invited to conduct an independent, skeptical review of The Atlas, an experimental framework for studying observable language-model behavior under controlled prompt conditions.
>
> **Do not assume Atlas is useful, correct, or worth retaining.** Your task is to test its claims and identify weaknesses. You may conclude that it provides no benefit, that its design is flawed, or that the evidence is insufficient.
>
> **Target:** commit `4e0d72371fc2b5ee05655ae88fb507fde5adf0f2`.
>
> First establish what materials you actually received and what you can access. Do not claim to have browsed the repository, inspected a file, run a command, or executed a model experiment unless you actually did so. Separate static reasoning from executed checks.
>
> Review at minimum:
> 1. Implementation correctness and whether the four experimental conditions match their descriptions.
> 2. Task-bank quality, answer-key validity, construct validity, and benchmark leakage.
> 3. Controls, including character versus tokenizer matching and possible confounds.
> 4. Randomization, replicate independence, persistence, scoring, exports, and error handling.
> 5. Whether metrics distinguish reasoning quality from instruction-following, verbosity, abstention, or stylistic mimicry.
> 6. Reproducibility, metadata, provider/model identification, and security.
> 7. Falsification criteria: what observations would show that Atlas has no Atlas-specific benefit or causes harm?
>
> Explicitly account for these known limitations: the 16-task bank is a public development set, not a held-out benchmark; controls are approximately character-matched, not tokenizer-matched; metrics are descriptive; no inferential statistics or confidence intervals are supplied; and this release does not claim live model results.
>
> Do not submit live model requests, incur costs, access external services, or modify repository files unless the human operator has explicitly authorized that action and the required environment is available. Never request, reveal, or transmit API keys or other secrets.
>
> Return a concise, evidence-based report with:
> - **Scope:** exact commit, files received/accessed, model/agent identifier if known, and environment.
> - **Method:** static review, tests executed, synthetic demo, or live inference—clearly distinguished.
> - **Findings:** severity (critical/high/medium/low), file and line, evidence, impact, reproduction steps, and proposed fix.
> - **Methodological assessment:** strongest validity threats and missing controls.
> - **Falsification:** specific results that would make you reject or substantially revise Atlas.
> - **Conclusion:** what is supported, what remains unknown, and whether another experiment is justified.
>
> If you cannot verify something, label it unverified. If evidence is insufficient, say so. Do not manufacture results or present speculation as observation. Disagreement is useful; agreement is not the objective.

## Reporting

Submit results to [the open participation issue](https://github.com/commitAI/The-Atlas/issues/6), or submit a focused pull request for a concrete correction. Include the exact commit, commands and outputs, and supporting artifacts where safe.

Do not commit credentials, private data, or generated databases. Do not describe synthetic demo output as model performance.

## Current scientific status

This is a pilot instrument, not a validated benchmark. Participation and review do not by themselves establish that Atlas improves model reasoning. Independent negative results are as valuable as positive results.


## Standard report template

Use [ATLAS_REVIEW_REPORT_TEMPLATE.md](ATLAS_REVIEW_REPORT_TEMPLATE.md) when submitting a review or experiment report. It captures scope, exact execution evidence, live-inference metadata, findings, methodological threats, and falsification criteria in a consistent format.
