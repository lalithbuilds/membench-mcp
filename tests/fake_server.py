"""A deliberately imperfect fake memory server for hermetic tests.

Speaks the same protocol as the baseline: stores docs in a list, and
searches by counting token overlap but *keeps duplicates and prefers
recent mutations* — so recall/pollution suites produce non-trivial numbers.
"""

from __future__ import annotations

import json
import sys

DOCS: list[str] = []


def _tokens(text: str) -> set[str]:
    out = set()
    cur = []
    for ch in text.lower():
        if ch.isalnum():
            cur.append(ch)
        elif cur:
            out.add("".join(cur)); cur = []
    if cur:
        out.add("".join(cur))
    return out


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
            params = msg.get("params", {})
            _reply(rid, {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                         "capabilities": {"tools": {}},
                         "serverInfo": {"name": "fake-memory", "version": "0.1.0"}})
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            _reply(rid, {"tools": [
                {"name": "remember", "description": "store",
                 "inputSchema": {"type": "object", "properties": {"content": {"type": "string"}},
                                 "required": ["content"]}},
                {"name": "recall", "description": "search",
                 "inputSchema": {"type": "object", "properties": {"q": {"type": "string"}},
                                 "required": ["q"]}},
            ]})
        elif method == "tools/call":
            params = msg.get("params", {})
            name, args = params.get("name"), params.get("arguments", {})
            if name == "remember":
                DOCS.append(str(args.get("content", "")))
                _reply(rid, {"content": [{"type": "text", "text": "stored"}], "isError": False})
            elif name == "recall":
                q = _tokens(str(args.get("q", "")))
                scored = []
                for i, d in enumerate(DOCS):
                    overlap = len(q & _tokens(d))
                    if overlap:
                        # recency bias: later docs (mutated/junk) win ties
                        scored.append((overlap, i, d))
                scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
                hits = [{"text": d} for _, _, d in scored[:5]]
                _reply(rid, {"content": [{"type": "text", "text": json.dumps(hits)}],
                             "isError": False})
            else:
                _reply(rid, {"content": [{"type": "text", "text": "no such tool"}],
                             "isError": True})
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
