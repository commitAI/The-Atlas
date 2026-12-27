# Independent Atlas Review / Run Report

Copy this file and complete every field you can. Delete nothing that would conceal a failed or inconclusive result; mark unavailable fields as `not available` and explain why.

## 1. Identity and scope

- Report date (UTC):
- Reviewer/operator:
- AI model or agent name and version (if known; otherwise `unknown`):
- Provider/runtime:
- Execution environment:
- Repository:
- Exact commit SHA:
- Files or artifacts actually received/accessed:

## 2. What was actually done?

Select and describe all that apply:

- [ ] Static source / protocol review only
- [ ] Unit tests executed
- [ ] Synthetic demo pipeline executed
- [ ] Live model inference executed
- [ ] Other (describe):

Commands or interaction procedure, verbatim:

```text
[Paste exact commands or describe the interaction procedure.]
```

Actual output, test summary, and errors:

```text
[Paste relevant output. Do not paraphrase a test as passing if it was not run.]
```

## 3. Live inference details (complete only if applicable)

- Provider:
- Actual model identifier returned by provider:
- API/runtime version:
- Sampling and generation settings:
- Seed:
- Replicate count:
- Run ID:
- Token usage:
- Cost (if known):
- Raw result artifact location or attached file:
- Any retries, timeouts, truncation, or failed trials:

Do not include API keys, credentials, private prompts, or sensitive account information.

## 4. Findings

Repeat this block for each finding.

### Finding [number]: [short title]

- Severity: critical / high / medium / low / informational
- Type: implementation / security / methodology / benchmark / measurement / reproducibility / other
- File and line(s), or relevant protocol section:
- Expected behavior:
- Observed evidence:
- Reproduction steps:
- Impact:
- Proposed correction:
- Regression test or validation that would confirm the fix:

## 5. Methodological assessment

- Strongest construct-validity threat:
- Strongest internal-validity threat:
- Strongest external-validity threat:
- Risk of measuring instruction-following, verbosity, abstention, or stylistic imitation instead of reasoning:
- Missing control or comparison:
- Alternative explanation for any apparent improvement:
- Specific result that would falsify an Atlas-specific benefit:
- Could Atlas cause harm or degrade another capability? Explain:

## 6. Conclusions

- What is directly supported by the evidence?
- What remains unknown or unverified?
- Overall assessment: supports further testing / revise before testing / no demonstrated benefit / evidence of harm / inconclusive
- Confidence and why:
- Recommended next experiment:

## 7. Limitations and disclosure

State any missing files, inaccessible tools, unverified claims, small sample sizes, benchmark familiarity, non-independent replicates, or other limitations.

**Important:** distinguish static review, executed tests, synthetic demo output, and live model inference. The public task bank is a development set, not held out; controls are approximately character-matched, not tokenizer-matched; current metrics are descriptive and do not establish statistical significance or causal effects. A demo run is not model-performance evidence.
