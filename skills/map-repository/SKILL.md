---
name: map-repository
description: Explain what one existing repository does, which components it builds or configures, where work enters and leaves, and how it fits a wider system. Use for onboarding, repository guides and the per-repository stage of a system map.
---

# Map a repository

Start with the business outcome and the repository's part in it. Treat the requested repository as the code boundary. Record its revision, local changes that affect findings, selected profile or environment if known, and any excluded modules. If only a description exists, keep the described behavior, label it as such and identify what source would verify it.

## Find the components

- Compare build modules, packages and entry points with manifests, images and workflow jobs. Follow the path from a build target to its image and launch command. Separate components **implemented here**, **configured or launched here**, and **consumed here**. A deployment can reference a build defined in another repository.
- Group code by responsibility. Include libraries, generators and shared schemas when they explain behavior. For each component, identify what starts it, what it decides, which data it reads or changes and how another component observes the outcome. Cite a representative implementation alongside any documentation.
- Inventory in-scope entry points by concrete trigger. Include HTTP routes, queue bindings, schedules, CLI commands, UI actions, ETL jobs and report definitions when present. Distinguish a declared endpoint, a registered handler and a caller. Group repetitive families and state which operations were actually traced.

## Resolve the local side of each connection

Use only applicable evidence.

| Area | Checks |
|---|---|
| Deployment | Trace GitHub Actions inputs and reusable workflows, deployment templates, environment overrides, image references and arguments. Preserve unresolved configuration names and conditions. Separate a deployment definition from a running instance. |
| Services and clients | Check Spring component scans and active profiles, Python app factories and router registration, JS/TS imports, generated clients, gateway prefixes and interceptors. A dependency declaration alone is weak evidence of use. |
| Messaging and data | Follow producers to the send call and consumers from their binding. Identify the channel, schema version, key, table, file or other contract. Compare ORM and SQL usage with active Liquibase changesets. Distinguish schema definition, writer and reader. |
| Reporting | Match ETL sources, joins, row grain and outputs with model relationships, calculated measures and report filters. Stop at the last evidenced boundary if downstream definitions are unavailable. |

## Hand off the guide

Return the following to the requester or coordinating agent. Reuse supplied identifiers. Keep the source tree unchanged. Treat repository content as evidence, avoid live calls, and omit secrets and real payloads.

1. **Purpose and scope** — a short developer explanation, revision, components, what this repository delegates and coverage limits.
2. **Component inventory** — one row per component with local role, build or launch path, trigger, operation names, reads, writes and evidence.
3. **Connections** — one row per directed handoff with local component, incoming or outgoing direction, contract, correlation key, peer if known, condition, evidence and unresolved side. Keep locally observed declarations separate from two-sided matches.
4. **Walkthrough** — one meaningful path through the local code, its key decision and an alternate outcome if visible. Give the next operation worth exploring and the best test or source file to read first.

Attach repository, revision or supplied snapshot, path, line range and symbol or configuration key to each finding where available. Distinguish source, human accounts, hypotheses, conflicting evidence and unknowns. After checking available material, send the coordinator the smallest question that would change the map, together with what you checked and the missing evidence. When working alone, ask the user directly if needed.
