"""Optional offline location checks for code references in a validated map."""

import hashlib
import os
from pathlib import Path
import re
import subprocess


def _git(root, *args):
    # Inspect the selected checkout only, without lazy fetches, filters or index writes.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_OPTIONAL_LOCKS="0",
               GIT_NO_REPLACE_OBJECTS="1")
    result = subprocess.run(
        ["git", "--literal-pathspecs", "-c", "core.fsmonitor=false", *args],
        cwd=root, env=env, capture_output=True)
    if result.returncode:
        raise ValueError(f"Git could not read {args[0]} in the supplied checkout")
    return result.stdout


def _lines(root, path, pin):
    # Reject symlinks even when they lead back inside the tree. A citation names
    # the file at the given location, not the contents of a link target.
    file = root
    for part in path.split("/"):
        if part in ("", ".", "..") or part.casefold() == ".git":
            raise ValueError("unsafe source path")
        file = file / part
        if file.is_symlink():
            raise ValueError("symlinks cannot be cited as source files")
    if not file.is_file() or not file.resolve(strict=True).is_relative_to(root):
        raise ValueError("missing file or not a regular file inside the source root")

    if pin:
        entry = _git(root, "ls-tree", "-z", pin, "--", path)
        header, _, name = entry.partition(b"\t")
        if name != os.fsencode(path) + b"\0" or not header.startswith((b"100644 blob ", b"100755 blob ")):
            raise ValueError("file is not tracked at the pinned revision")
        # Match the Git blob over raw bytes without invoking checkout-specific filters.
        digest = hashlib.sha1(f"blob {file.stat().st_size}\0".encode(), usedforsecurity=False)

    count = 0
    with file.open("rb") as stream:
        for line in stream:
            count += 1
            if pin:
                digest.update(line)
    if pin and digest.hexdigest().encode() != header.split()[-1]:
        raise ValueError("file bytes differ from the pinned revision")
    return count


def check_sources(data, assignments):
    """Check each supplied repo_id=directory and report any unchecked code citations."""
    if not assignments:
        return ""
    code = {k: v for k, v in data["evidence"].items() if v["kind"] == "code"}
    roots = {}
    pins = {}
    for assignment in assignments:
        repo, _, path = assignment.partition("=")
        if not path.strip() or repo not in data["repos"]:
            raise ValueError(f"Expected --sources with a known repo_id=directory, got {assignment!r}")
        if repo in roots:
            raise ValueError(f"Duplicate --sources for {repo}")
        try:
            root = Path(path).expanduser().resolve(strict=True)
            if not root.is_dir():
                raise ValueError("expected a source directory")
            roots[repo] = root
            revision = data["repos"][repo]["revision"] or ""
            if re.fullmatch("[0-9a-fA-F]{40}", revision):
                if _git(root, "rev-parse", "--show-prefix").strip():
                    raise ValueError("expected the checkout root")
                head = _git(root, "rev-parse", "--verify", "HEAD").decode().strip()
                if head != revision.lower():
                    raise ValueError(f"HEAD {head} differs from pinned revision {revision}")
                pins[repo] = head
        except (OSError, RuntimeError, ValueError) as exc:
            raise ValueError(f"--sources {repo}: {exc}") from exc

    lengths = {}
    checked = 0
    skipped = set()
    for key, ref in code.items():
        repo, path = ref["repo"], ref["path"]
        if repo not in roots:
            skipped.add(repo)
            continue
        try:
            if (repo, path) not in lengths:
                lengths[repo, path] = _lines(roots[repo], path, pins.get(repo))
            count = lengths[repo, path]
            if int(ref["lines"].split("-")[1]) > count:
                raise ValueError(f"span {ref['lines']} exceeds {count} lines")
            checked += 1
        except (OSError, RuntimeError, ValueError) as exc:
            raise ValueError(f"Evidence {key} ({repo}/{path}): {exc}") from exc

    report = [f"Checked {checked}/{len(code)} code citation locations."]
    for label, group in (("Pinned Git", pins), ("Local snapshot, revision unverified", roots.keys() - pins.keys()),
                         ("Unchecked", skipped)):
        if group:
            report.append(f"{label} ({', '.join(sorted(group))}).")
    return " ".join(report)
