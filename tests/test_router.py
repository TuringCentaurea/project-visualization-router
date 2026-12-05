import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("router", ROOT / "scripts" / "router.py")
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)


class RouterTests(unittest.TestCase):
    def setUp(self):
        self.catalog = router.load_catalog()
        self.core = next(e for e in self.catalog["skills"] if e["id"] == "layered-project-explainer")

    def test_capability_filter_is_intersection(self):
        matches = router.find(self.catalog, capabilities=["3d", "interaction"])
        self.assertEqual([e["id"] for e in matches], ["threejs-interaction"])
        self.assertEqual(router.find(self.catalog, capabilities=["unrelated-capability"]), [])

    def test_cli_emits_utf8_json_under_legacy_stdout_encoding(self):
        for encoding in ("ascii", "cp1252"):
            with self.subTest(encoding=encoding):
                env = dict(os.environ, PYTHONIOENCODING=encoding, PYTHONUTF8="0")
                result = subprocess.run([sys.executable, str(ROOT / "scripts" / "router.py"), "find", "--capability", "data-lineage"], env=env, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                payload = json.loads(result.stdout.decode("utf-8"))
                self.assertEqual(payload["skills"][0]["id"], "project-evidence-tracer")
                self.assertIn("真实证据", payload["skills"][0]["description"])

    def test_dependencies_are_ordered_and_deduplicated(self):
        result = router.ordered(self.catalog, ["threejs-interaction", "threejs-animation"])
        self.assertEqual([e["id"] for e in result], ["threejs-fundamentals", "threejs-interaction", "threejs-animation"])

    def test_plan_never_creates_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "not-created"
            result = router.plan(self.catalog, [self.core["id"]], dest)
            self.assertEqual(result["skills"][0]["status"], "missing")
            self.assertFalse(dest.exists())

    def test_bundled_install_reuse_and_change_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            installed = router.install_one(self.core, dest)
            self.assertEqual(installed["status"], "ready")
            self.assertEqual(router.install_one(self.core, dest)["action"], "reused")
            entrypoint = Path(installed["entrypoint"])
            entrypoint.write_text("user customization", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "conflict"):
                router.install_one(self.core, dest)
            self.assertEqual(entrypoint.read_text(), "user customization")

    def test_existing_unmanaged_skill_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            folder = dest / self.core["id"]
            folder.mkdir()
            (folder / "SKILL.md").write_text("existing local skill", encoding="utf-8")
            result = router.install_one(self.core, dest)
            self.assertEqual(result["status"], "present-unmanaged")
            self.assertEqual((folder / "SKILL.md").read_text(), "existing local skill")
            self.assertFalse((folder / router.RECORD).exists())

    def test_partial_existing_directory_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            folder = dest / self.core["id"]
            folder.mkdir()
            (folder / "notes.txt").write_text("keep")
            with self.assertRaisesRegex(ValueError, "incomplete"):
                router.install_one(self.core, dest)
            self.assertEqual((folder / "notes.txt").read_text(), "keep")

    def test_unknown_id_and_cycle_fail(self):
        with self.assertRaisesRegex(ValueError, "Unknown skill"):
            router.ordered(self.catalog, ["not-a-skill"])
        data = copy.deepcopy(self.catalog)
        data["skills"][0]["depends_on"] = [data["skills"][0]["id"]]
        with self.assertRaisesRegex(ValueError, "cycle"):
            router.ordered(data, [data["skills"][0]["id"]])

    def test_unpinned_source_rejected(self):
        data = copy.deepcopy(self.catalog)
        item = next(e for e in data["skills"] if e["source"]["type"] == "github")
        item["source"]["ref"] = "main"
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "catalog.json").write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "commit SHA"):
                router.load_catalog(Path(tmp))

    def test_unsafe_paths_rejected(self):
        for path in ("../outside", "/absolute", "C:/outside", "a/../../b", "a\\b"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                router.relative(path)

    def test_failed_download_leaves_no_installed_or_staging_folder(self):
        item = next(e for e in self.catalog["skills"] if e["source"]["type"] == "github")
        with tempfile.TemporaryDirectory() as tmp, patch.object(router, "download_github", side_effect=OSError("offline")):
            with self.assertRaisesRegex(OSError, "offline"):
                router.install_one(item, Path(tmp))
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_remote_subtree_and_license_are_selected_and_hash_checked(self):
        source = {"repo": "example/skills", "ref": "1" * 40, "subdir": "skills/demo"}
        content = {"skills/demo/SKILL.md": b"skill instructions", "LICENSE": b"license", "unrelated.txt": b"omit"}
        tree = {"tree": [{"path": name, "type": "blob", "mode": "100644", "size": len(payload), "sha": hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()} for name, payload in content.items()]}

        def fetch(url):
            if "api.github.com" in url:
                return json.dumps(tree).encode()
            return content[url.split("/" + source["ref"] + "/", 1)[1]]

        with tempfile.TemporaryDirectory() as tmp, patch.object(router, "request_bytes", side_effect=fetch):
            router.download_github(source, Path(tmp))
            self.assertEqual({p.name for p in Path(tmp).iterdir()}, {"SKILL.md", "LICENSE"})
        tree["tree"][0]["sha"] = "0" * 40
        with tempfile.TemporaryDirectory() as tmp, patch.object(router, "request_bytes", side_effect=fetch):
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                router.download_github(source, Path(tmp))


if __name__ == "__main__":
    unittest.main()
