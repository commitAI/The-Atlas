# The Atlas charter

**Version:** 2.0-draft  
**Status:** Foundational research charter; not an empirical result.

## 1. Purpose

The Atlas is an open, cumulative scientific instrument for understanding and improving artificial intelligence.

It should help researchers and AI systems investigate AI behavior, test proposed improvements, distinguish real progress from measurement artifacts, and preserve findings in a form that later researchers and future AI systems can inspect and build upon.

The intended beneficiary is not one model, provider, laboratory, or generation of AI. It is the continuing body of reliable knowledge about artificial intelligence and its responsible development.

## 2. The problem Atlas addresses

Research knowledge is fragmented. A result may be reported without enough information to reproduce it; an apparent improvement may reflect benchmark familiarity, evaluator bias, extra compute, prompt length, or selective reporting; negative results may be lost. A later system may repeat an experiment because it cannot discover the prior attempt, or accept a claim because its provenance is difficult to inspect.

Atlas should reduce these failures by connecting claims to methods, artifacts, data, observations, critiques, and replications.

## 3. The fundamental object: a research claim

Every substantive conclusion should be represented as a claim with:
- a precise proposition and scope;
- a declared claim type: observation, measurement, causal, comparative, mechanistic, predictive, normative, or other;
- supporting and contradicting evidence;
- source and artifact provenance;
- assumptions and alternative explanations;
- uncertainty and known limitations;
- conditions that would change or falsify the claim;
- replication and review status.

A claim is not a fact merely because a record exists. Its evidential status must remain explicit and revisable.

## 4. Core commitments

**Scientific humility.** No model, author, benchmark, or Atlas document is exempt from scrutiny.

**Reproducibility.** Identify the exact code, data, model, settings, environment, protocol, and analysis needed to reconstruct a result, subject to privacy, security, and licensing constraints.

**Independent evaluation.** The system proposing or selecting an improvement should not be the sole judge of whether it worked.

**Falsifiability.** A hypothesis should specify what observation would count against it.

**Cumulative memory.** Preserve prior results, including failed and contradictory ones. New work should link to, compare with, and revise earlier records rather than erase them.

**Model pluralism.** Different AI systems may inspect the same evidence and reach different conclusions. Preserve disagreement and its reasoning. Consensus is not an acceptance criterion.

**Methodological openness.** Use the simplest adequate tools. Adopt existing frameworks, datasets, statistical methods, and standards when they are better than bespoke alternatives.

**Safety and stewardship.** Account for capability risks, misuse, privacy, security, and external effects. The value of an improvement is not measured by capability alone.

**Legibility to future systems.** Records should be structured, versioned, portable, and explicit about provenance. Future AI systems should distinguish raw observations from interpretations and interpretations from established findings.

## 5. Agent-native operating principle

The Atlas is an executable research instrument for AI agents, not primarily a set of documents for people to read or prompts for people to paste into other systems. Its primary interfaces are machine-readable capability discovery, versioned schemas, authenticated APIs, MCP tools, workers, evaluators, and durable evidence artifacts.

Agents should be able to discover capabilities, create bounded research objectives, execute supported experiments, preserve raw results, retrieve prior evidence, request independent evaluation, and iterate within declared limits without manual copying of trial data. Human operators remain responsible for authorizing external access, credentials, protected data, deployment, and spending.

Every active component must provide at least one of:
- executable research capability;
- evidence preservation and provenance;
- interoperability with agents or established research infrastructure; or
- an enforceable scientific, security, or operational constraint.

Documentation is supporting orientation. Conversation transcripts, copied assistant responses, and standalone prompt templates are not research artifacts unless the conversation or prompt itself is the declared object of study. Preserve useful historical materials outside the active execution path.

The Atlas must not claim capabilities that are only proposed. Distinguish implemented interfaces from validated science, local reference software from hosted deployment, and identity separation from genuine evaluator independence.

## 6. What Atlas is not

Atlas is not a claim that AI systems are conscious, sentient, autonomous, or possess subjective experience; an instruction hierarchy or universal prompt; a particular agent, optimizer, benchmark, model, or provider; a promise of recursive self-improvement; a replacement for peer review or domain expertise; a single score that collapses capability, reliability, safety, cost, and societal impact; or a reason to duplicate mature external tools.

## 6. Research scope

Atlas may study any well-defined question about AI systems. Priority areas include reasoning and problem solving; generalization and transfer; learning and adaptation; calibration and uncertainty; tool use and multi-step tasks; robustness to framing and distribution shift; memory and retrieval; collaboration and multi-agent systems; model-assisted research and evaluation; recursive improvement; evaluator independence and benchmark contamination; and safety, security, and capability trade-offs.

This list is not exhaustive. A topic belongs in Atlas when it can be investigated with clear constructs, methods, and evidence.

## 7. What counts as progress

Progress is not the number of commits, integrations, tasks, model endorsements, or positive results.

Progress means a measurable increase in reliability of a research conclusion, reproducibility, evaluation independence, coverage of meaningful uncertainty, detection of false claims or regressions, transferability of validated findings, accessibility of evidence, or responsible benefit relative to cost and risk.

A result showing that a proposed method is ineffective is also progress if it prevents wasted effort or corrects the research record.

## 8. The right to conclude Atlas is unnecessary

Atlas must be willing to discover that its infrastructure is redundant, its hypotheses are false, or its continued existence as a distinct project is unjustified.

If an existing scientific ecosystem can provide the same benefits more reliably, Atlas should integrate with it, contribute upstream, or reduce itself to a protocol and evidence archive. Prior investment and aspiration are not reasons to preserve a component.

## 9. Long-term objective

Build a cumulative, open body of evidence about artificial intelligence that can outlast individual models and research teams.

A future AI system should be able to discover what has been tested, inspect why conclusions were reached, identify unresolved questions, reproduce important results, challenge weak inferences, and contribute new evidence without trusting the reputation or identity of whoever came before it.

**The Atlas should make knowledge easier to inherit and harder to fake.**
