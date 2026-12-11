"""CLI: membench run | report | doctor.

    membench run   --subject subjects/episodai.json [--suite recall,pollution,latency]
                   [--out results/episodai.json] [--timeout 60]
    membench report results/*.json [--out leaderboard.md] [--strict]
    membench doctor --subject subjects/episodai.json [--noise 200] [--facts 30]

Every run spawns the subject's server process fresh with a throwaway data
directory ($MEMBENCH_TMPDIR is substituted in env values and command args),
so benchmarking can never touch a live memory store.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .client import McpClient
from .descriptor import load_subject
from .report import load_results, render
from .suites import SUITES
from .suites.runner import SubjectRunner

SUBST = "$MEMBENCH_TMPDIR"


def _subst(value: str, tmp: str) -> str:
    return value.replace(SUBST, tmp) if isinstance(value, str) else value


def _open_session(subject, tmp: str, timeout: float) -> tuple[McpClient, SubjectRunner]:
    command = [_subst(a, tmp) for a in subject.command]
    env = {k: _subst(v, tmp) for k, v in subject.env.items()}
    cwd = _subst(subject.cwd, tmp) if subject.cwd else None
    client = McpClient(command, env=env, cwd=cwd, timeout=timeout,
                       stderr_path=str(Path(tmp) / "server-stderr.log"))
    return client, SubjectRunner(client, subject)


def cmd_run(args) -> int:
    subject = load_subject(args.subject)
    suites = args.suite.split(",") if args.suite else list(SUITES)
    for s in suites:
        if s not in SUITES:
            print(f"unknown suite '{s}' (have: {', '.join(SUITES)})", file=sys.stderr)
            return 2
    tmp = tempfile.mkdtemp(prefix="membench-")
    started = time.perf_counter()
    suites_out: dict = {}
    client = None
    try:
        client, runner = _open_session(subject, tmp, args.timeout)
        for name in suites:
            print(f"[{subject.name}] running {name} suite...", file=sys.stderr)
            suites_out[name] = SUITES[name](runner)
            if "error" in suites_out[name]:
                print(f"[{subject.name}] {name}: {suites_out[name]['error']}", file=sys.stderr)
    finally:
        if client:
            client.close()
        shutil.rmtree(tmp, ignore_errors=True)

    result = {
        "subject": subject.name,
        "verified": subject.verified,
        "descriptor_command": subject.command,
        "suites": suites_out,
        "meta": {
            "membench_version": __version__,
            "python": platform.python_version(),
            "platform": platform.platform(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_duration_s": round(time.perf_counter() - started, 3),
            "seed": "fixed-corpus-v1",
        },
    }
    text = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(text)
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text)
    return 0


def cmd_doctor(args) -> int:
    subject = load_subject(args.subject)
    tmp = tempfile.mkdtemp(prefix="membench-doctor-")
    client = None
    try:
        client, runner = _open_session(subject, tmp, args.timeout)
        from .suites import pollution
        res = pollution.run(runner, n_facts=args.facts, n_noise=args.noise)
    finally:
        if client:
            client.close()
        shutil.rmtree(tmp, ignore_errors=True)

    m = res.get("metrics", {})
    print(f"memory doctor — {subject.name}")
    print(f"  recall before noise : {m.get('recall_before', '-')}")
    print(f"  recall after noise  : {m.get('recall_after', '-')}")
    print(f"  retention           : {m.get('recall_retention', '-')}")
    print(f"  junk hit rate       : {m.get('junk_hit_rate', '-')}  (wrong facts surfacing in top-3)")
    print(f"  dupe amplification  : {m.get('duplicate_amplification', '-')}  (redundant top-5 slots)")
    if "degraded" in res.get("detail", {}):
        for q in res["detail"]["degraded"][:5]:
            print(f"  degraded: {q}")
    junk = m.get("junk_hit_rate", 0.0)
    if junk > 0.2:
        print("verdict: POLLUTED — noise meaningfully outranks truth; audit your ingestion.")
        return 1
    print("verdict: ok")
    return 0


def cmd_report(args) -> int:
    results = load_results(args.files)
    md = render(results, include_unverified=not args.strict)
    if args.out:
        Path(args.out).write_text(md)
    else:
        print(md)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="membench",
                                description="Neutral benchmark + junk audit for MCP memory servers.")
    p.add_argument("--version", action="version", version=f"membench-mcp {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="benchmark a subject server")
    r.add_argument("--subject", required=True, help="path to subject descriptor JSON")
    r.add_argument("--suite", default="", help="comma list: recall,pollution,latency")
    r.add_argument("--out", default="", help="write result JSON here")
    r.add_argument("--timeout", type=float, default=60.0)
    r.set_defaults(fn=cmd_run)

    d = sub.add_parser("doctor", help="one-command memory junk audit")
    d.add_argument("--subject", required=True)
    d.add_argument("--noise", type=int, default=200)
    d.add_argument("--facts", type=int, default=30)
    d.add_argument("--timeout", type=float, default=60.0)
    d.set_defaults(fn=cmd_doctor)

    rep = sub.add_parser("report", help="render result JSONs as a Markdown leaderboard")
    rep.add_argument("files", nargs="+", help="result JSON glob(s)")
    rep.add_argument("--out", default="")
    rep.add_argument("--strict", action="store_true", help="drop unverified rows")
    rep.set_defaults(fn=cmd_report)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
