"""Replay two Suno task sequences against a consumer's raw-JSON wait command."""

import argparse
import json
import math
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import uuid4


def receipts(task_id, failure):
    track = {"id": str(uuid4()), "audio_url": "https://example.invalid/preview.mp3"}
    preview = {"id": task_id, "response": {"success": True, "data": [track]}}
    if failure:
        preview["finished_at"] = None
        outcome = {
            "success": False,
            "error": {"code": "render_failed", "message": "render stopped"},
        }
    else:
        final_track = {**track, "audio_url": "https://example.invalid/master.mp3"}
        outcome = {"success": True, "data": [final_track]}
    return [preview, {"id": task_id, "finished_at": 1714200010.5, "response": outcome}]


class Lookup(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        server = self.server
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except (ValueError, UnicodeError):
            body = None
        if self.path != "/suno/tasks" or body != {"action": "retrieve", "id": server.task_id}:
            server.errors.append(
                "Unexpected request. Use POST /suno/tasks to retrieve the original ID."
            )
            self.send_error(400)
            return
        index = server.lookups
        server.lookups += 1
        if index >= len(server.records):
            server.errors.append("The consumer kept polling after the terminal response.")
            self.send_error(409)
            return
        data = json.dumps(server.records[index]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_error(self, code, *args):
        if code == 501:  # BaseHTTPRequestHandler routes unsupported methods here.
            self.server.errors.append(f"Unexpected HTTP method {self.command}.")
        super().send_error(code, *args)


def replay(command, failure, timeout):
    task_id = str(uuid4())
    records = receipts(task_id, failure)
    with ThreadingHTTPServer(("127.0.0.1", 0), Lookup) as server:
        server.task_id, server.records = task_id, records
        server.lookups, server.errors = 0, []
        thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        env = {
            **os.environ,
            "ACEDATACLOUD_API_BASE_URL": f"http://127.0.0.1:{server.server_port}",
            "ACEDATACLOUD_API_TOKEN": "local-replay",
            "ACEDATACLOUD_SUNO_API_TOKEN": "local-replay",
            "PYTHON_DOTENV_DISABLED": "1",
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
        }
        args = [part.replace("{task_id}", task_id) for part in command]
        try:
            proc = subprocess.run(args, env=env, capture_output=True, timeout=timeout)
        except OSError as error:
            server.errors.append(f"Could not launch consumer: {error}")
        except subprocess.TimeoutExpired:
            server.errors.append(f"Consumer did not exit within {timeout:g} seconds.")
        else:
            if (proc.returncode != 0) != failure or proc.returncode < 0:
                server.errors.append(f"Unexpected consumer exit code {proc.returncode}.")
            try:
                result = json.loads(proc.stdout)
            except (ValueError, UnicodeError):
                server.errors.append("Expected one raw JSON task on stdout.")
            else:
                if result == records[0]:
                    server.errors.append("The consumer returned the preview as its final result.")
                elif result != records[-1]:
                    server.errors.append("The consumer did not preserve the terminal JSON record.")
            if failure and b"render stopped" not in b" ".join(proc.stderr.split()):
                server.errors.append("The terminal error message was missing from stderr.")
        finally:
            server.shutdown()
            thread.join()
    if server.lookups != len(records):
        server.errors.append(f"Expected two lookups of the original ID, observed {server.lookups}.")
    return {"lookups": server.lookups, "errors": server.errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--timeout", type=float, default=30, help="Time limit per sequence in seconds"
    )
    parser.add_argument(
        "command", nargs=argparse.REMAINDER, help="-- COMMAND with a {task_id} argument"
    )
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if (
        not command
        or not any("{task_id}" in part for part in command)
        or not 0 < args.timeout < math.inf
    ):
        parser.error("Supply a positive timeout and a wait command containing {task_id}.")
    reports = {
        name: replay(command, fail, args.timeout)
        for name, fail in (("preview_then_success", False), ("preview_then_failure", True))
    }
    print(json.dumps(reports, indent=2))
    return int(any(report["errors"] for report in reports.values()))


if __name__ == "__main__":
    sys.exit(main())
