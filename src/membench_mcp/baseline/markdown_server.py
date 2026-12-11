"""The floor: a ~60-line grep memory server speaking MCP over stdio.

Zero index, zero embeddings, zero WAL — a JSONL file and an AND-token grep
with a naive score. If a commercial memory server cannot clearly beat this
on membench recall, that is the result, not a bug in the baseline.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time

STORE = os.environ.get("MEMBENCH_BASELINE_STORE",
                       os.path.join(tempfile.gettempdir(), "membench-baseline.jsonl"))

TOOLS = [
    {
        "name": "add_memory",
        "description": "Add a memory document.",
        "inputSchema": {"type": "object", "properties": {"content": {"type": "string"}},
                        "required": ["content"]},
    },
    {
        "name": "search_memory",
        "description": "AND-token grep over stored documents, naive score, top 10.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}},
                        "required": ["query"]},
    },
]


def _tokens(text: str) -> list[str]:
    out, cur = [], []
    for ch in text.lower():
        if ch.isalnum():
            cur.append(ch)
        elif cur:
            out.append("".join(cur)); cur = []
    if cur:
        out.append("".join(cur))
    return out


def add_memory(args: dict) -> list[dict]:
    with open(STORE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"text": args["content"], "ts": time.time()}) + "\n")
    return [{"type": "text", "text": "ok"}]


def search_memory(args: dict) -> list[dict]:
    q = set(_tokens(args.get("query", "")))
    scored: list[tuple[int, float, str]] = []
    if os.path.exists(STORE) and q:
        with open(STORE, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                text = rec.get("text", "")
                toks = _tokens(text)
                overlap = len(q.intersection(toks))
                if overlap:
                    scored.append((overlap, rec.get("ts", 0.0), text))
        scored.sort(key=lambda x: (-x[0], -x[1]))
    hits = [{"text": t} for _, _, t in scored[:10]]
    return [{"type": "text", "text": json.dumps(hits)}]


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        rid, method = msg.get("id"), msg.get("method")
        if "method" not in msg:
            continue
        if method == "initialize":
            _reply(rid, {"protocolVersion": msg.get("params", {}).get("protocolVersion", "2025-06-18"),
                         "capabilities": {"tools": {}},
                         "serverInfo": {"name": "membench-baseline", "version": "0.1.0"}})
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            _reply(rid, {"tools": TOOLS})
        elif method == "tools/call":
            name = msg.get("params", {}).get("name")
            args = msg.get("params", {}).get("arguments", {})
            try:
                content = add_memory(args) if name == "add_memory" else search_memory(args)
                _reply(rid, {"content": content, "isError": False})
            except Exception as exc:  # noqa: BLE001
                _reply(rid, {"content": [{"type": "text", "text": str(exc)}], "isError": True})
        elif method == "ping":
            _reply(rid, {})
        elif rid is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid,
                                         "error": {"code": -32601, "message": "not found"}}) + "\n")
            sys.stdout.flush()


def _reply(rid, result: dict) -> None:
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid, "result": result}) + "\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
