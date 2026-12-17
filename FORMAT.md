# The shared system map

One UTF-8 JSON object per scoped study. This is the handoff between the assistant doing the reading and the tools generating the views. IDs start with a lowercase ASCII letter and contain lowercase letters, digits, underscores or hyphens. Repository, node and edge IDs must be distinct across those three groups. Evidence IDs have their own namespace.

## Records

| Key | Shape and meaning |
|---|---|
| `title`, `question`, `scope` | Short strings. Include inspected and excluded areas, environment if known and coverage limits. |
| `start` | ID of the node to open initially. |
| `repos` | Object keyed by repository ID. Each record has `label`, `summary`, `revision` (commit or captured snapshot identifier, null if unavailable), `refs` and optional `url`. Use a GitHub HTTPS repository URL without a trailing slash for commit links, with a full 40-character revision. Omit URL for other hosts. |
| `evidence` | Object keyed by reference ID. For code, supply `kind` set to `code`, a `repo` ID, a repository-relative `path`, `lines` as a string of the form `start-end` and a `symbol` or configuration key. Line spans are one-based and inclusive. For `human`, `document` or `runtime`, give `kind`, `label` and a sanitized `note`. Identify origin, date or version in the label or note and include environment for observations. |
| `nodes` | Object keyed by node ID. Each record has `label`, `summary`, `kind`, `repos` (array of related repository IDs), `status` and `refs`. Use kind `component`, `operation`, `entity`, `step`, `store`, `report`, `queue` or `job`. Use an empty repository list for an external or unassigned object. Describe each repository’s role explicitly. |
| `parent`, `facts` | Optional node attributes. `parent` is one containing node ID for drill-down. It implies no call or ordering. Each item in `facts` has `label`, `text`, `status` and `refs`. For operations cover registration, caller, input, handler, validation, transformations, results, alternate outcomes and test assertions where supported. |
| `edges` | Array of directed links. Each has `id`, `from` and `to` node IDs, `verb`, `detail`, `fields` (array of strings), `status` and `refs`. Explain conditions, correlation and changes in detail. Include both aliases in the fields when a value changes name. Model callbacks separately. |
| `journeys` | Array of `{label, summary, steps}` records. Each steps array lists a continuous walk by edge IDs in order. Use distinct walks for alternative outcomes. Start with the primary journey. The list may be empty for an inventory. |
| `questions` | Array of `{target, ask, check}` records. Target a repository, node or edge ID. State a missing fact and what to check. Keep unresolved peers here. |

## Evidence rules

Every `refs` array must identify at least one evidence record. Cover each repository assigned to a source-based claim with its own code citation. Facts inherit their node's repository list. If a rule applies to a single repository within a shared component, put it on an operation or step scoped to that repository. A human account and a separate runtime observation can coexist as two facts.

Always include the repository's `revision` key. A null revision can support a description, but code evidence requires a revision. Use [local citation checks](README.md#check-source-locations) where possible. A valid file and line range still require a reviewer to confirm the symbol and claim.

| Status | Requirement |
|---|---|
| `described` | Human or document reference. Preserve the scope of the account. |
| `source` | Direct code evidence with a repository revision. Use for local behavior. |
| `matched` | A static contract or data join supported on both ends. For separate repositories include code evidence from each. Explain which properties match. |
| `observed` | A supplied runtime observation with scope, time and environment. |
| `inferred` | Indirect evidence. Explain the assumption and how to check it. |
| `conflict` | At least two distinct references. Describe both interpretations and how to distinguish them. |

Keep unsupported assertions out of the map. If a logical connection is described but its transport is unknown, describe only the logical link and put the transport question on that edge. Never convert an inferred or described link into a static match just to complete a journey.
