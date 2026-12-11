"""Replay Suno lookup responses through a standalone Copilot plugin and its pinned MCP.

Run with Python, the MCP Python SDK, and uvx on PATH. The pin and its dependencies
must be available to uvx. Every service request targets the loopback fixture server.
Pass --plugin to test an installed package or a historical checkout.
"""

import argparse
import asyncio
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
RESPONSES = {
    "missing": {},
    "missing-null": None,
    "preview": {
        "id": "preview",
        "finished_at": None,
        "response": {
            "success": True,
            "data": [{"audio_url": "https://example.invalid/preview"}],
        },
    },
    "preview-no-timestamp": {
        "id": "preview-no-timestamp",
        "response": {
            "success": True,
            "data": [{"id": "candidate", "audio_url": "preview.mp3"}],
        },
    },
    "early-negative": {
        "id": "early-negative",
        "response": {"success": False, "error": {"message": "work still in progress"}},
    },
    "failed": {
        "id": "failed",
        "finished_at": 1,
        "response": {"success": False, "error": "render failed"},
    },
    "finished": {
        "id": "finished",
        "finished_at": 1,
        "response": {
            "success": True,
            "data": [{"id": "clip", "audio_url": "https://example.invalid/final"}],
        },
    },
}


class LookupHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((self.path, body))
        if (
            self.path != "/suno/tasks"
            or body.get("action") != "retrieve"
            or body.get("id") not in RESPONSES
        ):
            self.send_error(400)
            return
        response = json.dumps(RESPONSES[body["id"]]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def matches_contract(task_id, data):
    if not isinstance(data, dict):
        return False
    if task_id in ("missing", "missing-null"):
        return (
            data.get("error") == "task_not_returned" and data.get("task_id") == task_id
        )
    if (
        data.get("id") != task_id
        or data.get("response") != RESPONSES[task_id]["response"]
    ):
        return False
    guidance = data.get("mcp_task_polling", {})
    pending = task_id in ("preview", "preview-no-timestamp", "early-negative")
    return (
        guidance.get("should_poll") is pending
        and guidance.get("terminal_state_reached") is (not pending)
        and guidance.get("is_complete") is (task_id == "finished")
        and guidance.get("is_failed") is (task_id == "failed")
    )


async def exercise(plugin, base_url):
    env = {
        k: os.environ[k]
        for k in (
            "PATH",
            "HOME",
            "UV_DEFAULT_INDEX",
            "UV_PYTHON",
            "UV_FIND_LINKS",
            "UV_OFFLINE",
            "UV_CACHE_DIR",
        )
        if k in os.environ
    }
    env.update(
        ACEDATACLOUD_SUNO_API_TOKEN="offline-fixture",
        ACEDATACLOUD_API_BASE_URL=base_url,
        NO_PROXY="127.0.0.1,localhost",
    )
    process = StdioServerParameters(
        command=sys.executable, args=[str(plugin / "scripts/mcp_bridge.py")], env=env
    )
    cases = {}
    async with (
        stdio_client(process) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        for task_id in RESPONSES:
            result = await session.call_tool("suno_get_task", {"task_id": task_id})
            cases[task_id] = not result.isError and matches_contract(
                task_id, json.loads(result.content[0].text)
            )
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plugin", type=Path, default=ROOT / "suno/github-copilot")
    plugin = parser.parse_args().plugin.resolve()
    with ThreadingHTTPServer(("127.0.0.1", 0), LookupHandler) as server:
        server.calls = []
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            cases = asyncio.run(
                asyncio.wait_for(
                    exercise(plugin, f"http://127.0.0.1:{server.server_port}"), 120
                )
            )
        finally:
            server.shutdown()
    calls_ok = server.calls == [
        ("/suno/tasks", {"id": task, "action": "retrieve"}) for task in RESPONSES
    ]
    print(json.dumps({"cases": cases, "only_original_lookups": calls_ok}, indent=2))
    return 0 if all(cases.values()) and calls_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
