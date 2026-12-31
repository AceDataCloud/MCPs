"""Exercise the hosted image receipt step with local Buildx fixtures."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml


@unittest.skipUnless(
    shutil.which("jq") and shutil.which("bash"), "requires Bash and jq"
)
class ImageRecordTests(unittest.TestCase):
    def test_image_producers(self):
        root = Path(__file__).resolve().parents[1]
        producers = json.loads((root / "scripts/image-producers.json").read_text())
        mappings = yaml.safe_load((root / "sync.yaml").read_text())["mappings"]
        sources = {item["repo"]: name for name, item in mappings.items()}
        self.assertEqual(len(producers), len(set(producers)))
        self.assertTrue(
            {
                "AceDataCloud/ShortURLMCP",
                "AceDataCloud/FluxMCP",
                "AceDataCloud/AceDataCloudMCP",
                "AceDataCloud/SeedanceMCP",
            } <= set(producers)
        )
        for repo in producers:
            with self.subTest(repo=repo):
                directory = sources[repo]
                compose = yaml.safe_load(
                    (root / directory / "docker-compose.yaml").read_text()
                )
                targets = [
                    name
                    for name, item in compose["services"].items()
                    if item.get("image", "").startswith("ghcr.io/acedatacloud/mcp-")
                ]
                self.assertEqual(len(targets), 1)
                self.check_receipt(directory, repo, 123456, targets[0])

    def check_receipt(self, service, repo, repo_id, target):
        image = "ghcr.io/acedatacloud/" + target
        workflow = (
            Path(__file__).resolve().parents[1]
            / service
            / ".github/workflows/deploy.yaml"
        )
        text = workflow.read_text()
        config = yaml.load(text, Loader=yaml.BaseLoader)
        self.assertIn(
            "github.repository == '" + repo + "'", config["jobs"]["publish"]["if"]
        )
        self.assertNotIn("KUBE_CONFIG", text)
        self.assertNotIn(
            ".github/workflows/deploy.yaml",
            config["on"]["push"].get("paths-ignore", []),
        )
        self.assertIn("--metadata-file", text)
        self.assertIn(target + ".platform=linux/amd64", text)
        steps = config["jobs"]["publish"]["steps"]
        command = next(
            step["run"]
            for step in steps
            if step.get("name") == "Record the published Linux image"
        )
        upload = steps[-1]["with"]
        self.assertEqual(
            upload["name"], "release-" + target + "-${{ github.run_attempt }}"
        )
        self.assertEqual(upload["if-no-files-found"], "error")
        sha = "a" * 40
        index, digest = ("sha256:" + char * 64 for char in "bc")
        child = {"platform": {"os": "linux", "architecture": "amd64"}, "digest": digest}
        other = {
            "platform": {"os": "unknown", "architecture": "unknown"},
            "digest": index,
        }
        for revision, manifests, ok in [
            (sha, [other, child], True),
            ("bad", [child], False),
            (sha, [child, child], False),
            (sha, [other], False),
            (sha, [{**child, "digest": "latest"}], False),
        ]:
            with (
                self.subTest(revision=revision, manifests=manifests),
                tempfile.TemporaryDirectory() as tmp,
            ):
                root = Path(tmp)
                (root / "bake.json").write_text(
                    json.dumps({target: {"containerimage.digest": index}})
                )
                (root / "fixture.json").write_text(
                    json.dumps(
                        {
                            "annotations": {
                                "org.opencontainers.image.revision": revision
                            },
                            "manifests": manifests,
                        }
                    )
                )
                stub = root / "docker"
                stub.write_text(
                    '#!/bin/sh\nset -e\ntest "$*" = "buildx imagetools inspect --raw $EXPECTED_IMAGE@$INDEX"\n'
                    'cat "$RUNNER_TEMP/fixture.json"\n'
                )
                stub.chmod(0o700)
                env = dict(
                    PATH=tmp + os.pathsep + os.environ["PATH"],
                    INDEX=index,
                    RUNNER_TEMP=tmp,
                    GITHUB_REPOSITORY=repo,
                    EXPECTED_IMAGE=image,
                    GITHUB_REPOSITORY_ID=str(repo_id),
                    GITHUB_SHA=sha,
                    GITHUB_RUN_ID="12345",
                    GITHUB_RUN_ATTEMPT="2",
                    BUILD_NUMBER="20260101.12-2",
                )
                run = subprocess.run(
                    ["bash", "-e", "-c", command],
                    env=env,
                    cwd=root,
                    capture_output=True,
                )
                self.assertEqual(run.returncode == 0, ok, run.stderr)
                file = root / "release.json"
                self.assertEqual(file.exists(), ok)
                if ok:
                    self.assertEqual(
                        json.loads(file.read_text()),
                        {
                            "repo": repo,
                            "repo_id": repo_id,
                            "source": sha,
                            "workflow": ".github/workflows/deploy.yaml",
                            "run": 12345,
                            "attempt": 2,
                            "image": image,
                            "tag": "20260101.12-2",
                            "digest": digest,
                        },
                    )
