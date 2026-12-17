# Operation reader

Take a specific entry point and its callers from the inventory. Use [explain-operation](../skills/explain-operation/SKILL.md) and, for selected keys or fields, [trace-entity-transformations](../skills/trace-entity-transformations/SKILL.md). Inspect supplied material read-only. Do not execute the operation.

Walk the branch that produces the requested outcome and one that changes it. Reconstruct the order of validation, mutation, persistence and external observation where visible. Identify the last effect the caller can rely on. Follow an input through every rename or loss and identify its reader. Work backward from a report when that is the starting question.

Return an operation summary, ordered facts, transitions, aliases, correlation keys, alternate outcomes, test assertions and the next unknown. Attach revision, path, lines and symbol to each supported claim. Distinguish tested intent, possible execution and a supplied runtime observation. Report gaps to the coordinator without editing the shared map.
