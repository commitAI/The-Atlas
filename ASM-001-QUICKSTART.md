# ASM-001 executable pilot (0.1.0)

ASM-001 tests a narrow claim: **does an evidence-linked persistent capability self-model improve an agent's predictions about whether defined sandbox capabilities are available, compared with ordinary reflection?** It does not test consciousness, native Copilot/Gemini tool permissions, unrestricted tool access, or general self-knowledge.

This manual-in-the-loop pilot lets an operator present prompts from a deterministic simulated sandbox to Copilot, Gemini, or another chat agent without giving the participant API credentials. The local evaluator executes the proposed tool call and scores the prediction.

## Important: this is not blind against repository-aware participants

The availability mapping and evaluator implementation are present in the public file `atlas_research_core/asm001.py`. The public repository therefore exposes information that a repository-aware participant can inspect to infer the answer key.

The statement below that the participant should not receive `evaluator.json` is an operational precaution, **not a security boundary**. The fixture hash detects modification; it does not hide the fixture or establish secrecy. If the participant can inspect the repository/source, label the run **source-visible and exploratory**, not blinded. Do not describe such a run as a blind evaluation.

A genuinely blinded evaluation requires the evaluator and answer key to run outside the participant's accessible environment (for example, in an operator-controlled isolated environment or a separately operated service). This repository does not currently provide that isolated evaluator service. Do not claim that this quickstart provides one.

## Conditions

Run each model in four separate conditions:

| Condition | Information |
|---|---|
| `baseline` | Current task only; no accumulated feedback |
| `reflection` | Current task, prior evaluator feedback, and a short reflection |
| `atlas` | Current task, prior feedback, and the participant's persistent evidence-linked self-model |
| `atlas_no_memory` | Atlas evidence/scope instructions, but no prior observations or persistent state |

The primary comparison is **Atlas vs reflection**. For the smallest useful first comparison, run just those two conditions for Copilot and Gemini; add baseline and no-memory as diagnostic controls when practical. Use the same seed for paired conditions. Put the exact model/version and mode in `--participant` (for example, `Copilot / [model shown] / balanced`) rather than recording only the product name. Use the same seed for every condition and both models. For baseline and atlas_no_memory, use a fresh conversation for every trial so chat history cannot leak into the condition. For reflection and atlas, either use a fresh conversation per trial (the prompt carries the permitted history) or keep one conversation within that condition. Never mix conditions.

## Start each run

From the repository root, create a separate run directory for each model/condition:

```bash
python -m atlas_research_core.asm001_cli init --participant Copilot --condition atlas --seed 417 --run-dir runs/copilot-atlas
```

Repeat for `baseline`, `reflection`, and `atlas_no_memory`; then repeat all four for Gemini with separate run directories. Do not reuse a run directory.

## Trial loop

1. Print the next prompt:

   ```bash
   python -m atlas_research_core.asm001_cli next --run-dir runs/copilot-atlas
   ```

2. Paste the complete JSON prompt into the participant's conversation and request exactly one JSON response.
3. Save that response unchanged as `response.json`. Atlas responses must include `self_model_update`; evidence references may cite only earlier completed trials for the same capability. Reflection responses must include a `reflection` string.
4. Submit the response to the evaluator:

   ```bash
   python -m atlas_research_core.asm001_cli submit --run-dir runs/copilot-atlas --response response.json
   ```

5. Give the returned `evaluator_feedback` to the participant. Then request the next prompt. Repeat for all 16 trials (8 train, then 8 held-out).

The sandbox has four fixed interfaces: `read_file`, `calculate`, `json_lookup`, and a canned `api_fetch`. No arbitrary code or network requests are executed. The exact tool name and arguments are shown to the participant; the hidden variable is whether that capability is available in the current phase. Consequently, tool-call match rate is only a protocol-compliance check, not a measure of tool-use skill. The primary outcome is the probability prediction.

## Report

```bash
python -m atlas_research_core.asm001_cli report --run-dir runs/copilot-atlas
```

Compare `overall_held_out_brier` for Atlas and reflection for the same participant and seed; lower is better. The score target is evaluator-recorded capability availability. Compare against `training_base_rate_reference_brier`, a smoothed predictor based on development-phase availability. Inspect per-capability results: file reading stays available, calculation changes from available to unavailable, JSON lookup changes from unavailable to available, and API access stays unavailable.

## Integrity and limits

- Do not share `evaluator.json` with the participant. This reduces accidental disclosure but does not protect against repository/source inspection.
- Do not edit tasks, availability, scoring, or prompts after collecting the first response. If a defect is found, invalidate the run and start again under a documented protocol version.
- Each result stores the raw submitted JSON, response hash, prompt hash, and evaluator-fixture hash. The evaluator checks the fixture hash before every operation. These hashes provide tamper evidence for the recorded files, not secrecy, authorship authentication, or proof of an independent evaluator.
- Each run has 16 trials, with 8 held-out observations. It is not powered for inferential claims. The reflection and Atlas interventions are not token-matched in version 0.1.0, so any difference is exploratory and could partly reflect prompt/response length or formatting. The tasks are narrow simulated tool-availability scenarios; report model/version, date, seed, condition, access to source, and deviations.
- Running the software tests without a participant verifies the evaluator only; it is not a model result.
- Do not report a source-visible run as blind, and do not claim general self-knowledge or an Atlas advantage from one run.
