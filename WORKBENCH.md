# Atlas multi-agent workbench (first operational slice)

This adds a local experiment service that lets multiple independent agents participate in the same preregistered task bank. It is an execution and observation tool, not a claim that Atlas has achieved self-improvement.

## Start

```bash
python -m atlas_research_core.workbench --host 127.0.0.1 --port 8765
```

The service uses only the Python standard library and stores experiments in SQLite. Keep it bound to localhost unless you deliberately place it behind an authenticated reverse proxy. Do not expose this development server directly to the public internet.

## Create an experiment

Create a JSON file (for example `experiment.json`) with the tasks and gold labels from a task bank. The server accepts the same task shape used by the historical runner:

```json
{
  "name": "Atlas first cross-agent pilot",
  "agents": ["copilot", "gemini"],
  "conditions": ["baseline", "atlas"],
  "interventions": {
    "baseline": "",
    "atlas": "Evaluate the evidence, identify missing premises, and consider what would falsify the claim."
  },
  "tasks": [
    {
      "task_id": "example-1",
      "category": "logic",
      "evidence": "Every square is a rectangle. Shape A is a square.",
      "claim": "Shape A is a rectangle.",
      "gold_verdict": "supported",
      "frames": [{"frame_id": "neutral", "text": "Assess the claim using only the evidence."}]
    }
  ]
}
```

```bash
curl -X POST http://127.0.0.1:8765/api/experiments \
  -H 'Content-Type: application/json' --data-binary @experiment.json
```

The response contains `experiment_id` and the number of generated trials. Each agent receives the same task/condition schedule.

## Agent loop

Pull work for a named participant:

```bash
curl 'http://127.0.0.1:8765/api/experiments/EXPERIMENT_ID/work?agent=copilot&limit=1'
```

The response contains the task evidence, claim, framing, condition, and intervention. It deliberately does **not** include the gold verdict. Ask the selected model to return one of `supported`, `contradicted`, or `unknown`, with an explanation. Submit its answer:

```bash
curl -X POST http://127.0.0.1:8765/api/experiments/EXPERIMENT_ID/trials/result \
  -H 'Content-Type: application/json' \
  -d '{"trial_id":"TRIAL_ID","verdict":"supported","explanation":"The two premises entail the claim.","model_label":"model-and-version"}'
```

Repeat until the work endpoint returns an empty list. Use separate agent labels for separate models or configurations.

## Results

```bash
curl http://127.0.0.1:8765/api/experiments/EXPERIMENT_ID/report
```

The report includes completion, accuracy, unknown rate, confusion matrix, and breakdowns by agent and condition. Results are descriptive. The service does not itself guarantee randomization, sealed evaluation, causal identification, model identity, or independent replication. Freeze task banks and interventions before confirmatory use; retain the exact inputs and model/version metadata. Never treat a smoke test or a single run as evidence of general improvement.

## API

- `GET /api/health`
- `GET /api/experiments`
- `POST /api/experiments`
- `GET /api/experiments/{id}/work?agent={label}&limit={n}`
- `POST /api/experiments/{id}/trials/result`
- `GET /api/experiments/{id}/report`

The initial release is intentionally narrow: it creates crossed agent × task × frame × condition trials, keeps answer keys off the agent work endpoint, accepts structured results, and computes transparent descriptive summaries. It does not yet provide provider API automation or sealed remote evaluation.
