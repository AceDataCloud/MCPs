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
    def test_record_matches_only_the_expected_amd64_build(self):
        workflow = (
            Path(__file__).resolve().parents[1]
            / "shorturl/.github/workflows/deploy.yaml"
        )
        steps = yaml.safe_load(workflow.read_text())["jobs"]["publish"]["steps"]
        command = next(
            step["run"]
            for step in steps
            if step.get("name") == "Record the published Linux image"
        )
        upload = steps[-1]["with"]
        self.assertEqual(
            upload["name"], "release-mcp-shorturl-${{ github.run_attempt }}"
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
                    json.dumps({"mcp-shorturl": {"containerimage.digest": index}})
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
                    '#!/bin/sh\nset -e\ntest "$*" = "buildx imagetools inspect --raw ghcr.io/acedatacloud/mcp-shorturl@$INDEX"\n'
                    'cat "$RUNNER_TEMP/fixture.json"\n'
                )
                stub.chmod(0o700)
                env = dict(
                    PATH=tmp + os.pathsep + os.environ["PATH"],
                    INDEX=index,
                    RUNNER_TEMP=tmp,
                    GITHUB_REPOSITORY="AceDataCloud/ShortURLMCP",
                    GITHUB_REPOSITORY_ID="1176260312",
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
                            "repo": "AceDataCloud/ShortURLMCP",
                            "repo_id": 1176260312,
                            "source": sha,
                            "workflow": ".github/workflows/deploy.yaml",
                            "run": 12345,
                            "attempt": 2,
                            "image": "ghcr.io/acedatacloud/mcp-shorturl",
                            "tag": "20260101.12-2",
                            "digest": digest,
                        },
                    )
