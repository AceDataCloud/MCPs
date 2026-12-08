"""Smoke-test the offline reviewer workflows and their packaged examples."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CopilotWorkflowsTest(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("PIL"), "requires Pillow")
    def test_image_batch_dimensions_and_count(self):
        skill = ROOT / "seedream/github-copilot/skills/seedream-fixture-review"
        command = [sys.executable, skill / "scripts/check_image_batch.py", skill / "examples/tile.png"]
        report = subprocess.check_output([*command, "--count", "1", "--width", "64", "--height", "48"])
        self.assertEqual(json.loads(report)[0]["format"], "PNG")
        for count, width in (("1", "65"), ("2", "64")):
            with self.subTest(count=count, width=width):
                result = subprocess.run([*command, "--count", count, "--width", width, "--height", "48"],
                                        capture_output=True)
                self.assertEqual(result.returncode, 1)

    @unittest.skipUnless(shutil.which("ffprobe"), "requires ffprobe")
    def test_video_fixture_stream_contract(self):
        skill = ROOT / "veo/github-copilot/skills/veo-fixture-review"
        command = [sys.executable, skill / "scripts/check_playback.py", skill / "examples/player.mp4",
                   "--width", "160", "--height", "90"]
        report = json.loads(subprocess.check_output(command))
        self.assertEqual((report["codec_name"], report["pix_fmt"]), ("h264", "yuv420p"))
        result = subprocess.run([*command, "--codec", "vp9"], capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"expected vp9, got h264", result.stderr)

    def test_catalogs_and_standalone_transport_are_current(self):
        subprocess.run([sys.executable, ROOT / "scripts/sync_copilot_plugins.py", "--check"], check=True)

    def test_each_service_routes_copilot_changes_to_its_own_release(self):
        import yaml

        filters = {"github-copilot/**", ".github/plugin/marketplace.json",
                   ".github/workflows/github-copilot-plugin.yml"}
        for manifest in ROOT.glob("*/github-copilot/plugin.json"):
            service = manifest.parents[1]
            with self.subTest(service=service.name):
                workflows = service / ".github/workflows"
                release = yaml.safe_load((workflows / "github-copilot-plugin.yml").read_text())
                self.assertTrue(filters <= set(release[True]["push"]["paths"]))
                for generic in ("deploy.yaml", "publish.yml"):
                    workflow = yaml.safe_load((workflows / generic).read_text())
                    self.assertTrue(filters <= set(workflow[True]["push"]["paths-ignore"]))

    def test_shared_and_service_catalogs_match_the_released_manifests(self):
        catalogs = Path(".github/plugin/marketplace.json")
        shared = json.loads((ROOT / catalogs).read_text())
        self.assertEqual(shared["name"], "acedatacloud")
        names = [item["name"] for item in shared["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue({"google-search", "suno"}.issubset(names))
        for item in shared["plugins"]:
            with self.subTest(name=item["name"]):
                plugin = ROOT / item["source"]
                manifest = json.loads((plugin / "plugin.json").read_text())
                service = json.loads((plugin.parent / catalogs).read_text())
                self.assertEqual(service["plugins"], [{**item, "source": "./github-copilot"}])
                for field in ("name", "version", "description", "author", "homepage",
                              "repository", "license", "keywords"):
                    self.assertEqual(item[field], manifest[field])
                logo = manifest["extensions"]["com.github.copilot"]["logo"]
                self.assertTrue((plugin / logo).is_file())

    def test_direct_version_change(self):
        skill = ROOT / "serp/github-copilot/skills/public-docs-evidence"
        command = [sys.executable, skill / "scripts/lockfile_changes.py"]
        before = skill / "examples/before.json"
        after = skill / "examples/after.json"
        changes = json.loads(subprocess.check_output([*command, before, after]))
        self.assertEqual(changes, [{"package": "glob", "before": "8.1.0", "after": "9.0.0"}])
        self.assertEqual(json.loads(subprocess.check_output([*command, before, before])), [])

    def test_wav_contract_and_incomplete_data(self):
        skill = ROOT / "suno/github-copilot/skills/suno-music"
        command = [sys.executable, skill / "scripts/check_wav.py"]
        cue = skill / "examples/player-cue.wav"
        result = json.loads(subprocess.check_output([*command, cue, "--channels", "1"]))
        self.assertEqual(result, {"channels": 1, "sample_rate": 8000, "frames": 800, "duration_ms": 100})
        wrong = subprocess.run([*command, cue, "--channels", "2"], capture_output=True)
        self.assertEqual(wrong.returncode, 1)
        self.assertIn(b"expected 2", wrong.stderr)
        with tempfile.TemporaryDirectory() as temp:
            cut = Path(temp) / "truncated.wav"
            cut.write_bytes(cue.read_bytes()[:-12])
            broken = subprocess.run([*command, cut], capture_output=True)
            self.assertEqual(broken.returncode, 1)
            self.assertIn(b"truncated", broken.stderr)
