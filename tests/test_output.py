import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from output import MARKER, write_guide


class GuideReplacementTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.out = self.folder / "guide"
        self.old = {"index.html": "old", "operations/a.md": "A"}
        self.new = {"index.html": "new", "operations/b.md": "B"}

    def test_rebuild_removes_only_stale_generated_pages(self):
        write_guide(self.out, self.old)
        write_guide(self.out, self.new, replace=True)
        self.assertEqual((self.out / "index.html").read_text(), "new")
        self.assertFalse((self.out / "operations/a.md").exists())
        self.assertEqual((self.out / "operations/b.md").read_text(), "B")
        write_guide(self.out, self.new, replace=True)
        self.assertEqual(list(self.folder.iterdir()), [self.out])

    def test_no_marker_or_malformed_marker(self):
        self.out.mkdir()
        note = self.out / "index.html"
        note.write_text("original")
        for marker in (None, "invalid", "{}"):
            if marker:
                (self.out / MARKER).write_text(marker)
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                write_guide(self.out, self.new, replace=True)
            self.assertEqual(note.read_text(), "original")

    def test_preserve_edited_missing_extra_files_and_empty_folders(self):
        for change in ("edit", "remove", "add", "directory"):
            out = self.folder / change
            write_guide(out, self.old)
            page = out / "operations/a.md"
            if change == "edit":
                page.write_text("hand edited")
            elif change == "remove":
                page.unlink()
            elif change == "add":
                (out / ".notes").write_text("notes")
            else:
                (out / "user").mkdir()
            with self.subTest(change=change), self.assertRaises(ValueError):
                write_guide(out, self.new, replace=True)
            self.assertEqual((out / "index.html").read_text(), "old")
            if change == "edit":
                self.assertEqual(page.read_text(), "hand edited")

    def test_reject_symlink_in_tree_or_at_output(self):
        write_guide(self.out, self.old)
        alias = self.folder / "alias"
        try:
            alias.symlink_to(self.out, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError):
            write_guide(alias, self.new, replace=True)
        page = self.out / "operations/a.md"
        target = self.folder / "external"
        page.rename(target)
        page.symlink_to(target)
        with self.assertRaises(ValueError):
            write_guide(self.out, self.new, replace=True)
        self.assertEqual(target.read_text(), "A")

    def test_restore_on_failed_install(self):
        write_guide(self.out, self.old)
        rename = Path.rename

        def fail_install(path, target):
            if path.name == "new":
                raise OSError("test rename failure")
            return rename(path, target)

        with patch.object(Path, "rename", fail_install), self.assertRaisesRegex(OSError, "test rename"):
            write_guide(self.out, self.new, replace=True)
        self.assertEqual((self.out / "index.html").read_text(), "old")
        self.assertEqual(list(self.folder.iterdir()), [self.out])
