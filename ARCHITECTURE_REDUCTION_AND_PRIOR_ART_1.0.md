# Atlas Architecture Reduction and Prior-Art Register 1.0

**Status:** Research/design proposal; not an implementation or validated novelty claim.  
**Repository baseline:** `main`, Research Core 1.1.2.  
**Working branch:** `research/architecture-reduction-and-prior-art`  
**Purpose:** Reduce duplicated functionality and identify whether a defensible Atlas contribution remains after comparison with current work.

## 1. Decision in brief

The current Atlas repository combines three different things:

1. **Atlas v0.8:** a proposed evidence-interpretation intervention.
2. **Research Core 1.1.2:** a custom prompt-condition experiment runner, SQLite store, adapter and descriptive scoring.
3. **The larger ambition:** a system through which AI systems investigate, propose, test and retain improvements to themselves.

These should not be treated as one architecture. The current runner does not implement recursive self-improvement. The v0.8 document does not execute its operators. The broader ambition overlaps directly with a rapidly developing body of recursive self-improvement (RSI), autonomous research and evaluator-design work.

**Reduction decision:** stop expanding the bespoke evaluation harness. Preserve it as a historical pilot and migration reference. Evaluate established execution and optimization systems as replaceable infrastructure. Keep Atlas focused on the research question, evidence/provenance contracts, independent evaluation, and the rules for accepting or rejecting claimed improvements—only to the extent that these functions are not already adequately supplied by an existing system.

No unique Atlas contribution is established by this document. If further comparison shows that even this governance layer is redundant, Atlas should become a reproducible study/protocol or be retired as a distinct software system. The project name is not a reason to preserve unnecessary code.

## 2. What the prior art already covers

This is a curated, source-linked register, not a systematic review and not an exhaustive internet search. Papers and systems below are included because their documented functions overlap materially with Atlas.

