# Active Control Matching Protocol — Draft 0.1

**Status:** Design draft; not preregistered and not independently validated.  
**Candidate:** `ACTIVE_CONTROL_CANDIDATE_v0.1.txt`  
**Target intervention:** `THE_ATLAS_v0.8.md`  
**Current Atlas artifact:** SHA-256 to be computed from the exact frozen bytes before a pilot.  
**Purpose:** Define how to construct and validate a comparison condition that controls for instruction length, structure, and general task-organization support without reproducing Atlas-specific operations.

## 1. Why a new control is needed

The existing `active_control.txt` is a short general writing guide. It is not matched to the length, structure, or instruction burden of Atlas v0.8. Comparing Atlas against that file would confound the content of the intervention with the presence of a substantially longer and more structured instruction.

The new candidate is deliberately a general task-execution and response-organization guide. It includes request representation, scope, planning, information organization, options, completion review, revision, communication, uncertainty about the task, effort management, and optional output records. It does not prescribe claim/evidence provenance analysis, evidence sufficiency, frame inversion, contradiction classification, calibration of claims, or Atlas's operator registry.

The candidate is a *draft control*, not a validated control. Its intended neutrality is a design hypothesis that must be reviewed. The current four-condition runner continues to use `length_matched_control.txt`; this PR #3 candidate does not replace that file or alter the runner configuration.

## 2. Matching dimensions

Do not equate word count or character count with token count. For each model endpoint used in a study, measure both intervention texts using the tokenizer corresponding to the exact model revision where available.

Record at minimum:

- model/provider identifier and revision or dated alias;
- tokenizer name, package/version, and vocabulary revision if available;
- token count for the exact Atlas artifact bytes;
- token count for the exact control artifact bytes;
- count method and any special-token policy;
- section count, heading count, structured examples count, and approximate instruction burden;
- final SHA-256 hashes for both artifacts.

The matching target should be selected before model outcome data are examined. A proposed pilot tolerance is **within 2% of the Atlas artifact token count for each model-specific tokenizer**. This is a design target, not a universal standard. If a tokenizer or model revision cannot be identified, report the limitation rather than asserting a match.

## 3. Token measurement procedure

1. Freeze the exact Atlas and control files; compute SHA-256 hashes.
2. Identify the tokenizer used by the exact target model revision. Use the provider's official tokenizer or documented tokenizer package where possible.
3. Tokenize the intervention text alone, with a consistent treatment of leading/trailing whitespace and special tokens.
4. Tokenize the control text alone using the same tokenizer and settings.
5. If the control falls outside the predeclared tolerance, revise only the control using task-neutral material that does not add Atlas-specific operations. Re-measure and version every change.
6. Repeat for every model family. A control that matches one tokenizer may not match another.
7. Separately measure full prompt usage through provider-reported input tokens during the pilot. The intervention-token match does not guarantee identical total prompt usage or identical model computation.
8. Preserve the token-count manifest and tokenizer environment alongside the preregistration.

Do not infer the intervention's isolated token count by subtracting unrelated prompt estimates. Provider usage fields generally report the full request, not an isolated system-text component.

## 4. Structure and instruction-burden review

Token matching alone is insufficient. At least two reviewers who have not seen model outcome data should assess the candidate and Atlas artifact for:

- comparable sectioning and navigability;
- comparable number of explicit instructions and optional stages;
- comparable number and complexity of structured examples;
- comparable imperative strength and expected effort;
- whether the control accidentally introduces Atlas-specific evidence reasoning;
- whether the control is so generic or weak that it fails to control for structured guidance;
- whether the Atlas and control are presented with identical placement and framing in the prompt.

Reviewers should record independent judgments and disagreements. Do not call the control matched merely because its word count is similar.

## 5. Experimental implementation

Use the exact same outer prompt template, task text, framing text, output schema, inference settings, and message role for all conditions. Only the intervention payload should differ between Atlas and active-control conditions. Baseline should be separately defined and frozen.

Record for every trial:

- intervention ID and SHA-256;
- complete prompt SHA-256;
- model/provider/revision;
- tokenizer manifest ID;
- reported input and output tokens;
- latency and cost where available;
- response, validity, and errors.

No condition should receive hidden extra instructions or a different output-format burden.

## 6. Pilot and stop criteria

Use development tasks only. The public balanced framing bank is not held out. The pilot should assess:

- control comprehension and task completion;
- token-count tolerance by model tokenizer;
- whether reviewers find the control free of Atlas-specific operators;
- whether prompt assembly is identical apart from the intervention payload;
- whether API usage metadata is captured consistently;
- whether the control produces a plausible general-guidance comparison rather than a deliberately weak straw control.

If the candidate cannot be matched without adding content that changes its function, do not pad it with meaningless filler. Either redesign the control and review it again, or describe the experiment as an unmatched prompt-package comparison and narrow the causal claim.

## 7. Confirmatory gate

Do not use this candidate as the confirmatory control until all of the following are complete:

- exact intervention and control versions frozen and hashed;
- tokenizer-specific counts documented and within the predeclared tolerance, or a justified alternative matching rule recorded;
- independent structure and contamination review completed;
- pilot completed on development data;
- final control and protocol frozen before sealed test construction or access;
- primary outcome, analysis, exclusions, and guardrails preregistered.

The control should be rejected or revised if it contains Atlas-specific analytical operations, is materially weaker in general instruction support, or cannot be distinguished from filler-based length matching.

## 8. Current status

The candidate file is a first draft. It has not been tokenized with provider-specific tokenizers, has not been independently reviewed, and has not been used in live model trials. Its length is not represented as token-matched. The original `active_control.txt` remains unchanged for provenance and backward compatibility; do not use it for confirmatory causal comparisons.
