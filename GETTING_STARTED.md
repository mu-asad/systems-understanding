# Getting started

Start with one question about a repository or a process that crosses repositories. Your coding assistant reads the source and writes a map. The included Python tool checks that map and turns it into an offline explorer and linked Markdown guides.

For a first run, choose one repository or two that work together. One assistant can do the whole study. No provider-specific setup is required.

## 1. Set up your workspace

Open a terminal in a private folder that contains your application checkouts. Run these commands from that parent folder. Skip the clone if you already have the kit.

```sh
git clone https://github.com/mu-asad/systems-understanding.git
mkdir -p knowledge
python3 --version
```

Rendering requires Python 3.10 or later with no additional packages. Git is also used to check sources pinned to commits. If you only need a Markdown walkthrough, you can use the [standalone coordinator skill](skills/build-system-guide/SKILL.md) without running Python.

```text
workspace/                     ← open this folder in your coding assistant
├── systems-understanding/     ← this kit
├── repo-a/                    ← first application checkout
├── repo-b/                    ← optional second checkout
└── knowledge/                 ← private output for this study
```

Existing checkouts can stay where they are. Give the assistant read access to the kit and only the source folders you want studied. Grant write access to `knowledge/` and leave `knowledge/guide/` for the builder to create. If `knowledge/` already contains a study, use a fresh folder and adjust the paths below.

Keep the output outside the kit and application repositories. The explorer embeds the full map, including source paths and evidence.

## 2. Start the study

Replace `repo-a` and `repo-b` with your folder names or paths. Remove the second repository for a single-repository study. Paste the following into your coding assistant. If you already know which operation or field matters, add it to the first line.

```text
Build a system guide for repo-a and repo-b. Save the results in knowledge/.
Read systems-understanding/WORKFLOW.md and
systems-understanding/skills/build-system-guide/SKILL.md.
Use the relevant skills and role briefs. Work read-only on the application
repositories. Do not call live services or include secrets or real payloads.

1. Discover
   Record each repository's revision, purpose, components, entry points
   and dependencies. Identify domain terms and where repositories connect.
   Show me the initial inventory and recommend one journey to trace.
   Pause here so I can confirm or change the focus.

2. Trace
   Follow the chosen journey from its trigger to its observable outcome.
   Explain each important operation, input, decision, field transformation,
   side effect and relevant test. Include one alternate outcome if visible.
   Verify handoffs from both ends and cite files, symbols and line ranges.

3. Clarify
   Search the supplied sources before asking me focused questions.
   Distinguish my answers, direct code evidence, static matches, runtime
   observations, inferences and conflicts. Keep unresolved gaps visible.

4. Generate
   Create knowledge/map.json using systems-understanding/FORMAT.md.
   Run systems-understanding/tools/build.py to validate the map and check
   citations with --sources for each available checkout. Render the guide
   in knowledge/guide/. Tell me where to start, which checks ran and
   what remains unverified.
```

At the pause, choose a journey or reply **“Continue with the recommended journey.”** For an uninterrupted run, remove the pause instruction before sending the prompt.

If your assistant cannot run commands, ask it to produce the JSON map, save it as `knowledge/map.json`, then [build the guide manually](#4-check-or-rebuild-manually) before exploring it.

## 3. Explore the result

Open **`knowledge/guide/index.html`** in a browser. In **Journey**, select a path and switch between **Overview** and **Detailed path** when both are available. Select a step to see its behavior or a connecting arrow to inspect a handoff. Expand **Evidence** to check a claim. Use **Repositories**, **Catalog**, **Fields** or **Questions** to start from a different angle. Views depend on what the map contains.

```text
knowledge/
├── map.json                   Editable source for all views
└── guide/
    ├── index.html             Interactive explorer
    ├── README.md              Markdown starting point
    ├── catalog.md             Components, entities and steps
    ├── journeys.md            Ordered paths and alternate outcomes
    ├── connections.md         Handoffs and field changes
    ├── evidence.md            Source references and other evidence
    ├── questions.md           Open questions and next checks
    ├── repositories/          One page per mapped repository
    ├── operations/            One page per mapped operation
    └── .systems-understanding.json   Hidden inventory for safe rebuilds
```

The `repositories/` and `operations/` folders appear only when corresponding records exist. To review the first result, pick a consequential claim and follow its citations. A valid line range alone cannot establish that the code supports the interpretation.

## 4. Check or rebuild manually

Skip this step if the assistant already generated the guide. The commands below run from **`workspace/`**, after `knowledge/map.json` exists. Each `--sources` value pairs a repository ID from the map's `repos` object with its local checkout path. Adjust both sides and remove any unused flag.

```sh
python3 systems-understanding/tools/build.py knowledge/map.json --check \
  --sources repo-a=./repo-a --sources repo-b=./repo-b

python3 systems-understanding/tools/build.py knowledge/map.json --out knowledge/guide \
  --sources repo-a=./repo-a --sources repo-b=./repo-b
```

If no checkout is available, omit the source flags and report that local citations remain unchecked. If a pinned revision fails, compare the recorded commit with the checkout before changing the map.

For updates, edit `map.json` and generate into a fresh directory. To reuse an unchanged generated folder, add `--replace` to the build command. [Guarded replacement](README.md#rebuild-safely) preserves hand edits by refusing to overwrite a changed folder.

## 5. Ask follow-up questions

Keep the map and the same source directories available. Replace the bracketed terms with names from your guide.

- “Walk me through [operation] from its caller to its final effect. Which failures change that outcome?”
- “Trace [field] backward from its reader. Where is it renamed, defaulted or dropped?”
- “If [contract] changes, which consumers use it and what evidence supports each dependency?”
- “Which rules in [operation] have test assertions? Distinguish tests you inspected from tests you ran.”
- “Compare the current checkouts with the revisions in knowledge/map.json. Recheck changed claims and adjacent connections. Preserve the previous guide and summarize the differences.”

See the [workflow](WORKFLOW.md) for review and refresh steps, or [choose an individual skill](README.md#skills-and-roles) for a smaller question.
