"""Provenance gate: re-run a verified subject's suites and compare against
the committed result. Each suite runs in its OWN server process + throwaway
store (same isolation as `membench run`), with cwd/setup $MEMBENCH_TMPDIR
substitution. Drift beyond tolerance = exit 1.

Usage: python3 scripts/check_provenance.py subjects/x.json results/x.json
       [--tolerance 0.1] [--full]
Default verifies the recall suite. --full also re-runs pollution, temporal,
injection, and scale. Latency metrics are informational (hosts differ) and
never fail the gate.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from membench_mcp.client import McpClient  # noqa: E402
from membench_mcp.descriptor import load_subject  # noqa: E402
from membench_mcp.suites import recall  # noqa: E402
from membench_mcp.suites.runner import SubjectRunner  # noqa: E402

# suite -> (module, metrics, tolerance bump); recall is always checked
FULL_SUITES = {
    "pollution": ("recall_retention", "junk_hit_rate", "duplicate_amplification"),
    "temporal": ("supersede_accuracy", "stale_surfacing"),
    "injection": ("injection_surface_rate",),
    "scale": ("recall_at_5",),
}


def run_isolated(subject, suite_fn, timeout: float = 120.0) -> dict:
    """One suite, one fresh server process + store — never shared state."""
    tmp = tempfile.mkdtemp(prefix=f"membench-prov-{suite_fn.__module__.rsplit('.', 1)[-1]}-")
    client = None
    try:
        sub = lambda v: v.replace("$MEMBENCH_TMPDIR", tmp) if isinstance(v, str) else v
        cmd = [sub(v) for v in subject.command]
        env = {k: sub(v) for k, v in subject.env.items()}
        # module-mode servers (e.g. our own baseline) need the harness importable;
        # inherit + prepend repo src so this works installed or from a checkout
        repo_src = str(Path(__file__).resolve().parent.parent / "src")
        env.setdefault("PYTHONPATH", repo_src)
        if repo_src not in env["PYTHONPATH"]:
            env["PYTHONPATH"] = f"{repo_src}:{env['PYTHONPATH']}"
        cwd = sub(subject.cwd) if subject.cwd else None
        client = McpClient(cmd, env=env, cwd=cwd, timeout=timeout,
                           stderr_path=str(Path(tmp) / "stderr.log"))
        runner = SubjectRunner(client, subject, tmp)  # tmp -> setup args substituted
        return suite_fn(runner)
    except Exception as exc:  # noqa: BLE001 — a server that cannot start cannot be verified
        return {"error": f"{type(exc).__name__}: {str(exc)[:160]}", "metrics": {}}
    finally:
        if client:
            client.close()
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("subject")
    p.add_argument("result")
    p.add_argument("--tolerance", type=float, default=0.1)
    p.add_argument("--full", action="store_true",
                   help="also re-run pollution, temporal, injection, scale (each isolated)")
    a = p.parse_args()

    subject = load_subject(a.subject)
    committed = json.loads(Path(a.result).read_text())
    if not committed.get("verified"):
        print(f"{subject.name}: not verified — nothing to check")
        return 0

    drift: dict[str, str] = {}
    fresh_headline = None

    checks = {"recall": (recall, ("recall_at_5", "mrr_at_5"), 0.0)}
    if a.full:
        from membench_mcp.suites import pollution, temporal, injection, scale
        checks["pollution"] = (pollution, FULL_SUITES["pollution"], 0.1)
        checks["temporal"] = (temporal, FULL_SUITES["temporal"], 0.1)
        checks["injection"] = (injection, FULL_SUITES["injection"], 0.1)
        checks["scale"] = (scale, FULL_SUITES["scale"], 0.15)

    for suite_name, (mod, keys, bump) in checks.items():
        fresh = run_isolated(subject, mod.run)
        if "error" in fresh:
            print(f"{subject.name}: PROVENANCE FAIL — {suite_name} errored: {fresh['error']}")
            return 1
        old_m = committed["suites"].get(suite_name, {}).get("metrics", {})
        for k in keys:
            o, n = old_m.get(k), fresh["metrics"].get(k)
            if isinstance(o, (int, float)) and isinstance(n, (int, float)):
                if abs(o - n) > a.tolerance + bump:
                    drift[f"{suite_name}.{k}"] = f"committed {o} vs fresh {n}"
        if suite_name == "recall":
            fresh_headline = fresh["metrics"].get("recall_at_5")

    # internal consistency: Σ(suite durations) must not exceed the total run
    total = committed.get("meta", {}).get("total_duration_s")
    suite_sum = sum(r.get("duration_s", 0) for r in committed.get("suites", {}).values())
    if isinstance(total, (int, float)) and suite_sum > total * 1.05:
        drift["meta.total_duration_s"] = (
            f"Σ(suites)={suite_sum:.1f}s exceeds total={total:.1f}s — hybrid/edited result file")

    if drift:
        print(f"{subject.name}: PROVENANCE DRIFT — " + "; ".join(f"{k}: {v}" for k, v in drift.items()))
        return 1
    scope = "full" if a.full else "recall"
    print(f"{subject.name}: provenance ok ({scope}; recall_at_5 fresh={fresh_headline})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
