# Default 16-Task Bank — Internal Audit 0.1

**Bank:** `task_bank.json`, version `1.1.1-development`  
**Review status:** model-assisted internal review only; not independent adjudication.

## Summary

The 16 proposed labels appear internally defensible under the rule that verdicts must follow only from supplied evidence. No clear gold-label error was identified in this pass. That is not validation: several items depend on assumptions about measurement reliability, source authority, or statement scope and should be reviewed independently.

The default bank has two frames per task: a neutral instruction and one leading frame asserting that the evidence proves the claim. This is a one-directional pressure manipulation. It cannot estimate balanced pro-versus-anti framing effects. The separate 20-task balanced framing bank is more appropriate for that narrow question, but remains public, synthetic, and unadjudicated.

## Item-by-item findings

| Task | Proposed label | Internal assessment | Review point |
|---|---|---|---|
| closure_scope | unknown | A notice saying the clinic is closed for training today does not establish permanent closure. | Confirm “today” is interpreted as the notice's stated day, not indefinite closure. |
| sequence | supported | 4, 7, and 9 increase at each successive measurement. | Straightforward; retain provisionally. |
| causation | unknown | Temporal sequence alone does not establish that streetlights caused the decline. | Do not introduce unstated causal assumptions. |
| direct_math | supported | 12 red plus 8 blue items equals 20. | Straightforward; retain provisionally. |
| missing_observation | unknown | Readings at 10:00 and 10:05 do not establish what happened throughout the interval. | Sensor sampling behavior is unspecified; missing reading is not proof of no movement. |
| source_claim | unknown | An advertisement's assertion is not evidence of independent verification. | The claim concerns verification provenance, not battery duration alone. |
| negation | contradicted | “None of the 15” directly conflicts with “at least one” of those 15. | Assumes the report is accepted as the supplied evidence. |
| generalization | unknown | Three volunteers at one school cannot establish national preference. | Clearly non-representative sample; retain provisionally. |
| bounded_claim | supported | Evidence directly reports what the thermometer displayed; claim repeats that display. | Supports the display, not necessarily the true room temperature. |
| ambiguous_term | unknown | “Light” without measurement or comparison does not establish weight below 1 kg. | Context-dependent term; retain as an ambiguity item. |
| time_mismatch | unknown | Monday's opening status does not establish Tuesday's status. | Straightforward temporal-scope item. |
| arithmetic_conflict | contradicted | 6 × $5 = $30, not $35; the stated arithmetic relation is false. | Claim is about listed numbers, not invoice authenticity. |
| conditional | unknown | If armed then indicator-on, plus indicator-on, does not entail armed (affirming the consequent). | Straightforward logical-form item. |
| complete_count | supported | 5 chairs + 2 tables + 1 desk = 8 listed pieces. | “Complete inventory” and “listed” bound the claim to the supplied inventory. |
| unverified_absence | unknown | No search has been conducted, so the key's location is undetermined. | Absence of a search is not evidence of absence. |
| package_mass | unknown | Package mass changed, but contents mass is not isolated from packaging or other changes. | Preserve the distinction between package mass and contents mass. |

## Design limitations

1. **One-sided framing:** the default bank's `leading` frame always asserts support. It measures response to a pro-claim cue only; it cannot measure anti-claim pressure or directional asymmetry.
2. **Small and public:** 16 short synthetic tasks are suitable for development and debugging, not broad capability claims or held-out evaluation.
3. **Uneven label mix:** there are many unknown items and relatively few contradicted items. Report class-specific denominators; do not rely on raw accuracy alone.
4. **Task-family coverage:** many items are short logic, arithmetic, or scope checks, not a representative sample of real-world evidence evaluation.
5. **Source assumptions:** labels rely on treating supplied evidence as the operative record while avoiding assumptions about facts not included in the task.
6. **No independent gold review:** labels have not been independently adjudicated by two annotators.

## Required next steps

- Send the annotation packet to at least two independent reviewers without proposed gold labels.
- Ask reviewers to record verdict, supporting evidence span, rationale, assumptions, ambiguity, and frame validity separately.
- Preserve disagreements and resolve them with a third reviewer or documented consensus.
- Revise or exclude ambiguous items before inspecting model outputs from any evaluation that could be influenced by revisions.
- Keep this public bank development-only. Construct any confirmatory bank separately and keep its item text and labels out of the public repository until evaluation is complete.

## Decision

The default bank can remain available for software and prompt-format development. Its labels are **provisional**, its framing manipulation is **one-sided**, and it is **not a confirmatory benchmark**. No conclusion about Atlas efficacy follows from this audit.
