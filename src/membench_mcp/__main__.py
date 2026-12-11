"""CLI: membench run | report | doctor | init | lint | compare.

    membench run     --subject subjects/episodai.json [--suite recall,pollution,latency,scale,temporal,injection]
                     [--out results/episodai.json] [--timeout 60]
    membench report  results/*.json [--out leaderboard.md] [--strict]
    membench doctor  --subject subjects/episodai.json [--noise 200] [--facts 30]
    membench init    <server command...> [--name X] [--env K=V,...] [--out draft.json]
    membench lint    --subject subjects/x.json [--timeout 30]
    membench compare results/a.json results/b.json [--out compare.md]
    membench gate    results/x.json --rule recall.recall_at_5>=0.9 --rule pollution.junk_hit_rate<=0.1
    membench badge   results/x.json [--out badge.svg]
    membench bundle  results/ subjects/ --out bundle.tar.gz
    membench verify  bundle.tar.gz
    membench validate subjects/*.json

Every run spawns the subject's server process fresh with a throwaway data
directory ($MEMBENCH_TMPDIR is substituted in env values and command args),
so benchmarking can never touch a live memory store.
"""

from __future__ import annotations

import argparse
import json
import platform
import re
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
from .suites import SUITES, run_suite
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
    runner = SubjectRunner(client, subject, tmp)
    return client, runner


def _aggregate_repeats(runs: list[dict]) -> dict:
    """Median metrics across repeats + min/max spread; detail from first run."""
    base = dict(runs[0])
    keys = sorted({k for r in runs for k, v in r.get("metrics", {}).items()
                   if isinstance(v, (int, float))})
    metrics: dict = {}
    spread: dict = {}
    for k in keys:
        vals = [r["metrics"][k] for r in runs if isinstance(r.get("metrics", {}).get(k), (int, float))]
        if vals:
            sv = sorted(vals)
            med = sv[len(sv) // 2] if len(sv) % 2 else (sv[len(sv) // 2 - 1] + sv[len(sv) // 2]) / 2
            metrics[k] = med
            if len(sv) > 1:
                spread[k] = [sv[0], sv[-1]]
    base["metrics"] = metrics
    if spread:
        base["metrics_spread"] = spread
    base["n_repeats"] = len(runs)
    base["runs"] = runs
    return base


def _check_gates(suites_out: dict, gates: list[str]) -> list[str]:
    """--gate suite.metric>=0.9 (or <=). Returns violation strings."""
    violations = []
    for g in gates:
        m = re.match(r"^(\w+)\.(\w+)(>=|<=)([\d.]+)$", g.strip())
        if not m:
            violations.append(f"malformed gate '{g}' (want suite.metric>=N or <=N)")
            continue
        suite, metric, op, bound = m.groups()
        val = suites_out.get(suite, {}).get("metrics", {}).get(metric)
        if not isinstance(val, (int, float)):
            violations.append(f"gate '{g}': no numeric metric at {suite}.{metric}")
            continue
        b = float(bound)
        if op == ">=" and val < b:
            violations.append(f"{suite}.{metric}={val:g} < {b:g}")
        if op == "<=" and val > b:
            violations.append(f"{suite}.{metric}={val:g} > {b:g}")
    return violations


def cmd_run(args) -> int:
    subject = load_subject(args.subject)
    suites = args.suite.split(",") if args.suite else list(SUITES)
    for s in suites:
        if s not in SUITES:
            print(f"unknown suite '{s}' (have: {', '.join(SUITES)})", file=sys.stderr)
            return 2
    repeats = max(1, args.repeat)
    started = time.perf_counter()
    suites_out: dict = {}
    # fresh server process + throwaway store PER SUITE REPEAT: scale/pollution
    # noise from one run must never influence another run's numbers
    for name in suites:
        runs = []
        for rep in range(repeats):
            tmp = tempfile.mkdtemp(prefix=f"membench-{name}-r{rep}-")
            client = None
            try:
                label = f"repeat {rep + 1}/{repeats}" if repeats > 1 else "fresh server + store"
                print(f"[{subject.name}] {name}: {label}...", file=sys.stderr)
                client, runner = _open_session(subject, tmp, args.timeout)
                try:
                    one = run_suite(name, runner)
                except Exception as exc:  # noqa: BLE001 — a crashed suite must not
                    one = {"error": f"suite crashed: {str(exc)[:200]}",
                           "metrics": {}}  # lose the whole result file
                one["isolated_run"] = True
                if rep == 0:
                    suites_out[name] = one  # keep errors visible
                if "error" not in one:
                    runs.append(one)
                else:
                    print(f"[{subject.name}] {name}: {one['error']}", file=sys.stderr)
            finally:
                if client:
                    client.close()
                shutil.rmtree(tmp, ignore_errors=True)
        if repeats > 1 and runs:
            suites_out[name] = _aggregate_repeats(runs)

    gate_list = [g.strip() for g in (args.gate or "").split(",") if g.strip()]
    gate_violations = _check_gates(suites_out, gate_list)
    suite_errors = [n for n, r in suites_out.items() if "error" in r]
    if suite_errors:
        gate_violations = gate_violations + [f"suite '{n}' errored" for n in suite_errors]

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
            "repeats": repeats,
        },
    }
    text = json.dumps(result, indent=2)
    if gate_violations:
        print("GATE VIOLATIONS: " + "; ".join(gate_violations), file=sys.stderr)
        if args.out:
            Path(args.out).write_text(text)
        return 1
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
    if "error" in res:
        print(f"  suite failed: {res['error']}")
        print("verdict: ERROR — cannot audit a server that cannot run the probe")
        return 1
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
    history = load_results(args.history.split(",") if args.history else [])
    md = render(results, include_unverified=not args.strict, history=history)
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


