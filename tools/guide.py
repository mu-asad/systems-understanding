"""Build linked Markdown guides from a validated system map, without file I/O."""

import re
from html import escape
from urllib.parse import quote


def _text(value):
    """Treat all input as single-line text, even inside tables and links."""
    value = escape(" ".join(value.split()), quote=False)
    value = re.sub(r"([\\`*|~#])", r"\\\1", value)
    value = value.replace("[", "&#91;").replace("]", "&#93;")
    value = re.sub(r"(?<!\w)_|_(?!\w)", r"\\_", value)
    return re.sub(r"^(\d*)([+\-.)])(?= )", r"\1\\\2", value)


def _source(repo, ref):
    url, rev = repo.get("url") or "", repo.get("revision") or ""
    path, lines = ref["path"], ref["lines"]
    if (not re.fullmatch(r"https://github\.com/[\w-]+/[\w.-]+", url, re.ASCII)
            or url.rsplit("/", 1)[1] in {".", ".."}
            or not re.fullmatch(r"[a-fA-F0-9]{40}", rev)
            or not re.fullmatch(r"[1-9]\d*(-[1-9]\d*)?", lines)
            or set(path.split("/")) & {"", ".", ".."}):
        return None
    return f"{url}/blob/{rev}/{quote(path)}#L{lines.replace('-', '-L')}"


def _diagram(steps, nodes):
    def plain(text):
        return " ".join(re.sub(r"[^\w./{} -]", " ", text).split()) or "…"

    names = {}
    lines = ["```mermaid", "flowchart TD"]
    for edge in steps:
        start, end = edge["from"], edge["to"]
        for key in (start, end):
            if key not in names:
                names[key] = f"n{len(names)}"
                lines.append(f'    {names[key]}["{plain(nodes[key]["label"])}"]')
        verb, arrow = plain(edge["verb"]), "-->"
        if edge["status"] in {"inferred", "conflict", "described"}:
            verb += " · " + edge["status"]
            arrow = "-.->"
        lines.append(f'    {names[start]} {arrow}|"{verb}"| {names[end]}')
    return "\n".join([*lines, "```"])


