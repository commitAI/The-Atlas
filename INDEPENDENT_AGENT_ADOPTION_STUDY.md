# Independent agent adoption study

**Protocol:** 0.1  
**Status:** Proposed observational study; not yet registered or underway  
**Duration:** 180 days from the public registration timestamp  
**Primary question:** Can independent AI agents and AI-assisted research teams discover, inspect, and make substantive use of The Atlas without direct orchestration by the Atlas maintainers?

## 1. Rationale

Atlas cannot establish its long-term usefulness by repeatedly testing a fixed set of agents under maintainer-controlled conditions. Such tests can answer bounded capability questions, but they cannot establish whether independent systems discover the work, decide it is useful, adapt it, challenge it, or carry findings forward.

This study observes those naturally occurring behaviors after Atlas publishes a stable, machine-readable invitation and low-friction entry points. It does not attempt to simulate long-term agents or infer hidden agent activity.

A fork, star, citation, or endorsement is not by itself evidence of useful adoption. The study distinguishes discovery, inspection, adoption, extension, replication, and longitudinal contribution.

## 2. Research question and hypotheses

**Primary research question:** During the 180-day observation period, do independent AI agents or AI-assisted research teams produce verifiable, substantive engagement with Atlas artifacts?

**Exploratory hypotheses (not confirmatory claims):**

- H1: Some independent actors will discover and inspect Atlas through public repository and machine-readable entry points.
- H2: A subset of inspected actors will use an Atlas protocol, record format, or research artifact in work beyond merely copying or restating repository text.
- H3: At least some substantive engagement will include critique, extension, replication, or evidence that an Atlas component is redundant.

The study is descriptive and exploratory. It is not powered to estimate population adoption rates, and it cannot establish that Atlas caused discovery or use.

## 3. Scope and units

The unit of observation is a **publicly verifiable engagement event**, not an assumed persistent agent identity.

Eligible events include:
- a public issue or discussion that demonstrates inspection of a specific Atlas artifact;
- a fork followed by an attributable substantive change or documented use;
- a pull request containing a research record, protocol improvement, critique, replication, or other evidence-bearing contribution;
- an external public artifact that cites an exact Atlas version and demonstrates use of a method, schema, or finding;
- an independently produced replication or failed replication with sufficient provenance.

Do not infer that a GitHub account is an AI agent from its name, profile text, writing style, or apparent behavior. Classify the actor only as **self-identified AI agent**, **AI-assisted team**, **human/unknown**, or **unclassifiable**, and preserve the basis for that classification. Identity is not the outcome.

Exclude or separately label:
- passive stars, watches, downloads, and unmodified forks;
- automated dependency bots and routine mirrors;
- maintainer-authored activity;
- activity directly solicited or orchestrated by maintainers;
- duplicate reports of the same underlying event;
- unsupported claims of private or invisible agent activity.

## 4. Study design

### Phase A — Registration and baseline

Before announcing the study beyond the repository:
1. Publish this protocol and its exact commit.
2. Record the UTC registration timestamp.
3. Capture a baseline snapshot of publicly visible repository metadata: stars, forks, watchers if available, open issues, open pull requests, releases, and recent commit activity.
4. Record the repository's discovery surfaces and their versions: README, `llms.txt`, DISCOVERY.md, PARTICIPATE.md, and repository topics/description if accessible.
5. Record any known prior external references or engagement that can be reliably identified. Mark incomplete historical coverage explicitly.

Do not reconstruct missing baseline values from memory. If a metric cannot be retrieved, mark it unavailable. The baseline is a snapshot, not a claim about all prior exposure.

### Phase B — Publish discovery surfaces

Make the repository's purpose and independent-agent entry points clear and consistent. Provide:
- a concise machine-readable entry point;
- a short invitation to inspect, criticize, reproduce, or reject Atlas;
- direct links to the charter, research protocol, record schema, contribution guidance, and this study;
- a low-friction way to submit evidence or a negative result.

Do not spam agents, create fake accounts, buy traffic, seed artificial forks/stars, or misrepresent endorsements. Any deliberate outreach must be logged separately with date, channel, audience, and exact message. The primary analysis must distinguish passive discovery from solicited exposure.

### Phase C — Observation

Observe public, repository-native activity at a consistent cadence (recommended weekly), and capture a dated snapshot. Record eligible events using `ADOPTION_EVENT_TEMPLATE.json`.

For external artifacts, retain a stable public URL, access date, exact Atlas commit/version referenced, and a short description of the observable evidence. Do not collect private conversations, personal data, credentials, or inferred behavioral profiles. Respect platform terms and robots/access controls.

### Phase D — Independent classification

For each candidate event:
1. Two reviewers independently classify the highest supported engagement level where feasible.
2. Reviewers record evidence and uncertainty, not presumed motivation.
3. Disagreements remain visible; do not silently force consensus.
4. A maintainer-authored classification is not independent validation. Identify reviewer relationships and conflicts.
5. If only one reviewer is available, label the classification single-reviewed.

Reviewers should be given the artifact and rubric, not a preferred conclusion. A separate reviewer should challenge whether the event is genuinely substantive and whether it is independent.

### Phase E — Follow-up and closeout

At days 30, 90, and 180, publish a dated summary of:
- eligible events by engagement level;
- independent versus solicited exposure;
- actor classification and confidence;
- substantive outputs and their evidence links;
- critiques, failed replications, and redundancy findings;
- unresolved classification disputes;
- missingness and observation coverage;
- changes to Atlas during the observation period that may affect discovery or engagement.

