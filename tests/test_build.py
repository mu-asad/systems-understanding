import json
import re
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from build import build, pages, unique, validate


class SystemGuideTests(unittest.TestCase):
    def setUp(self):
        # Abstract graph for validation and renderer invariants.
        self.data = {
            "title": "T", "question": "Q", "scope": "S", "start": "n0",
            "repos": {}, "evidence": {}, "nodes": {}, "questions": [],
            "edges": [{"id": "e0", "from": "n0", "to": "n1", "verb": "V", "detail": "D",
                       "fields": ["f"], "status": "matched", "refs": ["s0", "s1"]}],
            "journeys": [{"label": "J", "summary": "S", "steps": ["e0"]}]
        }
        for i in range(2):
            repo, ref, node = f"r{i}", f"s{i}", f"n{i}"
            self.data["repos"][repo] = {
                "label": repo, "summary": repo, "revision": str(i) * 40, "refs": [ref]}
            self.data["evidence"][ref] = {
                "kind": "code", "repo": repo, "path": f"{i}.txt", "lines": "1-2", "symbol": ref}
            self.data["nodes"][node] = {
                "label": node, "kind": "operation", "summary": node,
                "repos": [repo], "status": "source", "refs": [ref]}

    def test_pinned_and_local_references(self):
        repo = self.data["repos"]["r0"]
        repo["url"] = "https://github.com/test/test"
        output = pages(self.data)
        self.assertIn("repositories/r0.md", output)
        self.assertIn("operations/n1.md", output)
        self.assertIn(f'{repo["url"]}/blob/{repo["revision"]}/0.txt#L1-L2', output["evidence.md"])
        self.assertIn("1.txt:1-2", output["evidence.md"])
        self.assertNotIn("/1.txt#L", output["evidence.md"])

    def test_no_source_available(self):
        self.data.update(repos={}, edges=[], journeys=[], evidence={
            "s": {"kind": "human", "label": "H", "note": "N"}})
        for node in self.data["nodes"].values():
            node.update(repos=[], refs=["s"], status="described")
        output = pages(self.data)
        self.assertFalse(any(k.startswith("repositories/") for k in output))
        self.assertNotIn("/blob/", output["evidence.md"])
        for status in ("observed", "source", "matched", "conflict"):
            with self.subTest(status=status), self.assertRaises(ValueError):
                node["status"] = status
                validate(self.data)

    def test_one_sided_contract_is_not_a_match(self):
        self.data["evidence"]["s2"] = dict(self.data["evidence"]["s0"], path="2.txt")
        self.data["edges"][0]["refs"] = ["s0", "s2"]
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_cross_repository_link_needs_matching_status(self):
        self.data["edges"][0]["status"] = "source"
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_bad_source_locations(self):
        ref = self.data["evidence"]["s0"]
        for key, value in (("path", "../wrong"), ("lines", "9-5"), ("lines", "0-1")):
            original = ref[key]
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                ref[key] = value
                validate(self.data)
            ref[key] = original

    def test_unresolved_fact(self):
        self.data["nodes"]["n0"]["facts"] = [
            {"label": "L", "text": "T", "status": "source", "refs": ["missing"]}]
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_missing_revision_names_repository(self):
        del self.data["repos"]["r1"]["revision"]
        with self.assertRaisesRegex(ValueError, r"repos\.r1\.revision is required"):
            validate(self.data)

    def test_fact_requires_node_repository_evidence(self):
        node = self.data["nodes"]["n0"]
        fact = {"label": "F", "text": "T", "status": "source", "refs": ["s1"]}
        node["facts"] = [fact]
        with self.assertRaisesRegex(ValueError, r"n0\.facts\[0\] needs code"):
            validate(self.data)
        fact["refs"] = ["s0"]
        validate(self.data)
        node.update(repos=["r0", "r1"], refs=["s0", "s1"])
        with self.assertRaisesRegex(ValueError, r"n0\.facts\[0\] needs code"):
            validate(self.data)
        fact.update(status="matched", refs=["s0", "s1"])
        validate(self.data)

    def test_check_cannot_replace(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "map.json"
            source.write_text(json.dumps(self.data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "--replace requires --out"):
                build(source, replace=True)

    def test_journey_continuity_and_callback(self):
        self.data["journeys"][0]["steps"] = ["e0", "e0"]
        with self.assertRaises(ValueError):
            validate(self.data)
        self.data["edges"].append(dict(self.data["edges"][0], id="e1", **{"from": "n1", "to": "n0"}))
        self.data["journeys"][0]["steps"] = ["e0", "e1", "e0"]
        validate(self.data)

    def test_cyclic_containment_rejected(self):
        self.data["nodes"]["n0"]["parent"] = "n1"
        self.data["nodes"]["n1"]["parent"] = "n0"
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_duplicate_identifiers_do_not_overwrite_claims(self):
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}', object_pairs_hook=unique)
        self.data["edges"].append(dict(self.data["edges"][0], id="n0"))
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_text_cannot_end_the_embedded_data_block(self):
        self.data["title"] = "</script><script>bad()</script>"
        output = pages(self.data)
        self.assertNotIn(self.data["title"], output["index.html"])
        self.assertNotIn(self.data["title"], output["README.md"])
        payload = re.search(r'<script type="application/json"[^>]*>(.*?)</script>',
                            output["index.html"], re.DOTALL)
        self.assertEqual(json.loads(payload[1]), self.data)

    def test_rebuild_preserves_existing_output(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "map.json"
            source.write_text(json.dumps(self.data), encoding="utf-8")
            out = Path(folder) / "guide"
            build(source, out)
            notes = out / "README.md"
            notes.write_text("reviewed", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                build(source, out)
            self.assertEqual(notes.read_text(encoding="utf-8"), "reviewed")

    def test_parent_exposes_child_handoffs_and_questions(self):
        nodes = self.data["nodes"]
        nodes["n2"] = dict(nodes["n0"], label="n2")
        nodes["n0"]["parent"] = "n2"
        self.data["questions"] = [{"target": k, "ask": f"Q{k}", "check": "C"}
                                  for k in ("n0", "n1", "e0")]
        page = pages(self.data)["operations/n2.md"]
        self.assertIn("../connections.md#edge-e0", page)
        self.assertIn("Qn0", page)
        self.assertIn("Qe0", page)
        self.assertNotIn("Qn1", page)

    def test_unknown_target_rejected(self):
        self.data["questions"] = [{"target": "missing", "ask": "Q", "check": "C"}]
        with self.assertRaises(ValueError):
            validate(self.data)
