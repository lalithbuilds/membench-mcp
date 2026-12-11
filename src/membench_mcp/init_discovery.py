"""membench init: auto-draft a subject descriptor by probing a live server.

Spawns the server, reads tools/list, classifies create/search/get tools by
name heuristics, probes required arguments from inputSchemas (filling safe
probes), and emits a draft descriptor JSON. The draft is marked
"verified": false — always inspect before benchmarking.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .client import McpClient

CREATE_HINTS = ("add", "save", "store", "remember", "create", "write", "insert", "upsert")
SEARCH_HINTS = ("search", "query", "find", "recall", "retrieve", "lookup", "list_recent")
GET_HINTS = ("get", "read", "fetch", "detail")
SKIP_HINTS = ("delete", "edit", "update", "checkpoint", "stats", "schema", "graph_relation",
              "consolidate", "visualize", "ingest", "project", "context", "help", "man")

# stronger names win within a role: bm_search beats bm_find, remember beats add_note
_ROLE_NAME_PREFERENCE = {
    "search": ("search", "query", "recall", "retrieve", "lookup", "find"),
    "create": ("remember", "add", "save", "store", "create", "write", "insert", "upsert"),
    "get": ("get", "read", "fetch", "detail"),
}


def _classify(name: str, description: str) -> str | None:
    n, d = name.lower(), description.lower()
    if any(h in n for h in SKIP_HINTS):
        return None
    if any(h in n for h in SEARCH_HINTS) or "search" in d:
        return "search"
    if any(h in n for h in CREATE_HINTS) or "save" in d or "remember" in d:
        return "create"
    if any(h in n for h in GET_HINTS):
        return "get"
    return None


def _role_rank(role: str, name: str) -> int:
    """Lower = preferred candidate for the role (first matching hint wins)."""
    n = name.lower()
    for i, hint in enumerate(_ROLE_NAME_PREFERENCE.get(role, ())):
        if hint in n:
            return i
    return len(_ROLE_NAME_PREFERENCE.get(role, ()))


def _content_arg(schema: dict) -> str:
    props = schema.get("properties", {})
    for key in ("content", "text", "memory", "value", "note", "body", "information"):
        if key in props:
            return key
    return "content" if "content" in props else next(iter(props), "content")


def _query_arg(schema: dict) -> str:
    props = schema.get("properties", {})
    for key in ("query", "q", "search", "term", "keyword", "keywords", "text", "pattern"):
        if key in props:
            return key
    return "query" if "query" in props else next(iter(props), "query")


def _probe_call(client: McpClient, tool: str, args: dict) -> Any:
    try:
        return client.call(tool, args)
    except Exception:  # noqa: BLE001 — probing is best-effort by design
        return None


def _find_results_path(sample: Any, depth: int = 0) -> str:
    """Best-effort dotted path to a list of text-ish results."""
    if depth > 4 or sample is None:
        return ""
    if isinstance(sample, str):
        return ""
    if isinstance(sample, list):
        if sample and isinstance(sample[0], str):
            return "[]"
        if sample and isinstance(sample[0], dict):
            inner = _find_results_path(sample[0], depth + 1)
            return "[]" if not inner else f"[].{inner}" if inner != "[]" else "[]"
        return "[]"
    if isinstance(sample, dict):
        for key in ("results", "memories", "items", "hits", "data", "matches"):
            if key in sample:
                sub = _find_results_path(sample[key], depth + 1)
                return key if not sub else f"{key}.{sub}"
        for key, val in sample.items():
            if isinstance(val, str) and len(val) > 20:
                return key
        for key, val in sample.items():
            sub = _find_results_path(val, depth + 1)
            if sub:
                return f"{key}.{sub}" if sub != "[]" else key
    return ""


def draft(command: list[str], env: dict | None = None, name: str | None = None,
          timeout: float = 30.0, stderr_path: str | None = None) -> dict:
    client = McpClient(command, env=env, timeout=timeout, stderr_path=stderr_path)
    try:
        tools = client.list_tools()
        candidates: dict[str, list[tuple[int, dict]]] = {}
        for t in tools:
            role = _classify(t.get("name", ""), t.get("description", ""))
            if role:
                candidates.setdefault(role, []).append((_role_rank(role, t["name"]), t))
        picked = {role: min(cands, key=lambda rt: rt[0])[1]
                  for role, cands in candidates.items()}

        desc: dict = {"name": name or (command[0] if command else "unknown"),
                      "command": command, "env": env or {}, "tools": {}, "verified": False,
                      "notes": "DRAFT from membench init — verify tool mapping before benchmarking."}
        tools_out: dict = {}
        for role, t in picked.items():
            schema = t.get("inputSchema", {})
            spec = tools_out.get(role, {"name": t["name"]})
            if role == "create":
                spec["content_arg"] = _content_arg(schema)
                required = set(schema.get("required", []))
                extra = {k: "membench-probe" for k in required
                         if k != spec["content_arg"] and schema.get("properties", {}).get(k, {}).get("type") == "string"}
                if extra:
                    spec["extra"] = extra
            elif role == "search":
                spec["query_arg"] = _query_arg(schema)
                required = set(schema.get("required", []))
                args = {spec["query_arg"]: "membench probe"}
                extra = {k: "membench-probe" for k in required
                         if k != spec["query_arg"] and schema.get("properties", {}).get(k, {}).get("type") == "string"}
                if extra:
                    args.update(extra)
                    spec["extra"] = extra
                sample = _probe_call(client, t["name"], args)
                path = _find_results_path(sample)
                if path and path != "[]":
                    spec["results_path"] = path
            tools_out[role] = spec
        desc["tools"] = tools_out
        return desc
    finally:
        client.close()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="membench-init", description=__doc__)
    p.add_argument("command", nargs="+",
                   help="server launch command — membench flags first, then '--': "
                        "membench-init --name x -- uvx --from pkg server --stdio")
    p.add_argument("--name", default=None)
    p.add_argument("--env", default="", help="KEY=VALUE,KEY2=VALUE2 passed to the server")
    p.add_argument("--out", default="", help="write draft descriptor here")
    args = p.parse_args(argv)

    env = {}
    for pair in args.env.split(","):
        if "=" in pair:
            k, v = pair.split("=", 1)
            env[k] = v
    desc = draft(args.command, env=env, name=args.name)
    text = json.dumps(desc, indent=2)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text + "\n")
        print(f"draft written to {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