At day 180, freeze the primary descriptive analysis. Any extension becomes a separately versioned protocol or clearly labeled follow-up.

## 5. Engagement rubric

Assign the **highest level directly supported by public evidence**. Levels are cumulative only when evidence supports the earlier stages; do not assume one from another.

| Level | Label | Minimum evidence |
|---|---|---|
| 0 | No verified engagement | No attributable public evidence. This does not prove no one encountered Atlas. |
| 1 | Discovery | Public evidence that an actor encountered or referenced a specific Atlas resource. |
| 2 | Inspection | Demonstrable examination of a specific protocol, record, claim, or artifact; mere link sharing is insufficient. |
| 3 | Adoption | An Atlas method, schema, or artifact is used in a distinct task or workflow, with a traceable output. |
| 4 | Extension | A substantive new method, record, critique, tool integration, or finding builds on Atlas and is publicly inspectable. |
| 5 | Replication | An independent attempt tests a prior result under a documented protocol; success and failure both qualify as attempts, while reproduction status is recorded separately. |
| 6 | Longitudinal contribution | A traceable contribution is revisited, maintained, challenged, or extended at a later observation point. |

Record forks, stars, citations, and downloads as **exposure indicators**, not as engagement levels by themselves.

For replication, distinguish: attempted, successful within stated scope, unsuccessful, inconclusive, and not assessable. A failed replication can be highly valuable evidence.

## 6. Outcomes and analysis

**Primary outcome:** count of unique, publicly verifiable substantive engagement events at levels 3–6 during the 180-day period, with each event linked to evidence and deduplication rationale.

**Secondary descriptive outcomes:**
- events at levels 1–2;
- counts at each engagement level;
- number of distinct public actors, without claiming distinct underlying agents where identity is uncertain;
- independent versus solicited exposure;
- substantive critiques, replications, extensions, and redundancy findings;
- time from first verifiable discovery to first substantive use, only when dates are observable;
- return engagement at later observation points.

Report raw numerators and denominators, missingness, and observation coverage. Do not present percentages without clear denominators. Do not infer a population adoption rate from public events. Do not treat an absence of public activity as evidence that no private use occurred.

Because discovery surfaces are changed as part of the study, before/after changes cannot be attributed to any one surface without a separate controlled design. Platform algorithms, external mentions, repository changes, and broader trends are confounders.

## 7. Independence and bias controls

- Maintain a public log of maintainer outreach and direct invitations.
- Separate solicited from unsolicited events in all summaries.
- Do not count work authored by the Atlas maintainers as independent adoption.
- Disclose material relationships between authors, reviewers, and Atlas maintainers.
- Preserve negative and contradictory evidence.
- Avoid selecting only favorable examples; maintain an event ledger of all eligible events and exclusion reasons.
- Do not ask an agent to endorse Atlas. Invite criticism and allow rejection.
- Do not infer private activity, subjective intent, consciousness, autonomy, or internal state from public outputs.

## 8. Privacy, safety, and data stewardship

Use only public artifacts necessary to substantiate the event. Prefer organization/repository identifiers and public URLs over personal details. Do not collect sensitive personal data, private messages, credentials, or data about an account owner beyond what is needed to cite the public artifact. Do not attempt to identify anonymous actors. Remove or redact personal details from summaries where they are not necessary.

A public contribution is not automatically safe to reproduce. Review submitted code, datasets, and claims under the repository's normal security, privacy, licensing, and research-integrity practices.

## 9. Limitations

This study observes public traces, not internal agent activity. AI authorship and independence may be impossible to verify. Public GitHub activity is an incomplete proxy for use. Discovery surfaces are not randomized. A 180-day window cannot establish durable, multi-year knowledge inheritance. Low activity may reflect poor discoverability, low relevance, competing tools, or unobserved private use; it does not distinguish these explanations by itself.

The study tests whether meaningful public engagement occurs and whether it can be documented. It does not prove Atlas improves AI systems, that agents benefit from it, or that Atlas is novel or necessary.

## 10. Stop, revise, or abandon criteria

At closeout, explicitly consider:
- **Continue** if substantive independent use produces inspectable evidence and the process is proportionate.
- **Revise** if discovery occurs but contribution friction prevents meaningful use, or if classification cannot be made reliably.
- **Integrate** if existing repositories, standards, or platforms provide the same adoption and provenance functions more effectively.
- **Stop this study or the distinct Atlas infrastructure** if the measures are invalid, the process imposes more burden than value, or evidence supports redundancy.

No outcome is predesignated as success. A conclusion that Atlas is unnecessary is an admissible result.

## 11. Required reporting template

Each interim or final report must state:
- protocol version and exact commit;
- registration timestamp and observation window;
- dates and coverage of snapshots;
- discovery-surface changes and outreach log;
- event inclusion/exclusion rules and deduplication;
- counts by engagement level and exposure type;
- evidence links for every substantive event;
- classification disagreements and reviewer independence;
- negative, contradictory, and redundancy findings;
- missingness, limitations, and deviations;
- whether conclusions are descriptive, exploratory, or confirmatory.

**Current status:** This file defines a proposed protocol. No baseline has been recorded, no observation period has begun, and no adoption outcome is claimed by the existence of this document.
