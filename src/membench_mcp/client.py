"""Zero-dependency MCP stdio client: JSON-RPC over newline-delimited stdin/stdout.

Speaks just enough of the Model Context Protocol to drive a black-box
memory server: initialize handshake, tools/list (with cursor pagination),
tools/call. Server-initiated requests are answered with method-not-found
(except ping) so no server can deadlock the harness.
"""

from __future__ import annotations

import json
import os
import queue
import subprocess
import threading
from typing import Any

PROTOCOL_VERSION = "2025-06-18"
CLIENT_INFO = {"name": "membench-mcp", "version": "0.1.0"}


class McpError(RuntimeError):
    pass


class McpClient:
    """One McpClient = one server process = one isolated memory instance."""

    def __init__(self, command: list[str], env: dict[str, str] | None = None,
                 cwd: str | None = None, timeout: float = 30.0,
                 stderr_path: str | None = None):
        if not command:
            raise McpError("subject descriptor needs a non-empty command")
        self._timeout = timeout
        full_env = {**os.environ, **(env or {})}
        stderr = open(stderr_path, "wb") if stderr_path else subprocess.DEVNULL
        self._proc = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=stderr, cwd=cwd, env=full_env, text=True, bufsize=1,
        )
        if stderr_path:
            self._stderr_fh = stderr
        self._lines: queue.Queue[str | None] = queue.Queue()
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()
        self._next_id = 0
        self._tools: dict[str, dict] = {}
        self.initialize()

    # -- plumbing ---------------------------------------------------------

    def _read_loop(self) -> None:
        assert self._proc.stdout is not None
        for line in self._proc.stdout:
            self._lines.put(line)
        self._lines.put(None)

    def _send(self, payload: dict) -> None:
        assert self._proc.stdin is not None
        try:
            self._proc.stdin.write(json.dumps(payload) + "\n")
            self._proc.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise McpError(f"server stdin closed: {exc}") from exc

    def _recv(self, want_id: int) -> dict:
        while True:
            try:
                line = self._lines.get(timeout=self._timeout)
            except queue.Empty as exc:
                raise McpError(f"timeout after {self._timeout}s waiting for id={want_id}") from exc
            if line is None:
                raise McpError("server process exited before replying")
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue  # not JSON-RPC; tolerate chatty servers
            if not isinstance(msg, dict):
                continue
            rid = msg.get("id")
            if rid == want_id and ("result" in msg or "error" in msg):
                if "error" in msg:
                    err = msg["error"]
                    raise McpError(f"rpc error {err.get('code')}: {err.get('message')}")
                return msg["result"]
            if rid is not None and "method" in msg:
                self._answer_server_request(msg)
            # notifications (no id) are dropped

    def _answer_server_request(self, msg: dict) -> None:
        rid, method = msg["id"], msg.get("method")
        if method == "ping":
            self._send({"jsonrpc": "2.0", "id": rid, "result": {}})
        else:
            self._send({"jsonrpc": "2.0", "id": rid,
                        "error": {"code": -32601, "message": "method not found"}})

    def request(self, method: str, params: dict | None = None) -> Any:
        self._next_id += 1
        rid = self._next_id
        payload: dict = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            payload["params"] = params
        self._send(payload)
        return self._recv(rid)

    def notify(self, method: str, params: dict | None = None) -> None:
        payload: dict = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        self._send(payload)

    # -- MCP surface --------------------------------------------------------

    def initialize(self) -> dict:
        result = self.request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": CLIENT_INFO,
        })
        self.notify("notifications/initialized")
        return result

    def list_tools(self) -> list[dict]:
        tools, cursor = [], None
        while True:
            params = {"cursor": cursor} if cursor else {}
            page = self.request("tools/list", params)
            tools.extend(page.get("tools", []))
            cursor = page.get("nextCursor")
            if not cursor:
                return tools

    def tool_names(self) -> list[str]:
        if not self._tools:
            self._tools = {t.get("name", ""): t for t in self.list_tools()}
        return sorted(self._tools)

    def call(self, tool: str, arguments: dict | None = None) -> Any:
        """Call a tool; returns structuredContent, else parsed text, else raw text."""
        result = self.request("tools/call", {"name": tool, "arguments": arguments or {}})
        if result.get("isError"):
            texts = [c.get("text", "") for c in result.get("content", []) if isinstance(c, dict)]
            raise McpError(f"tool {tool} errored: {' '.join(texts)[:300]}")
        if "structuredContent" in result:
            return result["structuredContent"]
        for block in result.get("content", []):
            if isinstance(block, dict) and block.get("type") == "text":
                text = block.get("text", "")
                try:
                    return json.loads(text)
                except (json.JSONDecodeError, TypeError):
                    return text
        return None

    def close(self) -> None:
        for stream in (self._proc.stdin, self._proc.stdout):
            try:
                if stream:
                    stream.close()
            except OSError:
                pass
        if self._proc.poll() is None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5)
        if hasattr(self, "_stderr_fh"):
            self._stderr_fh.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
