# Editorial and documentation style guide

This guide keeps The Atlas documentation precise, readable, and consistent across human- and machine-facing materials.

## Voice and spelling

- Use clear, direct, technically precise prose.
- Use US English spelling and punctuation.
- Prefer concrete verbs and short sentences.
- Avoid promotional language, unsupported superlatives, anthropomorphism, and claims of novelty or effectiveness that exceed the evidence.
- Use parallel grammatical structure in lists and tables.
- Define an acronym on first use when the audience may not know it.

## Project terminology

Use these forms consistently:

| Term | Usage |
|---|---|
| The Atlas | Project name in prose and headings. |
| Atlas 2.0 | Current research-framework direction; describe it as proposed or draft where appropriate. |
| Research Core 1.1.2 | Historical four-condition prompt-context runner. Do not present it as the general Atlas 2.0 engine. |
| Atlas v0.8 | Historical candidate intervention. Preserve its exact contents when used as an experimental condition. |
| MCP server | The optional, local, read-only Model Context Protocol server. |
| Agent Skill | The portable skill in `skills/atlas-research/SKILL.md`. |
| JSON Schema | The formal record contract. |
| JSONL | Line-delimited JSON used by the research ledger. |
| SQLite | The historical runner's raw trial database. |
| SHA-256 | Hash algorithm used for artifact and ledger integrity checks. |
| model-agnostic | Hyphenate when used as an adjective. |
| cross-model | Hyphenate when used as an adjective. |
| open-weight | Use for models whose weights are available; do not equate it with fully open source. |
| read-only | Hyphenate when used as an adjective. |
| evidence-backed | Hyphenate when used as an adjective. |

Do not use "Research Core 2.0" to describe a capability that has not been implemented and validated. Use "Atlas 2.0 research direction" for the broader framework and name specific implemented components precisely.

The Python distribution version and historical runner version are distinct: the distribution is version 2.0.0; the embedded runner identifies itself as Research Core 1.1.2.

## Headings, formatting, and links

- Use sentence case for headings in actively maintained documentation. Preserve the original titles of historical records and experimental artifacts unless issuing a new, versioned copy.
- Use Markdown headings in a logical hierarchy; do not skip levels.
- Use fenced code blocks with a language identifier for commands, source, and structured examples.
- Put one command per line when readers may need to copy or diagnose commands.
- Use relative links for files in the repository. Verify that every local target exists.
- Use descriptive link text instead of "click here".
- Keep tables concise; move long explanations into prose.
- Use consistent punctuation in bullets and numbered lists.

## Evidence and status language

Choose status words that describe what has actually happened:

- **Proposed:** specified but not implemented.
- **Implemented:** code or documentation exists.
- **Tested:** a named test or procedure was actually run; report its result.
- **Verified:** a stated property was checked using an identified method.
- **Validated:** evidence supports the intended construct or claim within a declared scope.

Do not use these terms interchangeably. A passing software test does not establish scientific validity or intervention efficacy. A synthetic demo is not a live model experiment. A retrospective protocol manifest is not prospective preregistration.

State the exact commit, model identifier, dataset, protocol, environment, and relevant settings when they matter. Mark unavailable information as unavailable; do not infer it.

## Historical and experimental artifacts

- Preserve historical protocols, interventions, task banks, preregistrations, raw results, and audit reports.
- Do not silently edit an artifact that served as an experimental condition or data source.
- Correct a historical artifact only through a new, versioned copy with a documented rationale and a link to the original.
- Editorial corrections to explanatory documentation must not alter experimental meaning, scoring definitions, denominators, or reported results.
- Preserve negative, null, failed, mixed, and contradictory findings.

## Review checklist

Before merging documentation changes, check spelling, grammar, headings, terminology, dates, version references, internal links, commands, code fences, and consistency with the actual repository state. Validate JSON and YAML syntax where applicable. If a statement depends on execution, cite the actual test or run rather than describing an intended result as completed.
