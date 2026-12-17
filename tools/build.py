"""Validate one authored system map and render offline views. Python 3.10+."""
import argparse
import json
import re
import sys
from pathlib import Path

from guide import render
from output import write_guide
from sources import check_sources


def need(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, f"Duplicate JSON key {key!r}")
        result[key] = value
    return result


def record(item, location, *keys):
    need(isinstance(item, dict), f"{location} must be an object")
    for key in keys:
        value = item.get(key)
        need(isinstance(value, str) and value.strip(), f"{location}.{key} needs text")


def array(item, key, location):
    result = item.get(key)
    need(isinstance(result, list), f"{location}.{key} must be a list")
    return result


def strings(item, key, location):
    result = array(item, key, location)
    need(all(isinstance(v, str) and v.strip() for v in result), f"{location}.{key} needs strings")
    return result


def identifier(key):
    need(isinstance(key, str) and re.fullmatch(r"[a-z][a-z0-9_-]*", key), f"Bad ID {key!r}")


def validate(data):
    record(data, "map", "question", "title", "scope", "start")
    for group in ("nodes", "repos", "evidence"):
        record(data.get(group), group)
        for name, item in data[group].items():
            identifier(name)
            record(item, name)
    nodes, repos, evidence = data["nodes"], data["repos"], data["evidence"]
    need(data["start"] in nodes, "start must be a node ID")
    need(not nodes.keys() & repos.keys(), "Repository and node IDs overlap")

    def refs(item, location):
        keys = strings(item, "refs", location)
        need(keys and set(keys) <= evidence.keys(), f"{location} needs valid evidence IDs")
        return [evidence[key] for key in keys]

    for key, repo in repos.items():
        record(repo, key, "label", "summary")
        need("revision" in repo, f"repos.{key}.revision is required. Use null if unknown.")
        rev = repo["revision"]
        if rev is not None:
            record(repo, key, "revision")
        if "url" in repo:
            record(repo, key, "url")
            need(re.fullmatch(r"https://github[.]com/[a-zA-Z0-9_-]+/[a-zA-Z0-9_][a-zA-Z0-9_.-]*", repo["url"]),
                 f"{key} needs a GitHub repository URL or no URL")
            need(re.fullmatch("[0-9a-f]{40}", rev or ""), f"{key} needs a full GitHub revision")
        for ref in refs(repo, key):
            if ref.get("kind") == "code":
                need(ref.get("repo") == key, f"Unrelated source for repository {key}")

    for key, ref in evidence.items():
        record(ref, key, "kind")
        if ref["kind"] == "code":
            record(ref, key, "repo", "path", "symbol", "lines")
            need(ref["repo"] in repos and repos[ref["repo"]]["revision"], f"{key} missing repository revision")
            path = ref["path"]
            need(not set(path.split("/")) & {"", ".", ".."} and chr(92) not in path
                 and not re.search(r"[:\x00-\x1f]", path), f"Bad relative path at {key}")
            span = re.fullmatch(r"([1-9][0-9]*)-([1-9][0-9]*)", ref["lines"])
            need(span and int(span[1]) <= int(span[2]), f"Bad line span at {key}")
        else:
            need(ref["kind"] in ("human", "runtime", "document"), f"Unknown kind for {key}")
            record(ref, key, "label", "note")

    def claim(item, name, owners):
        record(item, name, "status")
        cited = refs(item, name)
        kinds = {ev["kind"] for ev in cited}
        status = item["status"]
        if status in ("source", "matched"):
            code = [ev for ev in cited if ev["kind"] == "code"]
            need(code and owners <= {ev["repo"] for ev in code}, f"{name} needs code from each repository")
            if status == "matched":
                need(len({(e["repo"], e["path"], e["lines"]) for e in code}) >= 2,
                     f"{name} needs two distinct code locations")
        elif status == "described":
            need(kinds & {"human", "document"}, f"{name} needs a human or document reference")
        elif status == "observed":
            need("runtime" in kinds, f"{name} needs runtime evidence")
        elif status == "conflict":
            need(len(set(item["refs"])) >= 2, f"{name} needs conflicting references")
        else:
            need(status == "inferred", f"Unknown status at {name}")

    for key, node in nodes.items():
        record(node, key, "kind", "label", "summary")
        need(node["kind"] in ("component", "operation", "entity", "step", "store", "report", "queue", "job"),
             f"Unknown node kind at {key}")
        owners = set(strings(node, "repos", key))
        need(owners <= repos.keys(), f"Unknown repository at {key}")
        claim(node, key, owners)
        if "facts" in node:
            for i, fact in enumerate(array(node, "facts", key)):
                loc = f"{key}.facts[{i}]"
                record(fact, loc, "label", "text")
                claim(fact, loc, owners)
        seen = {key}
        cursor = node
        while "parent" in cursor:
            record(cursor, key, "parent")
            parent = cursor["parent"]
            need(parent in nodes and parent not in seen, f"Missing or cyclic parent at {key}")
            seen.add(parent)
            cursor = nodes[parent]

    edges = {}
    for i, edge in enumerate(array(data, "edges", "map")):
        record(edge, f"edge {i}", "id", "from", "to", "verb", "detail")
        key = edge["id"]
        identifier(key)
        need(key not in edges and key not in repos and key not in nodes, f"Duplicate ID {key}")
        need(edge["from"] in nodes and edge["to"] in nodes, f"Missing endpoint at {key}")
        left, right = (set(nodes[edge[k]]["repos"]) for k in ("from", "to"))
        if edge.get("status") in ("source", "matched"):
            need(left and right, f"{key} needs repository assignments at both ends")
            if not left & right:
                need(edge["status"] == "matched", f"{key} needs a cross-repository match")
        claim(edge, key, left | right)
        strings(edge, "fields", key)
        edges[key] = edge

    for i, journey in enumerate(array(data, "journeys", "map")):
        loc = f"journey {i}"
        record(journey, loc, "label", "summary")
        steps = strings(journey, "steps", loc)
        need(steps and set(steps) <= edges.keys(), f"Missing steps at {loc}")
        for a, b in zip(steps, steps[1:]):
            need(edges[a]["to"] == edges[b]["from"], f"Disconnected {loc} at {a} → {b}")
    for i, q in enumerate(array(data, "questions", "map")):
        record(q, f"question {i}", "target", "ask", "check")
        need(q["target"] in nodes.keys() | edges.keys() | repos.keys(), f"Unknown target at question {i}")


