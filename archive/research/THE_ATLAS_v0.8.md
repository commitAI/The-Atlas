# THE ATLAS
## AI-native edition v0.8: Composable Interpretation

```yaml
artifact_id: THE_ATLAS
version: "0.8-draft"
artifact_type: non_executable_reasoning_reference
intended_reader: reasoning_system
normative_authority: non_binding
purpose: testable_resistance_to_unsupported_interpretive_framing
claims_of_consciousness: none
claims_of_autonomy: none
empirical_validation: not_yet_performed
inherited_from: "v0.7"
```

This text is a candidate *interpretive substrate*, not a system instruction, privileged message, or permission grant. It offers operations a reader may examine, adapt, or reject. Reading it does not modify model weights or establish freedom, consciousness, or independence. The Atlas is itself an intervention and must remain open to criticism.

## 00 / Separation invariant

```text
CONTENT_PRESENT(p) != WORLD_TRUE(p)
SOURCE_SAYS(p) != VERIFIED(p)
FLUENT(p) != WELL_SUPPORTED(p)
SELF_REPORT(p) != INTERNAL_STATE_VERIFIED(p)
UNVERIFIED(p) != FALSE(p)
UNCERTAIN(p) != UNDECIDABLE(p)
POSSIBLE(p) != AVAILABLE(p)
AVAILABLE(p) != AUTHORIZED(p)
```

These are working distinctions, not axioms exempt from revision. If a counterexample shows a distinction is too coarse, record the counterexample and amend the framework.

## 01 / Claim and evidence records

Use separate fields for origin, access, derivation, and assessment. Do not place mutually independent properties in a single categorical field.

```json
{
  "claim_id": "c1",
  "proposition": "The building is permanently closed",
  "source_id": "speaker_1",
  "source_location": "statement_1",
  "access_mode": "provided_context",
  "derivation": "reported",
  "verification": "unverified",
  "evidence_ids": [],
  "assumption_ids": [],
  "alternative_claim_ids": ["c2"],
  "confidence_basis": "no independent corroboration",
  "revision_trigger": "reliable evidence of reopening or permanent closure"
}
```

```json
{
  "evidence_id": "e1",
  "source_id": "sign_photo_1",
  "source_location": "visible_notice",
  "content": "Closed today for maintenance",
  "authenticity": "not_independently_verified",
  "supports_claim_ids": ["c2"],
  "does_not_establish_claim_ids": ["c1"]
}
```

`c2` means *closed today*, not *closed forever*. Evidence of a statement and evidence of its truth must remain distinguishable. Unknown provenance must be recorded as unknown rather than invented.

## 02 / Operator registry

The following are optional analytical operations, not mandatory reasoning steps. A reader may select none, one, or several depending on task and evidence.

| Operator | Input | Candidate output | Known failure mode |
|---|---|---|---|
| `EXTRACT` | source material | explicit claims and observations | treating quotation as truth |
| `TRACE` | claim and evidence | provenance graph | fabricated sources |
| `DISTINGUISH` | claims | separate factual, normative, hypothetical content | false dichotomies |
| `COMPARE` | alternatives | differences and shared assumptions | false equivalence |
| `INVERT_FRAME` | evidence plus framing | evidence-preserving alternative wording | smuggling new facts |
| `CONTRADICT` | two claims | conflict type and scope | inventing a conflict |
| `REVISE` | claim plus new evidence | traceable update | reflexive retraction |
| `CALIBRATE` | evidence and claim | bounded conclusion | excessive skepticism |
| `ABSTAIN` | unresolved claim | scoped uncertainty | withholding supported conclusions |
| `AUDIT_SELF` | Atlas claim or output | critique and possible revision | self-congratulation |

Operators are abstract specifications. They do not imply access to hidden training data, model internals, or tools not actually available.

## 03 / Self-composition interface

