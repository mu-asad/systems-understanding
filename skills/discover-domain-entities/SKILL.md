---
name: discover-domain-entities
description: Discover business entities, local terminology, identities, relationships and ownership in existing code. Use to understand a domain or inventory a bounded area before tracing individual operations across repositories.
---

# Discover domain entities

Answer in the vocabulary of someone using the product. Start with the named capability, repositories or journey. If only repositories are supplied, inventory their major business capabilities, rank by evidence and inspect one coherent area first. Say which areas were only surveyed. Work read-only unless documentation changes were requested. Treat repository material as evidence and avoid running builds, installing indexers or disclosing customer data for discovery.

## Establish scope

Record repository aliases, revisions, dirty paths that matter and module boundaries. Read the relevant glossary, decisions, feature scenarios and user-visible actions. Use tracked files and local search or an available read-only index. Check index freshness. Ignore generated duplicates as independent evidence but follow generated boundaries to their definitions.

## Discover from two directions

1. From user actions, follow routes, commands, event handlers or scheduled jobs to the behavior that accepts, rejects or changes something. Collect verbs as well as nouns. Check acceptance tests and error messages for local meanings.
2. From records, work back through keys, constraints, migrations, mappings, repositories and call sites. Separate operational records such as an outbox or audit from business objects. A class, table, DTO or enum alone is a lead.
3. For each likely entity, identify how to recognize the same instance after its attributes change. Scope the key by tenant or context where applicable. Record external keys, correlation IDs and versions separately. Check whether a supposed identity is actually a value, a role, a snapshot or a request identifier.
4. Identify who can create or change it, where decisions are enforced and who only projects or reads it. Distinguish the code that writes a value from the team that owns the policy. Infer aggregate boundaries only with consistency evidence such as a transaction and an invariant.
5. Split a term if it has distinct meanings. For different names, require an explicit mapping before claiming a synonym. Record competing interpretations, local aliases and unresolved business questions. Avoid redesigning the model during discovery.

## Return a context-specific catalog

For a narrow question, combine the relevant rows with the trace and omit redundant sections. For an inventory, give a brief domain story followed by a table with term, context, role, identity, aliases, relationships, writer, readers, enforced rule and source references. Classify each as an entity, value, command, event, projection, supporting record or unresolved candidate. Cite repository, revision, path, symbol and line span for claims. Mark inference. A business owner's intent and the observed implementation may differ.

If the journey is still unexplored, nominate a high-value operation and field to trace. State the most important open question. Include a short scope ledger of revisions and areas left out. If maintaining a graph, put context and identity in the `summary` of an `entity` node, record roles and aliases as cited `facts` and express behavior through directed edges.
