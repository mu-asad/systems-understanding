---
name: explain-operation
description: Explain what a specific API endpoint, message handler, job, ETL step or report measure does in an existing system. Use for an operation walkthrough with branch behavior, field changes, side effects, tests and source evidence.
---

# Explain an operation

Answer the developer's question in one sentence first. State who invokes the operation, what changes and what the caller can conclude when it finishes. If source is absent, distinguish the described responsibility from unknown implementation details. Never invent a route, symbol, status code or persistence step.

## Pin down the entry

Match the requested operation to its registration and implementation in the specified revision. Disambiguate by caller, version, profile, payload or trigger. Preserve alternatives if still unclear.

- **HTTP** — compose method, base path, version, route parameters and proxy rewrites. Check Spring controller or JAX-RS annotations and injected implementation, Python router mounts and dependencies, or JS/TS router composition and middleware. Compare the effective route with the actual client request and response handling.
- **Event or job** — identify binding, filter, envelope and key, or schedule, launch command and arguments. Resolve configuration indirection where possible. Separate the action that starts work from the code that performs it.
- **ETL or report** — identify the input grain, join keys, selection window, aggregation, output grain and refresh conditions. For a displayed number, work backward through the measure, filter context and model relationships to the closest supported input.

## Follow the behavior

Trace the normal path and a materially different outcome. Start at input decoding or selection. Check identity, authorization, validation, defaults, dispatch and domain rules where relevant. Follow the implementation through return, acknowledgement or failure. Inspect exception handlers, transactions, asynchronous callbacks and retry paths before claiming what survives a failure.

- Capture each consequential field as input → rule and condition → output. Track identifiers separately across data representations. Check aliases, missing versus null values, unit conversions, redaction and discarded information.
- Distinguish an accepted request from each downstream effect. Verify the trigger and completion condition of every asynchronous step independently. Consider partial failures, duplicates and retries where the code supports them.
- Locate the assertions that exercise the important rule or branch. Follow Cucumber steps to their implementation. Distinguish a mocked call from an integration assertion and a test read from a test run. Where evidence runs out, state the most discriminating example to test.

## Return an operation walkthrough

Use stable names from the parent map when available. Keep source read-only, do not call live services, and use synthetic values for examples.

| Section | Findings to return |
|---|---|
| Contract | Caller or trigger, effective route or binding, handler, essential inputs, outputs and correlation keys. |
| Steps | Ordered symbol, decision or transformation, input and output, effect, evidence. Make the point of handoff explicit. |
| Outcomes | For each branch, condition, response or acknowledgement, durable effects, work still pending and caller behavior. Mark unknowns. |
| Tests and gaps | Assertion and coverage limits, unresolved claims and the next source or question that would settle them. |

Cite repository, revision or snapshot, path, symbol and line range for each supported claim. Label inferred behavior and human statements separately. If evidence conflicts, preserve both readings. Return unresolved questions to the coordinating agent with the specific boundary and sources checked. If working alone, ask the user only when the answer matters and cannot be found in the supplied material.