def cmd_gate(args) -> int:
    """Standalone threshold gate over an existing result JSON (exit 0/1)."""
    path = Path(args.file)
    if not path.exists():
        print(f"gate: result file not found: {args.file}", file=sys.stderr)
        return 2
    try:
        res = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"gate: not valid JSON ({exc})", file=sys.stderr)
        return 2
    rules = [x.strip() for chunk in (args.rule or []) for x in chunk.split(",") if x.strip()]
    if not rules:
        print("gate: no --rule given (want suite.metric>=N, repeatable)", file=sys.stderr)
        return 2
    violations = _check_gates(res.get("suites", {}), rules)
    if any(isinstance(s, dict) and "error" in s for s in res.get("suites", {}).values()):
        violations.append("result contains an errored suite — gate cannot trust it")
    name = res.get("subject", path.stem)
    if violations:
        print(f"gate {name}: FAIL")
        for v in violations:
            print(f"  ✗ {v}")
        return 1
    print(f"gate {name}: PASS ({len(rules)} rule{'s' if len(rules) != 1 else ''})")
    return 0


def cmd_badge(args) -> int:
    from .badge import badge_for_result
    path = Path(args.file)
    if not path.exists():
        print(f"badge: result file not found: {args.file}", file=sys.stderr)
        return 2
    try:
        res = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"badge: not valid JSON ({exc})", file=sys.stderr)
        return 2
    svg = badge_for_result(res)
    if svg is None:
        print("badge: result has no recall metrics — nothing to render", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out).write_text(svg, encoding="utf-8")
        print(f"badge written to {args.out}", file=sys.stderr)
    else:
        print(svg)
    return 0


