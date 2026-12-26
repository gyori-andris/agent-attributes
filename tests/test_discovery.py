import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.discover import discover, frontmatter, project


ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "examples/lab"
REFERENCE = {"version": "0.1", "visibility": "reference"}


class DiscoveryTests(unittest.TestCase):
    def test_experience_cases(self):
        cases = sorted((ROOT / "evals/cases").glob("*.json"))
        self.assertTrue(cases)
        for file in cases:
            with self.subTest(case=file.stem):
                case = json.loads(file.read_text())
                self.assertEqual(file.stem, case["scenario"])
                bundle = ROOT / "examples" / case["bundle"]
                entries = discover(bundle, case["tag"])
                for word in case["forbidden"]:
                    self.assertNotIn(word.casefold(), json.dumps(entries).casefold())
                paths = [e["path"] for e in entries if e["visibility"] == "reference"]
                shadows = [e for e in entries if e["visibility"] == "shadow"]
                self.assertCountEqual(paths, case["references"])
                self.assertCountEqual(
                    shadows, [dict(s, visibility="shadow") for s in case["shadows"]]
                )
                owners = []
                for path in paths:
                    with (bundle / path).open("rb") as stream:
                        doc = frontmatter(stream)
                    if doc["type"] == "Agent Object":
                        owners.append(doc["agent_object"]["id"])
                for owner in [case["owner"], *(e["via"] for e in shadows)]:
                    if owner is not None:
                        self.assertEqual(owners.count(owner), 1)

    def test_private_metadata_is_irrelevant_even_to_sort_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("gateway", "tenant", "internal"):
                for file in (LAB / name).glob("*.md"):
                    (root / f"{name}-{file.name}").write_bytes(file.read_bytes())
            before = discover(root)
            self.assertEqual(len(before), 3)
            private = root / "tenant-OBJECT.md"
            (root / "aaa.md").write_text(
                private.read_text()
                .replace("Amber", "Blue")
                .replace("canary-tag", "delivery")
            )
            private.unlink()
            self.assertEqual(discover(root), before)
            self.assertEqual(len(discover(root, "delivery")), 1)

    def test_legacy_and_unknown_inputs_do_not_opt_in(self):
        doc = {
            "type": "Agent Object",
            "title": "Relay",
            "agent_object": {"id": "relay"},
        }
        self.assertIsNone(project(doc, "OBJECT.md"))
        for attrs in [
            None,
            {},
            {"visibility": "reference"},
            dict(REFERENCE, version="0.2"),
            dict(REFERENCE, visibility="other"),
            dict(REFERENCE, visibility="hidden"),
        ]:
            doc["x-agent-attributes"] = attrs
            self.assertIsNone(project(doc, "OBJECT.md"))
        doc["x-agent-attributes"] = REFERENCE
        for status in ("draft", "deprecated", "other"):
            self.assertIsNone(project(dict(doc, status=status), "OBJECT.md"))
        self.assertIsNone(project({"x-agent-attributes": REFERENCE}, "AGENTS.md"))

    def test_public_allowlist_and_scalar_tag(self):
        stream = io.BytesIO(
            b"---\r\ntype: Novel\ntitle: on\ntags: a,b\nresource: example://hidden\n"
            b'x-extra: secret\nx-agent-attributes: {version: "0.1", visibility: reference}\n'
            b"---\nBody with private links"
        )
        doc = frontmatter(stream)
        self.assertEqual(stream.read(), b"Body with private links")
        self.assertEqual(
            project(doc, "x.md"),
            {"visibility": "reference", "title": "on", "path": "x.md", "tags": ["a,b"]},
        )
        self.assertEqual(doc["x-extra"], "secret")

    def test_empty_okf_fields_are_absent(self):
        for empty in [None, "", []]:
            doc = {
                "type": "Guide",
                "title": "Check",
                "status": empty,
                "tags": empty,
                "description": empty,
                "x-agent-attributes": REFERENCE,
            }
            self.assertEqual(
                project(doc, "guide.md"),
                {
                    "title": "Check",
                    "path": "guide.md",
                    "tags": [],
                    "visibility": "reference",
                },
            )
            self.assertIsNone(project(dict(doc, type=empty), "guide.md"))

    def test_shadow_never_falls_back_to_private_fields(self):
        with (LAB / "tenant/OBJECT.md").open("rb") as stream:
            doc = frontmatter(stream)
        for preview in [
            None,
            {},
            {"label": "x"},
            {"label": "x", "via": "a", "tags": [42]},
        ]:
            doc["x-agent-attributes"]["shadow"] = preview
            with self.assertRaises(ValueError):
                project(doc, "private.md")

    def test_dot_paths_reserved_files_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("log.md", "index.md", ".secret.md", ".git/visible.md"):
                file = root / name
                file.parent.mkdir(exist_ok=True)
                file.write_bytes((LAB / "gateway/OBJECT.md").read_bytes())
            (root / "link.md").symlink_to(LAB / "gateway/OBJECT.md")
            (root / "outside").symlink_to(LAB, target_is_directory=True)
            self.assertEqual(discover(root), [])
            with self.assertRaises(ValueError):
                discover(root / "outside")

    def test_cli_fails_without_exposing_partial_results_or_parser_details(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "good.md").write_bytes((LAB / "gateway/OBJECT.md").read_bytes())
            for block in (
                b"title: PRIVATE\ntitle: repeated\n---",
                b"title: [PRIVATE\n---",
                b"PRIVATE",
                b"x: " + b"a" * 65537 + b"\n---",
            ):
                (root / "PRIVATE.md").write_bytes(b"---\n" + block)
                result = subprocess.run(
                    [sys.executable, "-B", ROOT / "scripts/discover.py", root],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertEqual(
                    result.stderr,
                    "Discovery failed. Check the source bundle privately.\n",
                )