| Existing work | Overlapping capability | Atlas consequence |
|---|---|---|
| [AIDE² — Recursive self-improvement of AI research agents](https://arxiv.org/abs/2609.26457) (2026) | An outer loop modifies an AI research agent's code; candidates are evaluated on heterogeneous tasks, including hidden evaluations and fixed-budget comparisons. | Direct overlap with the ambition to improve an AI research system's own research capability. Atlas must not claim to originate this loop. |
| [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) (2025; ICLR 2026) | Agents modify their own code, evaluate variants, and preserve diverse candidates in an archive. | Self-modification, empirical selection and open-ended candidate evolution are established. |
| [Gödel Agent](https://aclanthology.org/2025.acl-long.1354/) (ACL 2025) | Self-referential agent framework that modifies its own logic and behaviour. | Direct overlap with recursive agent redesign. |
| [GEPA](https://arxiv.org/abs/2507.19457) (ICLR 2026) and [implementation](https://github.com/gepa-ai/gepa) | Reflective optimization of prompts, code and text components using execution traces, mutations, Pareto selection and candidate merging. | Do not implement a second generic prompt/code optimizer in Atlas. Test GEPA as an external candidate optimizer where appropriate. |
| [RSI-Compass](https://arxiv.org/abs/2612.18769) (2026) | Open framework and benchmark for autonomous research, self-improvement and recursive self-improvement, with leakage-aware controls and cross-paradigm evaluation. | Direct overlap with a proposed Atlas evaluation framework for RSI. Compare protocols and tasks before proposing a new benchmark. |
| [EvalResearchBench](https://arxiv.org/abs/2610.04184) (2026) | Agents design and revise evaluations; frozen evaluators are compared with target benchmarks, including sealed tasks. | Direct overlap with AI-generated evaluation design and validation. |
| [Auditing the Product, Not the Recursion](https://arxiv.org/abs/2610.27610) (2026) | Claim-indexed audit of evaluation evidence in RSI studies, including held-out tasks, repeated full-loop runs and matched comparisons of improver versions. | Very close overlap with the proposed Atlas claim/evidence audit. Atlas cannot claim this reporting principle as new without a demonstrable extension. |
| [Waiting for Gödel: Do Self-Improving Agents Improve at Improving?](https://arxiv.org/abs/2612.06167) (2026) | Separates the agent being improved from the agent doing the improving; tests whether an evolved editor becomes a better improver. | Direct overlap with testing second-order improvement rather than merely improved task scores. |
| [The Evaluator Dilemma](https://people.csail.mit.edu/ychenliu/evaluator-dilemma/) (2026) | Examines evaluator dependence, gaming and loss of evaluator reliability in recursive improvement loops. | Evaluator independence is already an explicit research concern. Atlas must add a validated operational mechanism, not just restate the concern. |
| [Inspect AI](https://inspect.aisi.org.uk/) | Composable evaluation tasks, solvers, scorers, logs and sandboxed agent execution. | Strong candidate for replacing custom experiment orchestration and scoring infrastructure. |
| [HELM](https://github.com/stanford-crfm/helm), [OpenAI Evals](https://github.com/openai/evals), [Promptfoo](https://www.promptfoo.dev/) | Mature model/prompt evaluation, comparisons, datasets, metrics, assertions and regression workflows. | Generic evaluation runner, adapters, scoring and reports are not Atlas differentiators. |

### 2.1 Critical new implication

The most important overlap is not one individual tool. It is the convergence of:
- autonomous research agents;
- recursive modification of the research agent itself;
- AI-designed evaluators;
- benchmark leakage and reward-hacking controls;
- explicit tests of whether the *improver* improves;
- claim-indexed auditing of the evidence behind RSI claims.

Consequently, a general-purpose "AI system that improves AI" is not a sufficiently narrow research contribution. Nor is a generic "independent evaluation layer" automatically novel.

## 3. Reduce the current Atlas repository

### Retain as historical artifacts

- `THE_ATLAS_v0.8.md`: preserve unchanged as the candidate intervention used in prior work.
- `task_bank.json`, `balanced_framing_dev_bank.json`, and their protocols: preserve as public development materials, clearly marked non-confirmatory.
- Research Core 1.1.2, raw schemas, migration history, tests and reports: preserve for reproducibility and migration comparison.
- Existing prior-art and scoring notes: retain with dates and scope labels; do not silently rewrite historical claims.

### Stop expanding / consider retiring after migration

- Custom general-purpose model adapter and orchestration logic: use an established evaluation runner unless a specific required capability is missing.
- Custom generic scoring/reporting: use framework-native scorers and export formats where they meet the protocol.
- The four-condition prompt-comparison runner as the centre of Atlas: this measures a narrow prompt-context intervention, not recursive improvement.
- Duplicate control documents and competing framework descriptions: keep only what is necessary to reproduce the historical pilot; do not make them permanent architectural subsystems.
- Any new Atlas-specific prompt optimizer, agent loop, benchmark runner, tracing system, or dashboard that duplicates an existing maintained project.

### Candidate external infrastructure

| Need | First candidate to test | Rule |
|---|---|---|
| Agent/task execution and evaluation | Inspect AI | Adopt only after a small migration spike demonstrates required provider support, sandboxing, trace capture and reproducibility. |
| Prompt/text/code optimization | GEPA | Treat as a candidate optimizer, not as Atlas-owned functionality. Compare against unoptimized and alternative optimizers. |
| Recursive agent self-modification | AIDE² / DGM / other reproducible implementations | Reproduce or adapt a published system before building another. Verify licenses, artifact availability and exact experimental claims. |
| Version control and provenance | Git + immutable commit/hash records | Do not create a bespoke version-control layer. |
| Statistical analysis | Established statistical libraries and preregistered analysis scripts | Add only Atlas-specific estimands or diagnostics that cannot be represented cleanly elsewhere. |

These are candidates, not adopted dependencies. Their current versions, licenses, interfaces, security properties and reproducibility must be checked before integration.

## 4. The minimum possible Atlas

The smallest defensible form is not necessarily a standalone agent. It may be a protocol and thin integration layer around existing systems.

A candidate minimum consists of four records:

1. **Improvement claim:** What exact capability or outcome is claimed to improve? What is the baseline, target population, scope and expected trade-off?
2. **Change record:** What artifact changed, who/what changed it, exact hashes, resource budget, parent version and rationale?
3. **Evaluation contract:** Which tasks are visible for development, which are sealed, who controls the evaluator, what outcomes and guardrails are measured, and what constitutes a valid comparison?
4. **Decision record:** What evidence supports acceptance, rejection or uncertainty? What regressions, costs, limitations and independent replications were observed?

A thin protocol is not itself novel. Its value would have to be demonstrated by showing that it catches consequential failure modes or enables reliable comparisons that existing RSI systems and evaluation frameworks do not already provide.

## 5. The actual research gap to investigate

The most promising question is not "Can an AI improve itself?" Several systems now report results in this area.

A more precise question is:

> Under what conditions can a self-improving AI research system produce improvements that remain beneficial when (a) the evaluator is independently controlled, (b) tasks are sealed and distributionally varied, (c) the full improvement loop is repeated, (d) the improver itself is evaluated as an improver, and (e) quality, safety, cost and regressions are considered together?

This question is important, but it is not claimed as novel. RSI-Compass, AIDE², EvalResearchBench, the 2026 RSI audit and the editor-evaluation study are direct comparators. The next review must map their exact protocols and results before Atlas defines any new construct.

### Candidate falsifiable contribution

Only if a gap survives that comparison, test whether a claim-indexed, evaluator-independence protocol can improve the *reliability of conclusions* about self-improvement systems.

Possible measurable endpoints:
- false acceptance of a change that fails sealed evaluation;
- false rejection of a genuinely generalizing change;
- agreement between internal selection scores and independent external outcomes;
- stability across full-loop reruns;
- detection of evaluator drift or contamination;
- transfer to task families not used for selection;
- cost-adjusted improvement in both the target system and the improver.

Do not collapse these into one unvalidated composite score. Define estimands and guardrails separately.

## 6. Required experimental controls

Any subsequent study should include, as applicable:

- frozen initial agent and exact version hashes;
- matched compute/token/time budgets;
- public development and sealed evaluation partitions;
- evaluators not exposed to candidate-selection feedback;
- independent evaluator audit and human adjudication on a stratified sample;
- tests for task contamination, grader bugs, reward hacking and evaluator drift;
- multiple full-loop reruns, not only multiple task calls in one run;
- comparison of earlier and later improvers on the same targets and matched budgets;
- out-of-distribution task families;
- negative and null results;
- reporting of product improvement separately from improvement in the improvement process.

A score increase on the same evaluator used to select changes is not independent evidence of improvement.

## 7. Stop rules and anti-redundancy rules

1. If an existing framework provides a required capability and can be integrated reproducibly, do not reimplement it.
2. If a proposed Atlas component has no distinct measurable contribution, remove it.
3. If an existing paper already tests the same hypothesis with comparable or stronger controls, reproduce or extend it rather than rename it.
4. If a candidate contribution cannot be distinguished from evaluator design, benchmark construction or orchestration already present in prior work, do not claim novelty.
5. If the minimum Atlas is only a written protocol, publish it as a protocol; do not manufacture a software platform around it.
6. If no distinct contribution survives prior-art review and controlled testing, report that result honestly.

## 8. Work plan

### Phase A — complete prior-art comparison
Read the primary papers and code for AIDE², DGM, Gödel Agent, GEPA, RSI-Compass, EvalResearchBench, the RSI claim-audit study and the editor-evaluation study. Build a feature/evidence matrix. Distinguish code availability, reproduced results, author claims and independent replications.

### Phase B — architecture migration spike
Run the existing Atlas pilot task through Inspect AI without changing task content or intervention text. Compare logs, metadata, reproducibility, provider support, scoring and maintenance burden. This is an engineering comparison, not a model efficacy test.

### Phase C — remove duplicated infrastructure
Only after Phase B succeeds, propose a migration that marks the custom runner as legacy and removes active duplication. Preserve the exact reproduction path for Research Core 1.1.2.

### Phase D — test the remaining hypothesis
Design one small development experiment around evaluator independence and repeated-loop reliability, using an existing RSI implementation as the subject. Do not create a new benchmark or claim novelty before direct comparison with RSI-Compass and the other systems.

### Phase E — decision
Continue Atlas as a distinct system only if evidence supports a unique, useful contribution. Otherwise, retain the research protocol and contribute improvements upstream to the projects that already provide the needed functionality.

## 9. Limitations of this audit

- This is a focused desk review, not a systematic review.
- It does not establish priority or prove absence of other prior art.
- Some 2026 work is recent and may have limited independent replication.
- Project websites and author reports are not substitutes for artifact reproduction.
- No external code has yet been installed or executed.
- No live Atlas experiment has been conducted as part of this audit.
- No empirical claim about Atlas efficacy is made.

## 10. Primary source register

- AIDE²: https://arxiv.org/abs/2609.26457
- Darwin Gödel Machine: https://arxiv.org/abs/2505.22954
- Gödel Agent: https://aclanthology.org/2025.acl-long.1354/
- GEPA paper: https://arxiv.org/abs/2507.19457
- GEPA code: https://github.com/gepa-ai/gepa
- RSI-Compass: https://arxiv.org/abs/2612.18769
- EvalResearchBench: https://arxiv.org/abs/2610.04184
- Auditing the Product, Not the Recursion: https://arxiv.org/abs/2610.27610
- Waiting for Gödel: https://arxiv.org/abs/2612.06167
- The Evaluator Dilemma: https://people.csail.mit.edu/ychenliu/evaluator-dilemma/
- Inspect AI: https://inspect.aisi.org.uk/
- HELM: https://github.com/stanford-crfm/helm
- OpenAI Evals: https://github.com/openai/evals
- Promptfoo: https://www.promptfoo.dev/

---

**Current conclusion:** Atlas should shrink before it grows. The existing runner and general evaluation plumbing are not its future identity. The only candidate worth further investigation is a demonstrably useful method for evaluating claims of AI self-improvement under independent, repeated, leakage-resistant tests. Even that candidate remains provisional and must be compared directly with the work listed above.
