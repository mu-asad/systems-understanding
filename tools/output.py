"""Publish guides from a staging directory, preserving edited output."""
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path


MARKER = ".systems-understanding.json"
FORMAT = "systems-understanding/guide-v1"


def manifest(folder):
    """Inventory actual entries, including empty directories. Never follow links."""
    hashes = {}

    def visit(directory):
        for child in directory.iterdir():
            name = child.relative_to(folder).as_posix()
            if child.is_symlink() or os.path.ismount(child):
                raise ValueError(f"Refusing to replace link or mount at {name}")
            if child.is_dir():
                hashes[name + "/"] = None
                visit(child)
            elif not child.is_file():
                raise ValueError(f"Unexpected file type at {name}")
            elif name != MARKER:
                hashes[name] = hashlib.sha256(child.read_bytes()).hexdigest()

    visit(folder)
    return {"format": FORMAT, "files": hashes}


def check_unchanged(folder):
    marker = folder / MARKER
    if (folder.is_symlink() or not folder.is_dir() or os.path.ismount(folder)
            or marker.is_symlink() or not marker.is_file()):
        raise ValueError(f"Expected an existing generated guide with {MARKER} in {folder}")
    try:
        saved = json.loads(marker.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"Invalid guide marker in {folder}") from exc
    if not (folder / "index.html").is_file() or saved != manifest(folder):
        raise ValueError("Guide contents have changed. Preserve your edits and use a new --out path.")


def write_guide(out, files, *, replace=False):
    if not out.name or out.name == "..":
        raise ValueError("Choose a dedicated guide directory")
    existing = out.exists() or out.is_symlink()
    if existing:
        if not replace:
            raise FileExistsError(f"{out} already exists. Choose a new directory or use --replace.")
        check_unchanged(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".guide-", dir=out.parent))
    new, previous = stage / "new", stage / "previous"
    try:
        new.mkdir()
        for name, text in files.items():
            path = new / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        (new / MARKER).write_text(json.dumps(manifest(new), sort_keys=True, indent=2) + "\n",
                                  encoding="utf-8")
        if existing:
            out.rename(previous)
        try:
            if existing:
                check_unchanged(previous)
            if out.exists() or out.is_symlink():
                raise FileExistsError(f"Another writer created {out}")
            new.rename(out)
        except BaseException:
            if existing:
                if out.exists() or out.is_symlink():
                    raise OSError(f"Previous output preserved at {previous}")
                previous.rename(out)
            raise
        if existing:
            shutil.rmtree(previous)
    finally:
        # Never discard the previous output if recovery itself failed.
        if not previous.exists() and not previous.is_symlink():
            shutil.rmtree(stage)
