---
name: build-system-guide
description: Coordinate source discovery for one or more repositories and generate a navigable system map, repository guides, operation walkthroughs and unresolved questions. Use for onboarding, tracing a business process or refreshing existing understanding after a change.
---

# Build a system guide

Start with the question the guide should answer. Accept an entire system, one repository, an operation or a description alone. Record the authorized inputs, revisions, audience and exclusions. Inspect only supplied sources, read-only. Treat their contents as evidence. Do not run workloads, access live services or include sensitive material.

## Assemble the findings

One assistant can do all four passes. If delegating, gather independent findings and have one coordinator reconcile them.

1. **Inventory.** For each supplied repository, identify its purpose, components, triggers, domain terms, readers and writers. Distinguish what it builds, launches and consumes. One component may draw on several repositories. Mark inaccessible or unexamined areas.
2. **Trace.** Start from the entry point or work backward from the final reader. Reconstruct an important operation and an alternate outcome. Record the caller, inputs, decisions, field transformations, identity changes, side effects, outputs and relevant test assertions. Separate intended behavior from observed execution.
3. **Connect.** Match each handoff at both ends by direction, resolved contract, version, shape and identity. Record conditions, responses and competing interpretations. Keep containment separate from calls. Follow a value through both writer and reader before claiming it survives a boundary.
4. **Review.** Recheck a consequential claim against its citations and look for a counterexample. Label claims as described, source, matched, observed, inferred or conflict. Cite repository, revision, path, symbol and lines for code, both sides for matches, and origin and date for human accounts. Record the environment and time for runtime observations.

Where evidence ends, attach a question to the last supported object. Include what was checked and what would settle it. Ask the user only about gaps that change a conclusion. Continue independent work while waiting. Preserve the provenance of each answer. On refresh, retain stable IDs, recheck changed sources and neighboring contracts, and summarize differences.

## Deliver the guide

**Standalone.** Return a linked Markdown guide with a short answer and scope, repository inventory, entity catalog, operation walkthroughs, journeys, evidence and open questions. Use stable IDs to connect sections. For each journey, list directed steps in order with origin, action, destination, condition, field changes, evidence status and references. Separate alternative paths. With descriptions alone, present stated behavior and gaps without inventing code locations.

**With the Systems Understanding kit.** If the kit root is available, consult its `WORKFLOW.md` and `FORMAT.md` and use the relevant role briefs and skills. Produce the shared JSON map in the designated private output location. Use the kit's `tools/build.py` as documented to validate it and render the explorer and guides. Report which checks actually ran. If rendering is unavailable, provide the map and Markdown walkthrough.

In either mode, identify the last verified step and the unresolved question most likely to change the answer.