def render(data: dict) -> dict[str, str]:
    """Return UTF-8-ready page contents under relative POSIX paths."""
    repos, nodes = data["repos"], data["nodes"]
    edges = {e["id"]: e for e in data["edges"]}
    journeys, questions = data["journeys"], data["questions"]
    if any(not re.fullmatch("[a-z][a-z0-9_-]*", k) for k in (*repos, *nodes, *edges)):
        raise ValueError("Invalid guide identifier")
    pages = {}

    def save(path, blocks):
        pages[path] = "\n\n".join(block for block in blocks if block) + "\n"

    def section(title, items):
        rows = [f"- {item}" for item in items]
        return f"## {title}\n\n" + "\n".join(rows) if rows else ""

    def link(key, root=""):
        if key in repos:
            label, path = repos[key]["label"], f"repositories/{key}.md"
        elif key in nodes:
            label = nodes[key]["label"]
            path = (f"operations/{key}.md" if nodes[key]["kind"] == "operation"
                    else f"catalog.md#node-{key}")
        else:
            label, path = edges[key]["verb"], f"connections.md#edge-{key}"
        return f"[{_text(label)}]({root}{path})"

    def route(edge, root=""):
        return (f"{link(edge['from'], root)} → **{link(edge['id'], root)}**"
                f" → {link(edge['to'], root)} · {_text(edge['status'])}")

    nav = "[System](README.md) · [Journeys](journeys.md) · [Catalog](catalog.md) · [Connections](connections.md) · [Questions](questions.md) · [Evidence](evidence.md)"
    back = "[System](../README.md) · [Journeys](../journeys.md) · [Catalog](../catalog.md) · [Evidence](../evidence.md)"
    sources = ["# Evidence", nav, "Numbered citations link to the source where a pinned link is available."]
    refs = {}
    for i, (key, ref) in enumerate(data["evidence"].items(), 1):
        url = None
        if ref["kind"] == "code":
            repo = repos[ref["repo"]]
            url = _source(repo, ref)
            path = _text(ref["path"] + ":" + ref["lines"])
            target = f"[{path}]({url})" if url else path
            symbol = _text(ref["symbol"])
            revision = _text(repo.get("revision") or "unresolved revision")
            body = f"{link(ref['repo'])} · {revision} · {target}"
            if ref["symbol"] != ref["path"].split("/")[-1]:
                body += f" · {symbol}"
        else:
            body = f"{_text(ref['kind'])} · **{_text(ref['label'])}** — {_text(ref['note'])}"
        refs[key] = i, url
        sources.append(f'<a name="e{i}"></a> **E{i}** · {body}')
    save("evidence.md", sources)

    def cite(item, root=""):
        result = [_text(item["status"])] if item.get("status") else []
        for key in item["refs"]:
            i, url = refs[key]
            result.append(f"[E{i}]({url or root + 'evidence.md#e' + str(i)})")
        return " · ".join(result)

    def doubts(ids, root=""):
        return (f"[{_text(q['ask'])}]({root}questions.md#q{i})"
                for i, q in enumerate(questions, 1) if q["target"] in ids)

    def facts(node, root=""):
        return [f"**{_text(f['label'])}** — {_text(f['text'])}\n\n{cite(f, root)}"
                for f in node.get("facts", [])]

    operations = [k for k, n in nodes.items() if n["kind"] == "operation"]
    overview = [f"# {_text(data['title'])}", f"**{_text(data['question'])}**",
                _text(data["scope"]), "[Interactive explorer](index.html) · " + nav.split(" · ", 1)[1],
                f"Start with {link(data['start'])} — {_text(nodes[data['start']]['summary'])}"]
    paths = ["# Journeys", nav]
    if journeys:
        first = journeys[0]
        overview += [f"## {_text(first['label'])}", _text(first["summary"]),
                     _diagram([edges[k] for k in first["steps"]], nodes)]
        overview.append(section("Follow a journey", (
            f"[{_text(j['label'])}](journeys.md#journey-{i})" +
            (f" — {_text(j['summary'])}" if i > 1 else "") for i, j in enumerate(journeys, 1))))
    else:
        paths.append("No complete journey has been mapped in this scope.")
    for i, journey in enumerate(journeys, 1):
        paths += [f'<a name="journey-{i}"></a>', f"## {_text(journey['label'])}",
                  _text(journey["summary"]),
                  "\n".join(f"{j}. {route(edges[k])}" for j, k in enumerate(journey["steps"], 1))]
    save("journeys.md", paths)
    overview += [section("Repositories", (f"{link(k)} — {_text(r['summary'])}" for k, r in repos.items())),
                 section("Operations", (link(k) for k in operations)),
                 section("Open questions", doubts({q["target"] for q in questions}))]
    save("README.md", overview)

    catalog = ["# System catalog", nav]
    for key, node in nodes.items():
        owners = ", ".join(link(r) for r in node["repos"]) or "Repository unresolved"
        parent = f" · Part of {link(node['parent'])}" if node.get("parent") else ""
        catalog += [f'<a name="node-{key}"></a>', f"## {_text(node['label'])}",
                    f"{_text(node['kind'])} · {owners}{parent}", _text(node["summary"]), cite(node)]
        if node["kind"] != "operation":
            catalog.extend(facts(node))
            continue
        local = {key}
        for child, candidate in nodes.items():
            while "parent" in candidate:
                if candidate["parent"] == key:
                    local.add(child)
                    break
                candidate = nodes[candidate["parent"]]
        related = [e for e in edges.values() if e["from"] in local or e["to"] in local]
        ids = {*local, *(e["id"] for e in related)}
        catalog.append(f"Walkthrough for {link(key)}")
        save(f"operations/{key}.md", [
            f"# {_text(node['label'])}", back, _text(node["summary"]), cite(node, "../"),
            section("Repositories", (link(r, "../") for r in node["repos"])),
            "## Behavior" if node.get("facts") else "", *facts(node, "../"),
            section("Inside this operation", (link(k, "../") for k, n in nodes.items() if n.get("parent") == key)),
            section("Incoming", (route(e, "../") for e in related if e["from"] not in local)),
            section("Internal", (route(e, "../") for e in related if e["from"] in local and e["to"] in local)),
            section("Outgoing", (route(e, "../") for e in related if e["to"] not in local)),
            section("Journeys", (f"[{_text(j['label'])}](../journeys.md#journey-{i})"
                                 for i, j in enumerate(journeys, 1) if ids.intersection(j["steps"]))),
            section("Open questions", doubts(ids, "../"))])
    save("catalog.md", catalog)

    for key, repo in repos.items():
        local = {k for k, n in nodes.items() if key in n["repos"]}
        connected = [e for e in edges.values() if e["from"] in local or e["to"] in local]
        revision = _text(repo.get("revision") or "Unresolved revision")
        save(f"repositories/{key}.md", [
            f"# {_text(repo['label'])}", back, _text(repo["summary"]), revision, cite(repo, "../"),
            section("In this repository", (f"{link(k, '../')} · {_text(n['kind'])} — {_text(n['summary'])}"
                                           for k, n in nodes.items() if k in local)),
            section("Incoming", (route(e, "../") for e in connected if e["from"] not in local)),
            section("Internal", (route(e, "../") for e in connected if e["from"] in local and e["to"] in local)),
            section("Outgoing", (route(e, "../") for e in connected if e["to"] not in local)),
            section("Open questions", doubts({key, *local, *(e["id"] for e in connected)}, "../"))])

    connections = ["# Connections", nav]
    for key, edge in edges.items():
        fields = ", ".join(_text(f) for f in edge["fields"])
        connections += [f'<a name="edge-{key}"></a>', f"## {_text(edge['verb'])}",
                        f"{link(edge['from'])} → {link(edge['to'])}", _text(edge["detail"]),
                        f"**Fields** · {fields}" if fields else "", cite(edge), *doubts({key})]
    if not edges:
        connections.append("No connections have been mapped in this scope.")
    save("connections.md", connections)

    checks = ["# Open questions", nav]
    for i, question in enumerate(questions, 1):
        checks += [f'<a name="q{i}"></a>', f"## {_text(question['ask'])}",
                   f"{link(question['target'])} · {_text(question['check'])}"]
    if not questions:
        checks.append("No open questions recorded in this scope.")
    save("questions.md", checks)
    return pages