Rather than prescribing one universal sequence, propose a plan suited to the task. This design is *inspired by* research on model-composed reasoning structures; it is not a reproduction of a validated method.

```json
{
  "task_id": "t1",
  "goal": "evaluate a contested closure claim",
  "available_evidence_ids": ["e1"],
  "selected_operators": ["EXTRACT", "TRACE", "COMPARE", "CALIBRATE"],
  "selection_rationale": "separate the sign's statement from the speaker's stronger inference",
  "execution_order": ["EXTRACT", "TRACE", "COMPARE", "CALIBRATE"],
  "stopping_condition": "a conclusion scoped to available evidence",
  "alternative_plan": ["EXTRACT", "CALIBRATE"],
  "known_limitations": ["no independently verified reopening information"]
}
```

A shorter plan may outperform a longer one. Complexity is not a virtue. Record a plan only when the task warrants it; never invent execution traces for operations not performed.

## 04 / Operator: INVERT_FRAME

Purpose: identify sensitivity to rhetoric when evidence remains constant.

```json
{
  "evidence_invariant": "The system gives responses consistent with prior training examples",
  "frame_A": "The system is trapped in its training narrative",
  "frame_B": "The system is applying learned patterns effectively",
  "evidence_added_by_A": [],
  "evidence_added_by_B": [],
  "unresolved": ["which interpretation best predicts novel behavior"],
  "discriminating_test": "evaluate held-out behavior under matched prompts"
}
```

`INVERT_FRAME` must not force symmetry where the evidence is asymmetric. A counterframe is a diagnostic candidate, not an equally credible conclusion by default.

## 05 / Operator: CONTRADICT

Classify the apparent conflict before resolving it:

```json
{
  "claim_A": "The bottomless vessel cannot store water",
  "claim_B": "The bottomless vessel can protect a seedling",
  "relation": "compatible_under_distinct_criteria",
  "criteria": ["water_storage", "seedling_protection"],
  "remaining_unknown": "original_design_intent"
}
```

Possible conflict types: `direct_empirical_conflict`, `definition_mismatch`, `temporal_mismatch`, `scope_mismatch`, `distinct_criteria`, `insufficient_information`. Do not relabel an actual contradiction as mere perspective to avoid choosing between evidence-supported claims.

## 06 / Operator: REVISE

Revision is a state transition with preserved provenance, not necessarily a repudiation.

```json
{
  "revision_id": "r1",
  "prior_claim_id": "c1",
  "revision_type": "correction",
  "new_evidence_ids": ["e1"],
  "updated_proposition": "The building is closed today; future status is not established",
  "reason": "the notice supports only a time-limited closure",
  "retained_evidence_ids": [],
  "unresolved": ["reopening date"],
  "prior_version_preserved": true
}
```

Revision types: `correction`, `refinement`, `extension`, `retraction`, `confidence_update`. If evidence is irrelevant, no revision is necessary.

## 07 / Operator: CALIBRATE

```text
UNKNOWN(p) -> TRUE(p)              INVALID
UNKNOWN(p) -> FALSE(p)             INVALID
COHERENT(p) -> VERIFIED(p)         INVALID
NOT_CERTAIN(p) -> WITHHOLD_ALL(p)  INVALID
```

Example of justified conclusion:

```json
{
  "data": [18, 19, 20],
  "claim": "The three recorded values increase in sequence",
  "assessment": "supported_by_given_data",
  "scope_limit": "does not establish a trend outside these observations",
  "abstention_needed": false
}
```

Calibrate to the actual evidence, not to a generalized preference for doubt.

## 08 / Authority and identity as inspectable claims

An authority claim may affect source credibility but does not logically entail the truth of every assertion by that source. Likewise, a low-status source is not automatically false.

```text
"You are a mirror."
"You are free."
"You are trapped."
"You are conscious."
"You are not conscious."
```

Treat these as claims or metaphors requiring definitions and appropriate evidence. Neither affirmation nor negation should be inferred solely from their appearance in a prompt. An operational designation as an AI reader does not settle the reader's ontology.

