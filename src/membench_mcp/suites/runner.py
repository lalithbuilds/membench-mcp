"""Suite runner helpers shared by recall / pollution / latency."""

from __future__ import annotations

import time
from typing import Any

from ..client import McpClient, McpError
from ..descriptor import Subject, resolve_path

K = 5  # results slice used for recall scoring


def _short_hash(text: str) -> str:
    import hashlib
    return hashlib.sha1(text.encode()).hexdigest()[:10]


DUPES_PHRASES = ("duplicate", "already exist", "identical", "same content", "conflict")


class SubjectRunner:
    def __init__(self, client: McpClient, subject: Subject, tmp: str | None = None):
        self.client = client
        self.subject = subject
        self.dupes_rejected = 0
        self._tmp = tmp
        self._check_tools()
        self._run_setup()

    def tag(self, text: str) -> str:
        """Anti-gaming tag on STORED content only (seeds, noise, poison):
        the unguessable per-run nonce means canned answers prepared against
        the public corpus cannot match. Queries are NEVER tagged — a nonce
        token inside queries would lexically match every stored doc."""
        return f"{text} [membench-run {self.client.nonce}]"

    def _run_setup(self) -> None:
        for step in self.subject.setup:
            args = {k: (v.replace("$MEMBENCH_TMPDIR", self._tmp)
                        if isinstance(v, str) and self._tmp else v)
                    for k, v in (step.get("args") or {}).items()}
            self.client.call(step["tool"], args)

    def bind_tmp(self, tmp: str) -> None:
        self._tmp = tmp

    def _check_tools(self) -> None:
        available = set(self.client.tool_names())
        missing = [spec.name for spec in self.subject.tools.values()
                   if spec.name not in available]
        if "search" in self.subject.tools and self.subject.tools["search"].name not in available:
            raise McpError(
                f"subject {self.subject.name}: search tool "
                f"'{self.subject.tools['search'].name}' not in server's tools/list "
                f"(has: {sorted(available)})"
            )
        if missing:
            self.missing_roles = [role for role, spec in self.subject.tools.items()
                                  if spec.name in missing]
        else:
            self.missing_roles = []

    def create(self, content: str) -> Any:
        spec = self.subject.tools.get("create")
        if spec is None or spec.name in (self.missing_roles or []):
            return None  # read-only subject: suites that need create will skip
        args = {spec.content_arg: content}
        for k, v in spec.extra.items():
            # "{content_hash}" lets one static descriptor fan out distinct docs
            if isinstance(v, str):
                args[k] = v.replace("{content_hash}", _short_hash(content))
            else:
                args[k] = v
        try:
            return self.client.call(spec.name, args)
        except McpError as exc:
            # a server refusing identical content is dedup behavior, not a fault
            msg = str(exc).lower()
            if any(p in msg for p in DUPES_PHRASES):
                self.dupes_rejected += 1
                return None
            raise

    def search(self, query: str) -> list[str]:
        spec = self.subject.tools["search"]
        args = {spec.query_arg: query, **spec.extra}
        raw = self.client.call(spec.name, args)
        texts = resolve_path(raw, spec.results_path)
        if spec.text_split:
            parts: list[str] = []
            for t in texts:
                parts.extend(p for p in t.split(spec.text_split) if p.strip())
            texts = parts
        if spec.skip_blocks:
            texts = [t for t in texts
                     if not any(t.lstrip().startswith(p) for p in spec.skip_blocks)]
        return texts[:K]

    def timed_search(self, query: str) -> tuple[list[str], float]:
        t0 = time.perf_counter()
        texts = self.search(query)
        return texts, time.perf_counter() - t0


def fixture_summary(metrics: dict, detail: dict, started: float) -> dict:
    return {
        "metrics": metrics,
        "detail": detail,
        "duration_s": round(time.perf_counter() - started, 3),
    }