def cmd_bundle(args) -> int:
    """Package results + descriptors + manifest into one verifiable tar.gz."""
    import hashlib
    import tarfile
    files: list[Path] = []
    for pat in args.paths:
        p = Path(pat)
        if p.is_dir():
            files.extend(sorted(x for x in p.rglob("*") if x.is_file()))
        elif p.is_file():
            files.append(p)
        else:
            print(f"bundle: skipping missing path {pat}", file=sys.stderr)
    files = [f for f in files if f.suffix in {".json", ".yaml", ".yml", ".md"}]
    if not files:
        print("bundle: nothing to bundle (need .json/.yaml/.md files)", file=sys.stderr)
        return 2
    out = Path(args.out)
    lines = []
    with tarfile.open(out, "w:gz") as tf:
        for f in files:
            arcname = f"membench-bundle/{f.as_posix()}"
            data = f.read_bytes()
            info = tarfile.TarInfo(arcname)
            info.size = len(data)
            info.mtime = 0  # deterministic bundle: no timestamps, no uid/gid
            import io
            tf.addfile(info, io.BytesIO(data))
            lines.append(f"{hashlib.sha256(data).hexdigest()}  {f.as_posix()}")
        meta = f"# membench bundle manifest\n# files: {len(lines)}\n" + "\n".join(lines) + "\n"
        info = tarfile.TarInfo("membench-bundle/MANIFEST.sha256")
        info.size = len(meta.encode())
        info.mtime = 0
        tf.addfile(info, io.BytesIO(meta.encode()))
    print(f"bundle: {out} ({len(files)} files + MANIFEST.sha256)")
    return 0


