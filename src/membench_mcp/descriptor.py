"""Subject descriptors: one declarative JSON per memory server = zero adapters.

A descriptor tells the harness which MCP tools of a server play which role:

    {
      "name": "my-memory",
      "command": ["my-memory", "--stdio"],
      "env": {},
      "tools": {
        "create": {"name": "memory_add",   "content_arg": "content"},
        "search": {"name": "memory_search", "query_arg": "query",
                   "results_path": "results[].text"},
        "get":    {"name": "memory_get",   "id_arg": "id"}
      }
    }

`results_path` is a dotted path into the tool's JSON result; `[]` maps over a
list. Servers that just return a JSON array use "[]" or a top-level field.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROLE_KEYS = ("create", "search", "get")


def resolve_path(obj: Any, path: str) -> list[str]:
    """Extract text hits from a tool result via a dotted path with [] mapping."""
    if path in ("", "[]"):
        return _stringify_list(obj if isinstance(obj, list) else [obj])
    parts = path.replace("[]", ".[]").split(".")
    parts = [p for p in parts if p != ""]

    def walk(node: Any, i: int) -> list[Any]:
        if i == len(parts):
            return [node]
        part = parts[i]
        if part == "[]":
            if isinstance(node, list):
                out: list[Any] = []
                for item in node:
                    out.extend(walk(item, i + 1))
                return out
            return []
        if isinstance(node, dict):
            return walk(node.get(part), i + 1)
        return []

    return _stringify_list(walk(obj, 0))


def _stringify_list(nodes: list[Any]) -> list[str]:
    out = []
    for n in nodes:
        if isinstance(n, str):
            out.append(n)
        elif isinstance(n, dict):
            for key in ("text", "content", "memory", "value", "summary", "snippet"):
                v = n.get(key)
                if isinstance(v, str):
                    out.append(v)
                    break
            else:
                out.append(json.dumps(n, ensure_ascii=False))
        elif isinstance(n, list):
            out.extend(_stringify_list(n))
        elif n is not None:
            out.append(str(n))
    return out


@dataclass
class ToolSpec:
    name: str
    content_arg: str = "content"
    query_arg: str = "query"
    id_arg: str = "id"
    results_path: str = ""
    text_split: str = ""
    skip_blocks: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)


@dataclass
class Subject:
    name: str
    command: list[str]
    tools: dict[str, ToolSpec]
    env: dict = field(default_factory=dict)
    cwd: str | None = None
    notes: str = ""
    verified: bool = False
    setup: list = field(default_factory=list)

    @property
    def has_search(self) -> bool:
        return "search" in self.tools


TOOL_SPEC_KEYS = {"name", "content_arg", "query_arg", "id_arg", "results_path",
                  "text_split", "skip_blocks", "extra"}
SUBJECT_KEYS = {"name", "command", "env", "tools", "cwd", "notes", "verified", "setup"}


def load_subject(path: str | Path) -> Subject:
    raw = json.loads(Path(path).read_text())
    for key in ("name", "command", "tools"):
        if key not in raw:
            raise ValueError(f"subject {path}: missing required key '{key}'")
    unknown = set(raw) - SUBJECT_KEYS
    if unknown:
        raise ValueError(f"subject {path}: unknown key(s) {sorted(unknown)} — "
                         f"typo? allowed: {sorted(SUBJECT_KEYS)}")
    if not isinstance(raw["command"], list) or not raw["command"]:
        raise ValueError(f"subject {path}: 'command' must be a non-empty list")
    if "search" not in raw["tools"]:
        raise ValueError(f"subject {path}: 'tools.search' is required for benchmarking")
    tools = {}
    for role, spec in raw["tools"].items():
        if role not in ROLE_KEYS:
            raise ValueError(f"subject {path}: unknown tool role '{role}'")
        if "name" not in spec:
            raise ValueError(f"subject {path}: tools.{role} missing 'name'")
        spec_unknown = set(spec) - TOOL_SPEC_KEYS
        if spec_unknown:
            raise ValueError(f"subject {path}: tools.{role} unknown key(s) {sorted(spec_unknown)} — "
                             f"typo? allowed: {sorted(TOOL_SPEC_KEYS)}")
        tools[role] = ToolSpec(
            name=spec["name"],
            content_arg=spec.get("content_arg", "content"),
            query_arg=spec.get("query_arg", "query"),
            id_arg=spec.get("id_arg", "id"),
            results_path=spec.get("results_path", ""),
            text_split=spec.get("text_split", ""),
            skip_blocks=spec.get("skip_blocks", []),
            extra=spec.get("extra", {}),
        )
    return Subject(
        name=raw["name"],
        command=[str(c) for c in raw["command"]],
        tools=tools,
        env=raw.get("env", {}),
        cwd=raw.get("cwd"),
        notes=raw.get("notes", ""),
        verified=bool(raw.get("verified", False)),
        setup=raw.get("setup", []),
    )


# -- scoring helpers ---------------------------------------------------------

_WORD_RE = re.compile(r"[a-z0-9]+")

# canonicalization so servers that rephrase ("consignment reached the hub")
# get fair credit without loosening discriminative matching — paraphrased
# WRONG facts still fail because dates/codewords never canonicalize across
SYNONYMS = {
    "consignment": "shipment", "parcel": "shipment", "delivery": "shipment",
    "reached": "arrived", "landed": "arrived",
    "hub": "depot", "warehouse": "depot", "facility": "depot",
    "warehoused": "stored", "stocked": "stored", "kept": "stored",
    "memo": "note", "record": "note",
}

_MONTHS = {"january": "01", "february": "02", "march": "03", "april": "04",
           "may": "05", "june": "06", "july": "07", "august": "08",
           "september": "09", "october": "10", "november": "11", "december": "12"}

_DATE_RE = re.compile(r"\b(" + "|".join(_MONTHS) + r")\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d{2})\b", re.I)


def normalize(text: str) -> str:
    low = text.lower()
    # "March 7, 2026" -> "2026 03 07" so month-name and ISO dates match
    low = _DATE_RE.sub(lambda m: f"{m.group(3)} {_MONTHS[m.group(1).lower()]} {int(m.group(2)):02d}", low)
    tokens = _WORD_RE.findall(low)
    return " ".join(SYNONYMS.get(t, t) for t in tokens)


def hit(texts: list[str], needle: str) -> bool:
    """True if the needle's distinctive tokens all appear in one result text."""
    tokens = set(_WORD_RE.findall(needle.lower()))
    if not tokens:
        return False
    for t in texts:
        tn = set(_WORD_RE.findall(t.lower()))
        if tokens and tokens.issubset(tn):
            return True
    return False


def contains_norm(hay: str, needle: str) -> bool:
    """Token-normalized containment: robust to 'ID: x\\nContent: y' prefixes
    and server-side formatting around the seeded fact text."""
    nh = normalize(hay)
    nn = normalize(needle)
    return nn in nh if nn else False


def mrr(texts: list[str], needle: str, k: int) -> float:
    tokens = set(_WORD_RE.findall(needle.lower()))
    for rank, t in enumerate(texts[:k], start=1):
        tn = set(_WORD_RE.findall(t.lower()))
        if tokens and tokens.issubset(tn):
            return 1.0 / rank
    return 0.0
