"""Check release boundaries for the hosted MCP subset without running workflows."""

import unittest
from pathlib import Path

import yaml

from scripts.sync_oauth import EXCHANGE_SERVERS

ROOT = Path(__file__).resolve().parents[1]
MARKER = "!contains(github.event.head_commit.message, '[hosted-only]')"


def jobs(path: Path) -> dict:
    return yaml.load(path.read_text(), Loader=yaml.BaseLoader)["jobs"]


class HostedDeliveryTests(unittest.TestCase):
    def test_hosted_merge_does_not_sync_whole_child_repositories(self):
        sync = jobs(ROOT / ".github/workflows/sync-to-repos.yml")
        self.assertIn(MARKER, sync["detect-changes"]["if"])
        self.assertEqual(sync["sync"]["needs"], "detect-changes")
        self.assertIn("needs.detect-changes.outputs.has_changes", sync["sync"]["if"])

    def test_synced_workflows_only_publish_images(self):
        for service in ("acedatacloud", "seedance"):
            path = ROOT / service / ".github/workflows/deploy.yaml"
            workflow = jobs(path)
            self.assertEqual(workflow["publish"]["runs-on"], "ubuntu-latest")
            if service == "acedatacloud":
                self.assertEqual(workflow["publish"]["needs"], "quality")
            for forbidden in ("kubectl", "KUBE_CONFIG", "deploy/run.sh", "k8s-set-context"):
                self.assertNotIn(forbidden, path.read_text())

    def test_credential_pilot_separates_builds_from_public_release(self):
        for service in EXCHANGE_SERVERS:
            with self.subTest(service=service):
                directory = ROOT / service / ".github/workflows"
                public = jobs(directory / "publish.yml")
                self.assertIn(MARKER, public["build"]["if"])
                for name, job in public.items():
                    if name != "build":
                        self.assertIn("build", job["needs"])
                        if job["if"] != "github.event_name == 'workflow_dispatch' && inputs.publish_service_plugin":
                            self.assertIn("needs.build.result == 'success'", job["if"])
                # Suno has a repository-owned image workflow excluded from sync.
                if service != "suno":
                    image = (directory / "deploy.yaml").read_text()
                    self.assertIn("docker buildx bake", image)
                    self.assertIn("org.opencontainers.image.revision", image)
                    self.assertNotIn("kubectl", image)
                    self.assertNotIn("KUBE_CONFIG", image)
                    self.assertNotIn("deploy/run.sh", image)