def cmd_verify(args) -> int:
    """Verify a bundle: manifest hashes must match every member exactly."""
    import hashlib
    import tarfile
    try:
        with tarfile.open(args.bundle, "r:gz") as tf:
            members = {m.name: (tf.extractfile(m).read() if m.isfile() else None)
                       for m in tf.getmembers()}
    except (tarfile.TarError, OSError) as exc:
        print(f"verify: FAIL — cannot read bundle ({exc})")
        return 1
    manifest_name = next((n for n in members if n.endswith("MANIFEST.sha256")), None)
    if not manifest_name:
        print("verify: FAIL — no MANIFEST.sha256 in bundle")
        return 1
    blob = members.pop(manifest_name)
    if blob is None:
        print("verify: FAIL — manifest is not a regular file")
        return 1
    expected: dict[str, str] = {}
    for line in blob.decode("utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2:
            print(f"verify: FAIL — malformed manifest line: {line[:60]}")
            return 1
        expected[parts[1]] = parts[0]
    fails = []
    for name, sha in expected.items():
        data = members.pop(f"membench-bundle/{name}", members.get(name))
        if data is None:
            fails.append(f"missing from bundle: {name}")
        elif hashlib.sha256(data).hexdigest() != sha:
            fails.append(f"hash mismatch: {name}")
    for name in members:
        if isinstance(members[name], bytes):
            fails.append(f"undeclared extra file: {name}")
    if fails:
        print(f"verify {args.bundle}: FAIL")
        for f_ in fails:
            print(f"  ✗ {f_}")
        return 1
    print(f"verify {args.bundle}: PASS ({len(expected)} files match manifest)")
    return 0


def cmd_validate(args) -> int:
    """Offline descriptor validation — strict keys, roles, isolation. No server."""
    total = 0
    for path in args.files:
        try:
            subject = load_subject(path)  # strict: unknown/missing keys raise
        except Exception as exc:  # noqa: BLE001
            print(f"validate {path}: FAIL — {str(exc)[:200]}")
            total += 1
            continue
        problems = []
        for role in ("create", "search"):
            if role not in subject.tools:
                problems.append(f"missing required tool role '{role}'")
        for i, step in enumerate(subject.setup):
            if not isinstance(step, dict) or "tool" not in step:
                problems.append(f"setup[{i}] must be an object with a 'tool' key")
        if not (any(SUBST in a for a in subject.command)
                or any(SUBST in str(v) for v in subject.env.values())):
            problems.append("no $MEMBENCH_TMPDIR isolation in command/env — runs could touch live data")
        if not subject.command:
            problems.append("command is empty")
        if problems:
            print(f"validate {path}: FAIL")
            for pr in problems:
                print(f"  ✗ {pr}")
            total += 1
        else:
            print(f"validate {path}: PASS ({subject.name})")
    return 1 if total else 0


def cmd_list(args) -> int:
    subjects_dir, results_dir = Path(args.subjects_dir), Path(args.results_dir)
    print(f"{'subject':24s} {'verified':9s} {'recall@5':9s} {'junk':7s} {'p50(ms)':8s} last run")
    for f in sorted(subjects_dir.glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except json.JSONDecodeError:
            continue
        name = d.get("name", f.stem)
        r = json.loads((results_dir / f"{name}.json").read_text()) if (results_dir / f"{name}.json").exists() else {}
        rec = r.get("suites", {}).get("recall", {}).get("metrics", {}).get("recall_at_5", "-")
        junk = r.get("suites", {}).get("pollution", {}).get("metrics", {}).get("junk_hit_rate", "-")
        p50 = r.get("suites", {}).get("latency", {}).get("metrics", {}).get("search_p50_ms", "-")
        ts = r.get("meta", {}).get("timestamp", "-")[:10]
        print(f"{name:24s} {str(d.get('verified', False)):9s} {str(rec):9s} {str(junk):7s} {str(p50):8s} {ts}")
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
    r.add_argument("--repeat", type=int, default=1,
                   help="run each suite N times on fresh stores; report median + spread")
    r.add_argument("--gate", default="", help="comma list like recall.recall_at_5>=0.9,pollution.junk_hit_rate<=0.1 (exit 1 on violation)")
    r.set_defaults(fn=cmd_run)

    d = sub.add_parser("doctor", help="one-command memory junk audit")
    d.add_argument("--subject", required=True)
    d.add_argument("--noise", type=int, default=200)
    d.add_argument("--facts", type=int, default=30)
    d.add_argument("--timeout", type=float, default=60.0)
    d.set_defaults(fn=cmd_doctor)

    rep = sub.add_parser("report", help="render result JSONs as a Markdown leaderboard")
    rep.add_argument("files", nargs="+", help="result JSON glob(s)")
    rep.add_argument("--history", default="",
                     help="result glob(s) of the previous published run — adds ↑/↓ deltas")
    rep.add_argument("--out", default="")
    rep.add_argument("--strict", action="store_true", help="drop unverified rows")
    rep.set_defaults(fn=cmd_report)

    ini = sub.add_parser("init", help="auto-draft a subject descriptor by probing a live server")
    ini.add_argument("command", nargs="+",
                     help="server launch command — put membench flags first, then '--': "
                          "membench init --name x -- uvx --from pkg server --stdio")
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

    li2 = sub.add_parser("list", help="show subjects and their latest scores")
    li2.add_argument("--subjects-dir", default="subjects")
    li2.add_argument("--results-dir", default="results")
    li2.set_defaults(fn=cmd_list)

    gate = sub.add_parser("gate", help="threshold-gate an existing result JSON (CI: exit 1 on fail)")
    gate.add_argument("file", help="result JSON to check")
    gate.add_argument("--rule", action="append", default=[],
                      help="suite.metric>=N or <=N, repeatable / comma-separated")
    gate.set_defaults(fn=cmd_gate)

    badge = sub.add_parser("badge", help="render an earned shields-style SVG badge from a result")
    badge.add_argument("file", help="result JSON")
    badge.add_argument("--out", default="", help="write SVG here (default: stdout)")
    badge.set_defaults(fn=cmd_badge)

    bundle = sub.add_parser("bundle", help="package results+descriptors into a deterministic tar.gz with sha256 manifest")
    bundle.add_argument("paths", nargs="+", help="files or dirs to include")
    bundle.add_argument("--out", default="membench-bundle.tar.gz")
    bundle.set_defaults(fn=cmd_bundle)

    verify = sub.add_parser("verify", help="verify a bundle against its MANIFEST.sha256")
    verify.add_argument("bundle")
    verify.set_defaults(fn=cmd_verify)

    val = sub.add_parser("validate", help="offline descriptor validation (strict keys, roles, isolation)")
    val.add_argument("files", nargs="+", help="subject descriptor JSON path(s) or glob(s)")
    val.set_defaults(fn=cmd_validate)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
