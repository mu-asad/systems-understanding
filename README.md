# Systems Understanding

Use a coding assistant to turn existing repositories into a guide a developer can navigate. Start with the whole system, inspect a repository, follow a business operation or trace a field back to its source. Keep unresolved questions attached to the exact step where evidence ends.

**[Getting started](GETTING_STARTED.md)** · [Workflow](WORKFLOW.md) · [Coordinator skill](skills/build-system-guide/SKILL.md) · [Map format](FORMAT.md)

First time here? [Set up your workspace and copy the starter prompt](GETTING_STARTED.md) to generate a guide for one or more repositories.

## Run a study

Give your assistant read access to the repositories in scope. Choose a separate, private location for the findings. The workflow works with any assistant that can read the material and follow Markdown instructions.

- **Standalone skill** — copy the chosen folder under [skills](skills/), including any `references/` subdirectory. Open its `SKILL.md` directly or use your assistant's skill discovery mechanism. The standalone coordinator produces a linked Markdown guide.
- **Full kit** — keep the repository together for the role briefs, shared graph format, validation and interactive explorer. Start with the following request.

> Read WORKFLOW.md and follow the build-system-guide skill. Inspect the repositories I specify, read-only. Explain the purpose and boundaries of each, how they connect and what the important operations do. Trace the business process I choose, including field changes, decisions, alternate outcomes and tests. Check both sides of each connection. Ask focused questions where evidence runs out. Write the shared map and generated guide to the private output directory I specify. State what you inspected and what remains unverified.

For a narrower study, name one repository, operation or field and use the relevant skill directly. A single assistant can run the whole workflow. If the assistant supports delegation, distribute the four [role briefs](agents/) and let one coordinator reconcile the results. An assistant without local file access needs the instructions and scoped source material supplied to it.

## Skills and roles

| Skill | What the developer learns |
|---|---|
| [Build a system guide](skills/build-system-guide/SKILL.md) | How the pieces fit together, what is known and what to investigate next |
| [Map a repository](skills/map-repository/SKILL.md) | What it implements, configures or consumes and where work enters and leaves |
| [Discover domain entities](skills/discover-domain-entities/SKILL.md) | What the business terms mean, which identities matter and who can change them |
| [Explain an operation](skills/explain-operation/SKILL.md) | What invokes it, what decisions it makes, how failures behave and what tests establish |
| [Trace entity transformations](skills/trace-entity-transformations/SKILL.md) | How values change, disappear, persist and reappear downstream |
| [Connect repository contracts](skills/connect-repository-contracts/SKILL.md) | Which boundaries match and what remains unresolved |

The [repository reader](agents/repository-reader.md) inventories each codebase. The [operation reader](agents/operation-reader.md) traces behavior. The [connection reader](agents/connection-reader.md) joins findings. The [evidence reviewer](agents/evidence-reviewer.md) looks for unsupported conclusions.

## Generate and explore the guide

The assistant reads source and writes a JSON graph following [FORMAT.md](FORMAT.md). The Python tools validate and render that graph offline. They use Python 3.10+ with no third-party packages. Optional checks against a pinned commit additionally require local Git. Run from the kit root with the paths appropriate to your study. Choose a new output directory for the first build.

```sh
python3 tools/build.py /path/to/private/map.json --check
python3 tools/build.py /path/to/private/map.json --out /path/to/private/guide
```

### Check source locations

Add `--sources REPO_ID=/path/to/checkout` to either command. Use the repository ID from the map and repeat the flag for each available root. The checker reports coverage and names any repositories with unchecked code references. Without the flag, validation checks only the map.

For every mapped root, the checker verifies regular files and inclusive line ranges. It rejects symbolic links in citation paths. A 40-character hexadecimal revision also requires the checkout root, matching Git HEAD and tracked file bytes identical to the pinned version. Line-ending conversion can cause a mismatch. Other snapshot identifiers support location checks with the revision marked unverified. Review the cited symbols and interpretations yourself.

### Rebuild safely

Use `--out /path/to/private/guide --replace` to refresh a previously generated guide. The tool stages new files and checks the existing directory against its hidden `.systems-understanding.json` inventory. It refuses to replace an unmarked guide, edited or missing files, extra entries or symbolic links. Use a new path for older guides or folders containing notes. Keep the input map outside the output folder and let only one process write a guide at a time.

### Navigate the output

Open the generated **index.html** locally. Switch between an overview and a detailed path. Select a step or handoff to inspect its behavior, source references, downstream connections and questions. Use the repository, catalog and field views to enter the same graph from another direction. Browser history preserves your route through the guide. Views appear when the map contains relevant information.

The generated **README.md** links to the system diagram, journeys, catalog, connections, repository guides, operation walkthroughs, questions and evidence. Markdown readers without diagram support can use the linked journey lists. Edit the map and rebuild to keep all views consistent.

## Evidence and privacy

The validator checks record structure, reference IDs, citation coverage, containment and journey continuity. It cannot decide whether code supports a claim, whether versions run together or whether coverage is complete. Review the source links and scope. Keep human accounts, code, matching interfaces, runtime observations and disputed interpretations distinct.

The explorer embeds the entire supplied map. Treat it and the generated Markdown as having the same sensitivity as the map. Keep study data and generated output outside this repository. Only publish findings after reviewing the audience and authorization.

## Development

Run `python3 -B -m unittest discover -s tests -v`. [CI](.github/workflows/tests.yml) runs the suite on pushes and pull requests.

Released under the [MIT License](LICENSE).
