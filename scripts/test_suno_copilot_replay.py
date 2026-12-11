"""Check the recovery replay through its public command line."""

import json
import os
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "suno/github-copilot/skills/suno-music/scripts/replay_wait.py"
)
CONSUMER = """
import json, os, sys, urllib.request
mode, task_id = sys.argv[1:]
url = os.environ["ACEDATACLOUD_API_BASE_URL"] + "/suno/tasks"
body = json.dumps({"action": "retrieve", "id": task_id}).encode()
while True:
    with urllib.request.urlopen(url, data=body) as response:
        receipt = json.load(response)
    if mode in ("status", "broken-display"):
        label = "processing" if receipt.get("finished_at") is None else "failed"
        print("completed" if mode == "broken-display" else label)
        sys.exit(0)
    if mode == "early" or receipt.get("finished_at") is not None:
        break
print(json.dumps(receipt))
if receipt["response"]["success"] is False:
    print(receipt["response"]["error"]["message"], file=sys.stderr)
    sys.exit(1)
"""


class SunoReplayTest(unittest.TestCase):
    def run_consumer(self, *args):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--", sys.executable, *args],
            capture_output=True,
            timeout=8,
        )
        return result.returncode, json.loads(result.stdout)

    def test_waits_for_terminal_record_in_both_sequences(self):
        code, reports = self.run_consumer("-c", CONSUMER, "wait", "{task_id}")
        self.assertEqual(code, 0)
        self.assertEqual(set(reports), {"preview_then_success", "preview_then_failure"})
        for report in reports.values():
            self.assertEqual(report, {"lookups": 2, "errors": []})

    def test_consumer_runs_in_plain_output_mode_even_in_a_colored_terminal(self):
        consumer = (
            "import os\n"
            "assert 'FORCE_COLOR' not in os.environ and 'CLICOLOR_FORCE' not in os.environ\n"
            "assert os.environ['TERM'] == 'dumb' and os.environ['NO_COLOR']\n"
            "assert int(os.environ['COLUMNS']) >= 120\n" + CONSUMER
        )
        with patch.dict(
            os.environ, {"FORCE_COLOR": "1", "CLICOLOR_FORCE": "1", "COLUMNS": "20"}
        ):
            code, reports = self.run_consumer("-c", consumer, "wait", "{task_id}")
        self.assertEqual(code, 0)
        self.assertTrue(all(not report["errors"] for report in reports.values()))

    def test_waiter_can_pass_while_status_display_is_wrong(self):
        for mode, expected_code in (("broken-display", 1), ("status", 0)):
            with self.subTest(mode=mode):
                status = shlex.join([sys.executable, "-c", CONSUMER, mode, "{task_id}"])
                result = subprocess.run(
                    [
                        sys.executable,
                        SCRIPT,
                        "--status-command",
                        status,
                        "--",
                        sys.executable,
                        "-c",
                        CONSUMER,
                        "wait",
                        "{task_id}",
                    ],
                    capture_output=True,
                    timeout=10,
                )
                self.assertEqual(result.returncode, expected_code)
                reports = json.loads(result.stdout)
                for name in ("preview_then_success", "preview_then_failure"):
                    self.assertEqual(reports[name], {"lookups": 2, "errors": []})
                for name in ("status_pending", "status_failed"):
                    self.assertEqual(reports[name]["lookups"], 1)
                    self.assertEqual(bool(reports[name]["errors"]), bool(expected_code))

    def test_one_lookup_cannot_pass_either_sequence(self):
        code, reports = self.run_consumer("-c", CONSUMER, "early", "{task_id}")
        self.assertEqual(code, 1)
        for report in reports.values():
            self.assertEqual(report["lookups"], 1)
            self.assertIn("returned the preview", " ".join(report["errors"]))

    def test_unrelated_error_does_not_count_as_a_failed_render(self):
        code, reports = self.run_consumer("-c", "raise SystemExit(2)", "{task_id}")
        self.assertEqual(code, 1)
        self.assertEqual(reports["preview_then_failure"]["lookups"], 0)
        self.assertIn(
            "missing from stderr", " ".join(reports["preview_then_failure"]["errors"])
        )


class SunoAudioReceiptTest(unittest.TestCase):
    def resolve(self, receipt, track_id=None):
        cmd = [
            sys.executable,
            SCRIPT.with_name("resolve_audio.py"),
            "--task-id",
            "original",
        ]
        if track_id:
            cmd += ["--track-id", track_id]
        result = subprocess.run(
            cmd, input=json.dumps(receipt), text=True, capture_output=True
        )
        return result.returncode, json.loads(result.stdout)

    def test_chooses_requested_track_and_withholds_partial_audio(self):
        tracks = [
            {"id": name, "audio_url": f"https://example.invalid/{name}"}
            for name in ("a", "b")
        ]
        receipt = {"id": "original", "response": {"success": True, "data": tracks}}
        for pending in (receipt, {**receipt, "finished_at": None}):
            self.assertEqual(
                self.resolve(pending, "b"),
                (3, {"task_id": "original", "status": "pending"}),
            )
        completed = {**receipt, "finished_at": 2.5}
        code, result = self.resolve(completed)
        self.assertEqual(
            (code, result["status"], result["track_ids"]),
            (1, "choose_track", ["a", "b"]),
        )
        code, result = self.resolve(completed, "b")
        self.assertEqual(
            (code, result["track_id"], result["audio_url"]),
            (0, "b", tracks[1]["audio_url"]),
        )
        self.assertEqual(self.resolve(completed, "c")[1]["status"], "unknown_track")
        self.assertEqual(
            self.resolve({**completed, "id": "different"}, "b")[1]["status"],
            "unmatched_task",
        )

    def test_invalid_completion_timestamp_never_releases_audio(self):
        track = {"id": "a", "audio_url": "https://example.invalid/preview"}
        for timestamp in (False, True, "", "later", [], {}, float("inf")):
            with self.subTest(timestamp=timestamp):
                receipt = {
                    "id": "original",
                    "finished_at": timestamp,
                    "response": {"success": True, "data": [track]},
                }
                self.assertEqual(
                    self.resolve(receipt),
                    (1, {"task_id": "original", "status": "invalid_record"}),
                )

    def test_failed_or_absent_audio_cannot_return_a_delivery_url(self):
        error = {"code": "render_failed", "message": "original failure"}
        task = {
            "id": "original",
            "finished_at": 3,
            "response": {"success": False, "error": error},
        }
        self.assertEqual(
            self.resolve(task),
            (1, {"task_id": "original", "status": "failed", "error": error}),
        )
        for data in (
            [],
            [{"id": "a", "video_url": "https://example.invalid/a.mp4"}],
            [{"id": "a", "audio_url": "invalid"}],
            [{"id": "a"}, {"id": "a"}],
        ):
            receipt = {**task, "response": {"success": True, "data": data}}
            code, result = self.resolve(receipt)
            self.assertEqual(code, 1)
            self.assertNotIn("audio_url", result)
