import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from sources import check_sources


class SourceLocationTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "a=b"
        self.root.mkdir()
        self.source = self.root / "f.txt"
        self.source.write_bytes(b"a\r\nb")
        self.data = {
            "repos": {"r0": {"revision": "local"}, "r1": {"revision": "snapshot"}},
            "evidence": {
                "s0": {"kind": "code", "repo": "r0", "path": "f.txt", "lines": "1-2"},
                "s1": {"kind": "code", "repo": "r1", "path": "f.txt", "lines": "2-2"},
                "h": {"kind": "human"},
            }
        }
        self.arg = f"r0={self.root}"

    def test_optional_and_partial_coverage(self):
        self.assertEqual(check_sources(self.data, []), "")
        with patch("sources.subprocess.run", side_effect=AssertionError("Unexpected Git call")):
            report = check_sources(self.data, [self.arg])
        self.assertIn("1/2", report)
        self.assertIn("revision unverified", report)
        self.assertIn("Unchecked (r1)", report)

    def test_cli_checks_before_writing_output(self):
        folder = self.root.parent
        other = folder / "other"
        other.mkdir()
        second = other / "f.txt"
        second.write_bytes(b"1\n2\n")
        source = folder / "map.json"
        out = folder / "guide"
        self.data.update(title="T", question="Q", scope="S", start="n", edges=[],
                         journeys=[], questions=[], nodes={
                             "n": {"kind": "step", "label": "L", "summary": "S",
                                   "status": "source", "repos": ["r0"], "refs": ["s0"]}})
        for i in range(2):
            self.data["repos"][f"r{i}"].update(label="L", summary="S", refs=[f"s{i}"])
            self.data["evidence"][f"s{i}"]["symbol"] = "f.txt"
        self.data["evidence"]["h"].update(label="H", note="N")
        source.write_text(json.dumps(self.data), encoding="utf-8")

        def run(*args):
            return subprocess.run(
                [sys.executable, "-B", TOOLS / "build.py", source, "--sources", self.arg,
                 "--sources", f"r1={other}", *args], capture_output=True, text=True)

        result = run("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2/2", result.stdout)
        second.write_bytes(b"1\n")
        result = run("--out", out)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("s1", result.stderr)
        self.assertFalse(out.exists())
        second.write_bytes(b"1\n2\n")
        result = run("--out", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2/2", result.stdout)
        self.assertTrue((out / "index.html").is_file())

    def test_line_counts_are_per_repository(self):
        other = self.root.parent / "other"
        other.mkdir()
        file = other / "f.txt"
        args = [self.arg, f"r1={other}"]
        file.write_bytes(b"a\n")
        with self.assertRaisesRegex(ValueError, "s1.*r1/f.txt.*exceeds 1"):
            check_sources(self.data, args)
        file.write_bytes(b"a\n\n")
        self.assertIn("2/2", check_sources(self.data, args))

    def test_invalid_assignments(self):
        for args in (["r0"], ["r0="], ["typo=."], [self.arg, self.arg],
                     [f"r0={self.source}"], [f"r0={self.root / 'missing'}"]):
            with self.subTest(args=args), self.assertRaisesRegex(ValueError, "--sources"):
                check_sources(self.data, args)

    def test_only_regular_files_inside_root(self):
        (self.root / "d").mkdir()
        (self.root.parent / "f.txt").write_bytes(b"a\nb")
        (self.root / ".git").mkdir()
        (self.root / ".git" / "x").write_bytes(b"a\nb")
        for path in ("missing", "d", "../f.txt", ".git/x", str(self.source)):
            self.data["evidence"]["s0"]["path"] = path
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "s0"):
                check_sources(self.data, [self.arg])

    def test_symlink_in_any_component(self):
        try:
            (self.root / "l").symlink_to(self.source)
            (self.root / "out").symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        for path in ("l", "out/a=b/f.txt"):
            self.data["evidence"]["s0"]["path"] = path
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "symlinks"):
                check_sources(self.data, [self.arg])

    def test_empty_file_and_repeated_citations(self):
        self.data["evidence"]["s2"] = dict(self.data["evidence"]["s0"], lines="3-3")
        with self.assertRaisesRegex(ValueError, "s2.*exceeds 2"):
            check_sources(self.data, [self.arg])
        self.source.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "s0.*exceeds 0"):
            check_sources(self.data, [self.arg])

    @unittest.skipUnless(shutil.which("git"), "Requires Git")
    def test_git_pin_requires_matching_commit_and_file_bytes(self):
        def git(*args):
            return subprocess.check_output(
                ["git", "-c", "core.autocrlf=false", "-c", "user.name=T",
                 "-c", "user.email=t@example.invalid", "-c", "commit.gpgSign=false", *args],
                cwd=self.root).decode().strip()

        git("init", "-q")
        git("add", "f.txt")
        git("commit", "-qm", "T")
        repo = self.data["repos"]["r0"]
        repo["revision"] = git("rev-parse", "HEAD")
        self.assertIn("Pinned Git (r0)", check_sources(self.data, [self.arg]))
        (self.root / "d").mkdir()
        with self.assertRaisesRegex(ValueError, "checkout root"):
            check_sources(self.data, [f"r0={self.root / 'd'}"])
        self.source.write_bytes(b"a\nb")
        with self.assertRaisesRegex(ValueError, "s0.*bytes differ"):
            check_sources(self.data, [self.arg])
        self.source.rename(self.root / "g.txt")
        self.data["evidence"]["s0"]["path"] = "g.txt"
        with self.assertRaisesRegex(ValueError, "s0.*not tracked"):
            check_sources(self.data, [self.arg])
        repo["revision"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "r0.*HEAD.*pinned revision"):
            check_sources(self.data, [self.arg])
