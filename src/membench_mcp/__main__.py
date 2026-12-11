"""CLI: membench run | report | doctor | init | lint | compare.

    membench run     --subject subjects/episodai.json [--suite recall,pollution,latency,scale,temporal,injection]
                     [--out results/episodai.json] [--timeout 60]
    membench report  results/*.json [--out leaderboard.md] [--strict]
    membench doctor  --subject subjects/episodai.json [--noise 200] [--facts 30]
    membench init    <server command...> [--name X] [--env K=V,...] [--out draft.json]
    membench lint    --subject subjects/x.json [--timeout 30]
    membench compare results/a.json results/b.json [--out compare.md]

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
from .report import METRIC_COLS, metric_is_lower_better, load_results, render
from .suites import SUITES
from .suites.runner import SubjectRunner

SUBST = "$MEMBENCH_TMPDIR"

_SUITES_DOC = ",".join(SUITES) if SUITES else "recall,pollution,latency,scale,temporal,injection"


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
    started = time.perf_counter()
    suites_out: dict = {}
    # fresh server process + throwaway store PER SUITE: scale/pollution noise
    # from one suite must never influence another suite's numbers
    for name in suites:
        tmp = tempfile.mkdtemp(prefix=f"membench-{name}-")
        client = None
        try:
            print(f"[{subject.name}] {name}: fresh server + store...", file=sys.stderr)
            client, runner = _open_session(subject, tmp, args.timeout)
            suites_out[name] = SUITES[name](runner)
            suites_out[name]["isolated_run"] = True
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
    reasons = []
    if m.get("junk_hit_rate", 0.0) > 0.2:
        reasons.append(f"junk_hit_rate {m.get('junk_hit_rate')} > 0.2")
    if m.get("recall_retention", 1.0) < 0.7:
        reasons.append(f"recall_retention {m.get('recall_retention')} < 0.7")
    if m.get("duplicate_amplification", 0.0) > 0.5:
        reasons.append(f"duplicate_amplification {m.get('duplicate_amplification')} > 0.5")
    if reasons:
        print("verdict: POLLUTED — " + "; ".join(reasons))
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


def cmd_init(args) -> int:
    from .init_discovery import draft
    env = {}
    for pair in (args.env or "").split(","):
        if "=" in pair:
            k, v = pair.split("=", 1)
            env[k.strip()] = v.strip()
    desc = draft(args.command, env=env, name=args.name, timeout=args.timeout)
    text = json.dumps(desc, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n")
        print(f"draft written to {args.out}", file=sys.stderr)
    else:
        print(text)
    return 0


def cmd_lint(args) -> int:
    subject = load_subject(args.subject)
    tmp = tempfile.mkdtemp(prefix="membench-lint-")
    client = None
    problems: list[str] = []
    try:
        command = [_subst(a, tmp) for a in subject.command]
        env = {k: _subst(v, tmp) for k, v in subject.env.items()}
        if subject.cwd and not Path(_subst(subject.cwd, tmp)).exists():
            problems.append(f"cwd does not exist after {SUBST} substitution: {subject.cwd}")
        client = McpClient(command, env=env, timeout=args.timeout,
                           cwd=_subst(subject.cwd, tmp) if subject.cwd else None,
                           stderr_path=str(Path(tmp) / "server-stderr.log"))
        available = set(client.tool_names())
        for role, spec in subject.tools.items():
            if spec.name not in available:
                problems.append(f"tools.{role}: '{spec.name}' not in server's tools/list")
        for step in subject.setup:
            if step.get("tool") not in available:
                problems.append(f"setup: tool '{step.get('tool')}' not in server's tools/list")
        if not (any(SUBST in a for a in subject.command)
                or any(SUBST in v for v in subject.env.values())):
            problems.append("no $MEMBENCH_TMPDIR isolation path in command or env — runs may touch live data")
        # create → search round-trip: a just-created doc must be findable
        if ("create" in subject.tools and subject.tools["create"].name in available
                and "search" in subject.tools and subject.tools["search"].name in available):
            runner = None
            try:
                runner = SubjectRunner(client, subject)  # runs setup exactly once
            except Exception as exc:  # noqa: BLE001
                problems.append(f"session setup failed: {str(exc)[:120]}")
            if runner is not None:
                probe = f"membench lint probe token zqxjv-{int(time.time())}"
                try:
                    runner.create(probe)
                except Exception as exc:  # noqa: BLE001
                    problems.append(f"create round-trip failed: {str(exc)[:120]}")
                    runner = None
                if runner is not None:
                    found = False
                    for _ in range(3):  # some servers index asynchronously
                        texts = runner.search(probe)
                        if texts:
                            found = True
                            break
                        time.sleep(1.0)
                    if not found:
                        problems.append("round-trip failed: doc created but search returned nothing")
    except Exception as exc:  # noqa: BLE001
        problems.append(f"server failed to start/probe: {exc}")
    finally:
        if client:
            client.close()
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"lint {subject.name}: {len(problems)} problem(s)")
    for p in problems:
        print(f"  - {p}")
    return 1 if problems else 0


def cmd_compare(args) -> int:
    results = load_results(args.files)
    if len(results) < 2:
        print("compare needs at least 2 result files", file=sys.stderr)
        return 2
    lines = ["# membench compare", ""]
    for suite, cols in METRIC_COLS.items():
        rows = [r for r in results if suite in r.get("suites", {}) and r["suites"][suite].get("metrics")]
        if len(rows) < 2:
            continue
        lines += [f"## {suite}", "",
                  "| metric | " + " | ".join(r["subject"] for r in rows) + " | best |",
                  "|---|" + "---|" * (len(rows) + 1)]
        for col in cols:
            vals = [r["suites"][suite]["metrics"].get(col) for r in rows]
            numeric = [(i, v) for i, v in enumerate(vals) if isinstance(v, (int, float))]
            if not numeric:
                continue
            pick = min if metric_is_lower_better(suite, col) else max
            best_i, _ = pick(numeric, key=lambda iv: iv[1])
            cells = [f"{v:g}" if isinstance(v, (int, float)) else str(v) for v in vals]
            lines.append(f"| {col} | " + " | ".join(cells) + f" | **{rows[best_i]['subject']}** |")
        lines.append("")
    md = "\n".join(lines) + "\n"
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
    r.add_argument("--suite", default="", help=f"comma list: {_SUITES_DOC}")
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

    ini = sub.add_parser("init", help="auto-draft a subject descriptor by probing a live server")
    ini.add_argument("command", nargs="+", help="server launch command")
    ini.add_argument("--name", default=None)
    ini.add_argument("--env", default="", help="KEY=VALUE,KEY2=VALUE2 for the server")
    ini.add_argument("--out", default="")
    ini.add_argument("--timeout", type=float, default=30.0)
    ini.set_defaults(fn=cmd_init)

    li = sub.add_parser("lint", help="validate a descriptor against its live server")
    li.add_argument("--subject", required=True)
    li.add_argument("--timeout", type=float, default=30.0)
    li.set_defaults(fn=cmd_lint)

    cmp_ = sub.add_parser("compare", help="head-to-head diff of result files")
    cmp_.add_argument("files", nargs="+")
    cmp_.add_argument("--out", default="")
    cmp_.set_defaults(fn=cmd_compare)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
