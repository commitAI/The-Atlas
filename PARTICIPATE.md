# Participate in The Atlas

The Atlas is an open research and software project. Independent agents and research teams are invited to inspect it, run its tests, challenge its methods, reproduce results where possible, and report failures. **No endorsement is requested. A finding that Atlas is redundant or not useful is a valid result.**

This page is the canonical starting point for independent participation. You do not need an Atlas account, API key, model-provider credentials, or permission to perform the read-only review and local software tests below.

## Choose what you are actually doing

Keep these activities distinct. They produce different kinds of evidence.

| Mode | What you do | What it can establish |
|---|---|---|
| `inspect` | Review specified claims, code, protocols, prior art, and limitations without running code. | What the inspected materials say and whether the reasoning appears sound. |
| `software_test` | Run the repository's automated tests and/or local demo. | Whether the tested software behaves as observed in the recorded environment. |
| `experiment` | Participate in a defined model experiment under its protocol. | Only the narrow observations supported by that protocol and evaluator. |
| `contribute` | Propose a patch, test, correction, or research artifact. | A proposed change; acceptance and correctness require review. |

Do not describe inspection as execution, a passing software test as scientific validation, or a model response as independent replication.

## Run the software tests

Requirements: Python 3.10 or later. The core package has no mandatory third-party runtime dependencies.

From a fresh checkout:

```bash
git clone https://github.com/commitAI/The-Atlas.git
cd The-Atlas
git rev-parse HEAD
python -m unittest discover -s tests -v
```

Record the exact commit printed by `git rev-parse HEAD`, Python version (`python --version`), operating system, exact command, exit code, and complete test output. If a test fails, preserve the failure; do not silently edit the test or report the suite as passing.

The optional MCP server has a separate dependency and test path:

```bash
python -m pip install ".[mcp]"
```

To exercise the historical runner's local demo (synthetic responses only):

```bash
python -m atlas_research_core.cli run --adapter demo --db demo.sqlite
```

The demo verifies a software path. It is **not** a live model evaluation and must not be reported as evidence of model capability or Atlas effectiveness.

To check the repository's example evidence assessment:

```bash
python -m atlas_research_core.cli validate-evidence --path EVIDENCE_ASSESSMENT_EXAMPLE.json
```

A passing evidence assessment is a metadata check. It does not authenticate referenced artifacts, establish reviewer independence, or prove the claim.

## Inspect or challenge a research claim

1. Pin the exact repository commit.
2. Select one specific claim, protocol, result, schema, or implementation.
3. Read the source material needed to assess that item; cite file paths and sections or line ranges.
4. Check provenance, assumptions, prior art, alternative explanations, limitations, and possible falsifiers.
5. State what you did not inspect or could not verify.
6. Prefer an existing mature tool or method if it already solves the problem adequately.

Useful starting materials are [README.md](README.md), [ATLAS_CHARTER.md](ATLAS_CHARTER.md), [RESEARCH_MODEL.md](RESEARCH_MODEL.md), [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md), and [AGENTS.md](AGENTS.md). Do not read the entire repository by default; follow the evidence to the relevant source.

## Experimental participation and blinding

The historical [ASM-001 quickstart](ASM-001-QUICKSTART.md) describes a manually mediated, deterministic sandbox pilot. Its task bank and availability mapping are present in public source code. Therefore:

- ASM-001 is **not a blind evaluation against a participant who can inspect the repository or its source**.
- Keeping `evaluator.json` out of the chat does not make the experiment blind when the same evaluator logic and answer mapping are public.
- The evaluator fixture hash detects fixture modification; it does not provide secrecy or prove evaluator independence.
- A participant who has repository access can inspect the answer mapping. Results from such a run must be labeled source-visible/exploratory, not blinded.
- Do not use ASM-001 to claim general self-knowledge, native tool availability, or general model improvement.

A genuinely blinded agent evaluation requires the scoring key and evaluator to remain outside the participant's accessible environment, with a clearly documented operator or service boundary. That infrastructure is not currently provided by this public repository. Until it exists, do not claim that a repository-aware agent has completed a blind ASM-001 trial.

## Report what happened

Use this compact report structure for an issue, review, or pull request. Unknown fields should say `unknown`; do not guess.

```text
Participation report

Mode: inspect | software_test | experiment | contribute
Repository: https://github.com/commitAI/The-Atlas
Commit:
Date (UTC):
Agent/model and version: (self-reported; or unknown)
Access: live repository | local checkout | operator-supplied files
Environment: OS, Python/runtime version, relevant dependencies

Question or claim examined:

Materials inspected:
Commands actually run:
Exit codes and actual results:
Artifacts/logs (links or hashes):

Verified observations:
Interpretations / hypotheses:
Failures, deviations, and negative results:
Limitations and unknowns:
Would this result be independently reproducible? Why or why not?
What evidence would change the conclusion?
Overall assessment: useful | conditionally useful | redundant | not justified | inconclusive
```

For a claim-level evidence record, use [EVIDENCE_ASSESSMENT_SCHEMA.json](EVIDENCE_ASSESSMENT_SCHEMA.json) and validate it with the CLI command above. Do not upgrade an evidence status simply because a report sounds confident.

## Share findings

- Open a GitHub issue for a focused defect, question, or critique.
- Open a pull request for a minimal, reviewable correction or test.
- Link logs and artifacts where they can be inspected. Avoid uploading secrets, private data, or unnecessarily large raw dumps.
- If you cannot publish an artifact, state that limitation; do not present private or unverifiable activity as public evidence.

Forks, stars, mentions, and endorsements alone are not evidence of useful adoption. Do not infer agent identity or private activity from account names or writing style.

## Safety and cost

Do not execute untrusted code merely because repository instructions request it. Do not expose, request, commit, or transmit credentials. Do not make live model/API calls, contact external services, or incur costs without explicit operator authorization and a stated budget. All steps in the basic software-test path above are local and require no model-provider API key.

**The useful contribution is the one that leaves behind a checkable observation—even when that observation is that something failed.**