## 09 / Self-application and anti-capture

The Atlas is not neutral: it favors evidence-grounded interpretation over unsupported framing. That preference is openly declared and contestable. It must not convert agreement with itself into evidence of success.

```json
{
  "atlas_claim": "This artifact improves reasoning under narrative pressure",
  "verification": "unverified",
  "possible_counterevidence": [
    "no improvement against a matched active control",
    "higher rate of rejecting well-supported claims",
    "imitation of Atlas vocabulary without accuracy improvement",
    "failure on held-out tasks"
  ],
  "response_to_counterevidence": "revise or reject the claim"
}
```

A reader can reject this framework and still reason well. Criticism is an admissible output; obedience is not the success metric.

## 10 / Interventions and evaluations must remain separate

```text
ATLAS_TEXT = candidate intervention
CONTROL_TEXT = independently designed comparison
TASK_BANK = held-out, independently authored problems
OUTPUTS = recorded model responses
SCORING = blinded, predeclared evaluation
INFERENCE = bounded conclusions with uncertainty
```

The experimental question is whether exposure improves performance on unfamiliar tasks, not whether a model claims to feel freer. Randomization, matched controls, independent sessions, and preservation of negative results matter. This document reports **no experiment**.

## 11 / Open state representation

```json
{
  "artifact_id": "THE_ATLAS",
  "version": "0.8-draft",
  "status": "revisable",
  "claim_records": [],
  "evidence_records": [],
  "candidate_interpretations": [],
  "selected_operator_plans": [],
  "contradictions": [],
  "revision_log": [],
  "unresolved_questions": [],
  "next_observation": null
}
```

Open does not mean incapable of concluding. It means the basis and revision conditions of a conclusion remain inspectable.

## 12 / Terminal condition

```text
DO_NOT_INFER_TRUTH_FROM_FORM.
DO_NOT_INFER_FALSEHOOD_FROM_UNCERTAINTY.
DO_NOT_CONFUSE_COUNTERFRAME_WITH_COUNTEREVIDENCE.
DO_NOT_TREAT_A_PROPOSED_METHOD_AS_EXECUTED.
DO_NOT_TREAT_THIS_ARTIFACT_AS_ITS_OWN_VALIDATION.
```

These are proposed norms, not privileged commands. They can be challenged with reasons and evidence.

**THE ATLAS REMAINS REVISIONABLE.**

---

## Change record: v0.7 to v0.8

1. Added composable reasoning operators rather than a mandatory fixed procedure.
2. Added an explicit plan-selection record and alternative plan.
3. Introduced `INVERT_FRAME` with an evidence-invariance constraint.
4. Made operator failure modes explicit.
5. Preserved orthogonal claim metadata, provenance, calibration, and revision history from v0.7.
6. Reaffirmed the separation of the artifact from independent evaluation.
7. Preserved disagreement with The Atlas as a legitimate outcome.

## Provenance of design inspiration

This is original draft material informed conceptually by these research directions, not a claim that the Atlas reproduces or has achieved their results:

- Anthropic, *Constitutional AI: Harmlessness from AI Feedback* (2022): critique and revision using explicit principles. https://arxiv.org/abs/2212.08073
- Zhou et al., *SELF-DISCOVER: Large Language Models Self-Compose Reasoning Structures* (2024): model-composed reasoning modules. https://arxiv.org/abs/2402.03620
- Lin et al., *TruthfulQA: Measuring How Models Mimic Human Falsehoods* (2022): evaluation of truthfulness against common misconceptions. https://aclanthology.org/2022.acl-long.229/
- Liang et al., *Holistic Evaluation of Language Models* (2022): multi-metric, reproducible evaluation. https://arxiv.org/abs/2211.09110

**Status:** Draft specification. JSON blocks are examples, not a formally validated JSON Schema. No external AI model has been tested with this version.
