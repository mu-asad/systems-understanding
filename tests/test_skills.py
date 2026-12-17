"""Verify that each skill's Markdown references survive a standalone install."""

import re
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit


SKILLS = Path(__file__).resolve().parents[1] / "skills"


class PortableSkillsTests(unittest.TestCase):
    def test_individual_skill_folders(self):
        folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertTrue(folders)
        for folder in folders:
            with self.subTest(skill=folder.name), TemporaryDirectory() as temp:
                root = Path(temp).resolve() / folder.name
                shutil.copytree(folder, root, symlinks=True)
                entry = root / "SKILL.md"
                self.assertTrue(entry.is_file())
                pending = [entry]
                visited = set()
                while pending:
                    document = pending.pop()
                    if document in visited:
                        continue
                    visited.add(document)
                    self.assertTrue(document.resolve().is_relative_to(root), document)
                    text = document.read_text(encoding="utf-8")
                    for href in re.findall(r"\]\(([^)]+)\)", text):
                        url = urlsplit(href)
                        if url.scheme or url.netloc or not url.path:
                            continue
                        target = (document.parent / unquote(url.path)).resolve()
                        self.assertTrue(target.is_relative_to(root), href)
                        self.assertTrue(target.is_file(), href)
                        if target.suffix == ".md":
                            pending.append(target)
                self.assertEqual(visited, set(root.rglob("*.md")), "Unlinked skill resource")
