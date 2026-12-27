# Architecture and Prior-Art Review — Historical Proposal

**Status:** Superseded as the current architecture direction by Atlas 2.0. Preserved for historical provenance.  
**Original scope:** Research/design proposal against Research Core 1.1.2.

This document proposed reducing the custom evaluation harness and investigating a narrow contribution around independent evaluation of AI self-improvement. It identified substantial overlap with existing work, but its proposed centre of gravity was too narrow to define the full purpose of The Atlas.

The current direction is defined by ATLAS_CHARTER.md, RESEARCH_MODEL.md, RESEARCH_PROTOCOL.md, and ROADMAP.md.

## What remains valid

1. Generic model execution, adapters, prompt optimization, and evaluation infrastructure should be reused where established tools are adequate.
2. Research Core 1.1.2 is a narrow prompt-context pilot, not a recursive self-improvement system.
3. The v0.8 intervention and public task banks are historical development artifacts, not evidence of broad efficacy.
4. Prior-art review is mandatory before any novelty claim.
5. Evaluator independence, sealed evaluation, matched budgets, full-loop replication, and explicit negative results are essential when studying self-improvement.
6. If Atlas has no distinct contribution, it should reduce, integrate upstream, or stop.

## What changes

The Atlas research agenda is no longer defined solely by recursive self-improvement or evaluator reliability. Those remain important topics within a broader program: cumulative, evidence-grounded understanding of AI systems and the interventions that affect them.

The project should not begin by building another general agent, benchmark, optimizer, or evaluation runner. It should begin with the research question and the evidence needed to answer it.

## Prior-art register

The original source-linked prior-art review is preserved in the Git history of this file. It remains a starting point, not a current systematic review. Before making a new research claim, update the literature review and compare primary papers, code, datasets, evaluation protocols, and independent replications.

## Historical conclusion

The original proposal concluded that Atlas should shrink before it grows. That remains a valid anti-redundancy rule. Atlas 2.0 applies the same rule to the wider research ecosystem: build only what is needed to make cumulative AI research more reliable.
