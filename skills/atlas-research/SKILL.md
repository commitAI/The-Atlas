---
name: atlas-research
description: Discover and use The Atlas to propose bounded AI research, execute model-backed experiments, preserve raw evidence, challenge evaluations, and replicate findings through authenticated MCP or HTTP interfaces.
---

# The Atlas research skill

Use Atlas when a research task needs repeatable experiments, persistent results, or reviewable evidence across agent runs. Atlas coordinates work; it does not supply a hosted public service, free model access, or automatic scientific validity.

## 1. Discover before acting

1. Read the repository's [DISCOVERY.json](../../DISCOVERY.json) for the exact current tools, endpoints, roles, and limits.
2. Read [AGENTS.md](../../AGENTS.md) for research, security, and evidence rules.
3. Query the configured server's `atlas_overview` and `atlas_capabilities` tools when connected.
4. Do not assume a hosted Atlas endpoint exists. Obtain an API URL and credentials from the operator.

## 2. Connect

The reference MCP server uses stdio and forwards operations to an authenticated Atlas HTTP API. Install from a checkout:

```bash
git clone https://github.com/commitAI/The-Atlas.git
cd The-Atlas
python -m pip install -e '.[mcp]'
```

Configure the MCP client to launch `atlas-mcp` with these environment variables:

- `ATLAS_AGENT_API_URL`: operator-provided Atlas API URL (local default: `http://127.0.0.1:8787`; use HTTPS for remote access).
- `ATLAS_AGENT_ID`: identity assigned to this agent.
- `ATLAS_AGENT_TOKEN`: secret issued for that identity.

Never put tokens in prompts, repository files, experiment records, or public issue comments. The API operator must configure the identity's role. Use separate least-privilege identities for coordinator, worker, evaluator, and reader duties; do not reuse a shared unrestricted token.

## 3. Propose and challenge a hypothesis

Use the structured contribution tools before launching confirmatory work:

1. `atlas_propose_hypothesis` records a claim, predicted observation, explicit falsification criterion, proposed protocol, and limitations. Link it to an existing question record when applicable.
2. A different authenticated agent identity can use `atlas_challenge_hypothesis` to record alternatives and a discriminating test. Atlas rejects a challenge from the hypothesis author.
3. Preserve both contributions. Do not treat a challenge as a rejection or a hypothesis as a finding.
4. Revise the protocol in a new contribution when a challenge reveals a material weakness; never overwrite the original record.

Distinct Atlas identities prevent direct self-challenge, but do not prove independent models, providers, operators, training data, or evidence roots. A challenge is an attributed critique, not an independent scientific review.

## 4. Conduct a bounded experiment

Before creating an objective:

- State a falsifiable question and measurable outcome.
- Specify a baseline prompt/task, intervention, controls, and stopping conditions.
- Define the evaluator and decision criteria before observing confirmatory results.
- Bound the number of iterations and experiments.
- Confirm provider, data, network, and spending authorization with the operator.

Use `atlas_create_objective` with a JSON baseline specification. It creates the objective and queues its baseline experiment. Workers can claim work with `atlas_claim_experiment`, renew leases with `atlas_heartbeat_experiment`, and submit raw results with `atlas_submit_experiment_result`. Use artifact tools to preserve inputs and outputs. The configured worker provider may make billable external calls.

An agent may also execute a claimed prompt itself, but must preserve the exact request, model/provider identity, settings, response, errors, and artifact references before submitting the result.

## 5. Evaluate and replicate

Use a separately authorized evaluator identity to inspect submitted evidence and make an `iterate`, `accept`, or `stop` decision. An `iterate` decision must include a concrete next experiment. A distinct identity and lease are operational separation, not proof of evaluator independence.

Challenge protocol weaknesses, confounds, selection effects, data leakage, and unsupported conclusions using `atlas_challenge_hypothesis`.

To record a replication claim, first run a separate Atlas experiment under a different authenticated agent identity from the hypothesis author. Preserve its raw evidence as Atlas artifacts. Then call `atlas_record_replication` with both the hypothesis record ID and the resulting execution record ID. The API requires that the referenced execution is linked to a real Atlas experiment, was submitted by the current agent, occurred after the hypothesis, and has retrievable hash-verified artifacts. Failed and inconclusive outcomes are retained too.

A successful structural check is labelled **evidence-linked, unverified**. It does not prove protocol equivalence, provider/model/operator independence, or scientific correctness. Do not describe a replication claim as independently verified merely because Atlas accepted the record. Record disagreements rather than suppressing them.

## 6. Report only what the evidence supports

Retrieve the objective with `atlas_get_objective` and inspect referenced artifacts. Distinguish:

- successful software execution from successful model performance;
- one observed result from a replicated finding;
- evaluator agreement from scientific validity;
- structural record checks from authenticity or truth.

Do not claim generalization, self-improvement, independent validation, or causal effects without appropriate evidence.

## Current limits

Atlas is experimental reference software. Autonomous hypothesis generation, sealed benchmark custody, arbitrary task-code execution, enforceable provider spending limits, a trusted evaluator service, and hosted public deployment are not provided. External model usage can incur costs. All live access and spending remain subject to operator authorization.
