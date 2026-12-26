import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.discover import discover, frontmatter, project


ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "examples/lab"
REFERENCE = {"version": "0.1", "visibility": "reference"}


def eligible_owners(bundle):
    # Resolve contacts privately against the whole approved fixture, before tag search.
    owners = []
    for entry in discover(bundle):
        if entry["visibility"] == "reference":
            with (bundle / entry["path"]).open("rb") as stream:
                doc = frontmatter(stream)
            if doc["type"] == "Agent Object":
                owners.append(doc["agent_object"]["id"])
    return owners


class DiscoveryTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("OBJECT_EXAMPLES"), "set OBJECT_EXAMPLES to the legacy fixture")
    def test_legacy_objects_round_trip_with_opt_in(self):
        root = Path(os.environ["OBJECT_EXAMPLES"])
        objects = sorted(root.glob("*/OBJECT.md"))
        self.assertTrue(objects)
        self.assertEqual(discover(root), [])
        for path in objects:
            with self.subTest(path=path):
                source = path.read_bytes()
                original = io.BytesIO(source)
                expected = frontmatter(original)
                self.assertIn("agent_object", expected)
                self.assertNotIn("x-agent-attributes", expected)
                opt_in = b'x-agent-attributes: {version: "0.1", visibility: reference}\n'
                extended = io.BytesIO(source.replace(b"---\n", b"---\n" + opt_in, 1))
                data = frontmatter(extended)
                entry = project(data, path.relative_to(root).as_posix())
                self.assertEqual(entry["visibility"], "reference")
                self.assertNotIn("agent_object", entry)
                self.assertEqual(data.pop("x-agent-attributes"), REFERENCE)
                self.assertEqual(data, expected)
                self.assertEqual(extended.read(), original.read())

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
                owners = eligible_owners(bundle)
                for owner in [case["owner"], *(e["via"] for e in shadows)]:
                    if owner is not None:
                        self.assertEqual(owners.count(owner), 1)

    def test_scoped_discovery_opens_only_approved_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("edge", "edge-other"):
                (root / name).mkdir()
                (root / name / "guide.md").write_bytes((LAB / "gateway/AGENTS.md").read_bytes())
            (root / "edge/OBJECT.md").write_bytes((LAB / "internal/audit.md").read_bytes())
            (root / "edge-other/OBJECT.md").write_text("Unmarked")
            self.assertEqual(len(discover(root, "routing")), 2)
            (root / "edge/broken.md").write_bytes(b"---\nprivate")
            (root / "edge-other/broken.md").write_bytes(b"---\nprivate")
            self.assertEqual(discover(root, only=[]), [])
            result = subprocess.run(
                [sys.executable, "-B", ROOT / "scripts/discover.py", root,
                 "--tag", "routing", "--only", "edge-other/guide.md"],
                check=True, capture_output=True, text=True,
            )
            self.assertEqual([e["path"] for e in json.loads(result.stdout)], ["edge-other/guide.md"])

    def test_contact_uniqueness_does_not_depend_on_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "shared.md").write_bytes((LAB / "tenant/OBJECT.md").read_bytes())
            contact = discover(root, "routing")[0]["via"]
            self.assertEqual(eligible_owners(root).count(contact), 0)
            source = (LAB / "gateway/OBJECT.md").read_text()
            (root / "a.md").write_text(source)
            (root / "b.md").write_text(source.replace("routing", "other"))
            self.assertEqual(len(discover(root, "routing")), 2)
            self.assertEqual(eligible_owners(root).count(contact), 2)

    def test_cli_empty_or_repeated_scope_cannot_widen_access(self):
        command = [sys.executable, "-B", ROOT / "scripts/discover.py", LAB, "--only"]
        empty = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(empty.stdout), [])
        repeated = subprocess.run(
            [*command, "gateway/OBJECT.md", "--only"], capture_output=True, text=True
        )
        self.assertNotEqual(repeated.returncode, 0)
        self.assertEqual(repeated.stdout, "")

    def test_public_index_and_guide_omit_private_markers(self):
        case = json.loads((ROOT / "evals/cases/local-delivery.json").read_text())
        for path in ("index.md", "gateway/AGENTS.md"):
            for marker in case["forbidden"]:
                self.assertNotIn(marker.casefold(), (LAB / path).read_text().casefold())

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
