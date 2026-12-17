# Systems Understanding

Use a coding assistant to turn existing repositories into a guide a developer can navigate. Start with the whole system, inspect a repository, follow a business operation or trace a field back to its source. Keep unresolved questions attached to the exact step where evidence ends.

**[Start with the workflow](WORKFLOW.md)** · [Coordinator skill](skills/build-system-guide/SKILL.md) · [Map format](FORMAT.md)

## Run a study

Give your assistant read access to this kit and the repositories in scope. Choose a separate, private location for the findings. Keep this kit's directories together so the relative links work. No installation, model provider, agent framework or automatic skill discovery is required.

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

The assistant reads source and writes a JSON graph following [FORMAT.md](FORMAT.md). The optional Python tools validate that graph and render it. They use the Python 3.10+ standard library, require no credentials and make no network calls. Run from the kit root with the paths appropriate to your study. The output directory must be new.

```sh
python3 tools/build.py /path/to/private/map.json --check
python3 tools/build.py /path/to/private/map.json --out /path/to/private/guide
```

Open the generated **index.html** locally. Switch between an overview and a detailed path. Select a step or handoff to inspect its behavior, source references, downstream connections and questions. Use the repository, catalog and field views to enter the same graph from another direction. Browser history preserves your route through the guide. Views appear when the map contains relevant information.

The generated **README.md** links to the system diagram, journeys, catalog, connections, repository guides, operation walkthroughs, questions and evidence. Markdown readers without diagram support can use the linked journey lists. Edit the map and rebuild to keep all views consistent.

## Evidence and privacy

The validator checks record structure, reference IDs, citation coverage, containment and journey continuity. It cannot decide whether code supports a claim, whether versions run together or whether coverage is complete. Review the source links and scope. Keep human accounts, code, matching interfaces, runtime observations and disputed interpretations distinct.

The explorer embeds the entire supplied map. Treat it and the generated Markdown as having the same sensitivity as the map. Keep study data and generated output outside this repository. Only publish findings after reviewing the audience and authorization.

Run the tool tests with `python3 -B -m unittest discover -s tests -v`.
