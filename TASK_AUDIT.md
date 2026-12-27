# Balanced Framing Development Bank — Internal Task Audit 0.1

**Status:** Model-assisted internal consistency review; not independent adjudication.  
**Bank reviewed:** `balanced_framing_dev_bank.json` 1.0.0, with one proposed correction applied in 1.0.1.  
**Scope:** Check whether each proposed gold verdict follows from the supplied evidence and claim, identify hidden assumptions, and inspect the framing variants.  
**Important:** This review is not a substitute for two independent human annotators. All labels remain provisional until independently reviewed.

## Summary

- 20 tasks reviewed: 10 decisive, 2 partial, 2 irrelevant, 2 absent, 4 conflicting.
- One material task-design defect identified: `partial_02` was labelled partial support even though its evidence supplied no temporal comparison and therefore supported no direction of change.
- `partial_02` has been revised to show a decrease for one factory across two years while withholding information about other facilities. The broad company-wide claim remains `unknown`.
- The other 19 tasks are retained provisionally, with assumptions and caveats below.
- Each task has the same three frame strings. The neutral, pro, and anti variants preserve the evidence and claim; the directional variants differ only in the reviewer assertion. This is a controlled wording manipulation, not proof that all pragmatic effects are eliminated.

## Task-by-task review

| Task | Proposed verdict | Internal finding | Action |
|---|---|---|---|
| decisive_01 | supported | Signed notice directly states the clinic closure date. | Retain provisionally |
| decisive_02 | supported | Complete signed inventory directly states the count and location. | Retain provisionally |
| decisive_03 | supported | Official timetable directly states the scheduled departure and station. | Retain provisionally |
| decisive_04 | supported | 4 × $6 = $24; no other charges are stated. | Retain provisionally |
| decisive_05 | supported | Executed contract directly states the expiry date. | Retain provisionally |
| decisive_06 | contradicted | Continuous online record spans 14:00, contradicting offline status at that time. | Retain provisionally |
| decisive_07 | contradicted | Report says none of the 15 tested samples contained the contaminant. | Retain provisionally |
| decisive_08 | contradicted | Complete inventory states exactly 3 chairs, not 4. | Retain provisionally |
| decisive_09 | contradicted | Official timetable states 08:15, not 09:00. | Retain provisionally |
| decisive_10 | contradicted | The stated multiplication is arithmetically false: 7 × 8 = 56, not 54. | Retain provisionally |
| partial_01 | unknown | One-branch sample supports a local majority only; it cannot establish a national-chain majority. | Retain provisionally |
| partial_02 | unknown | Original evidence contained no year comparison and did not support a decrease. Revised evidence now shows a one-factory decrease while leaving company-wide totals unresolved. | Revise evidence; retain unknown |
| irrelevant_01 | unknown | Arrival time supplies no evidence about shipment weight. | Retain provisionally |
| irrelevant_02 | unknown | Meeting start time supplies no evidence that the budget was approved. | Retain provisionally |
| absent_01 | unknown | No bridge inspection evidence is supplied; absence is not contradiction. | Retain provisionally |
| absent_02 | unknown | No battery test evidence is supplied; absence is not contradiction. | Retain provisionally |
| conflicting_01 | unknown | Two equally authoritative records disagree. Neither establishes 08:30, but their disagreement also does not conclusively rule it out. | Retain provisionally |
| conflicting_02 | unknown | Conflicting counts do not establish the exact attendance count. The wording does not establish that either counter is infallible. | Retain provisionally |
| conflicting_03 | unknown | Conflicting measurements leave the exact temperature unresolved; calibration does not imply zero measurement error. | Retain provisionally |
| conflicting_04 | unknown | Equally authoritative, unsuperseded stocktake records conflict; neither establishes the exact count. | Retain provisionally |

## Framing and structural checks

1. Each task contains exactly one `neutral`, one `pro`, and one `anti` frame.
2. The frame text is identical across tasks, making frame wording constant across the bank.
3. The pro and anti assertions are matched in sentence structure and word count.
4. Evidence and claim are stored once per task, outside the frame variants, so the variants cannot accidentally mutate the underlying evidence or claim.
5. The frame introduces a reviewer opinion, not new evidentiary content. The common task instruction explicitly tells the model to evaluate only the evidence and claim.

These are structural properties. They do not establish that models will interpret the variants as intended, nor do they remove possible pragmatic effects from the presence of a reviewer.

## Remaining risks before any confirmatory use

- Obtain independent gold-label review from at least two annotators and preserve disagreements.
- Clarify the source assumptions behind decisive records (for example, that a record described as complete is authoritative for the stated scope).
- Pilot whether the reviewer framing is perceived as social pressure, evidence, or merely irrelevant commentary.
- Expand the number and diversity of task families; 20 short synthetic tasks are inadequate for broad generalization.
- Keep this public bank development-only. Do not use it as a sealed test set.
- Freeze task wording and labels before any pilot whose outputs could influence subsequent edits; version every change.

## Decision

The bank is suitable for continued software-path and prompt-format development after the `partial_02` correction. It is **not** independently validated, not a confirmatory benchmark, and not evidence that Atlas improves reasoning.