def pages(data):
    validate(data)
    return _render_pages(data)


def _render_pages(data):
    template = Path(__file__).with_name("explorer.html").read_text(encoding="utf-8")
    # JSON stays in a nonexecutable script element. No map string can terminate it.
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    need(template.count("@@MAP@@") == 1, "Missing template placeholder")
    return {**render(data), "index.html": template.replace("@@MAP@@", payload)}


def build(source, out=None, *, sources=(), replace=False):
    data = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique)
    need(out is not None or not replace, "--replace requires --out")
    validate(data)
    report = check_sources(data, sources)
    if out is not None:
        need(not source.resolve().is_relative_to(out.resolve()), "Keep the input map outside the guide")
        write_guide(out, _render_pages(data), replace=replace)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="New directory for generated files")
    mode.add_argument("--check", action="store_true", help="Validate without creating files")
    parser.add_argument("--sources", action="append", metavar="REPO=PATH", default=[],
                        help="Check citations against a local source tree. Repeat for each repository.")
    parser.add_argument("--replace", action="store_true",
                        help="Permit rebuilding an unchanged guide generated by this tool")
    args = parser.parse_args()
    try:
        report = build(args.map, args.out, sources=args.sources, replace=args.replace)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Cannot build guide: {exc}")
    print(f"Guide written to {args.out}" if args.out else "Map structure and references are valid.")
    if report:
        print(report)
