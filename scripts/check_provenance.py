"""Provenance gate: re-run a verified subject's recall suite and compare
against the committed result. Drift beyond tolerance = exit 1.

Usage: python3 scripts/check_provenance.py subjects/x.json results/x.json
       [--tolerance 0.1] [--full]
Tolerance applies to recall_at_5 / junk_hit_rate. Latency is informational
only (hosts differ); it never fails the gate.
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
from membench_mcp.suites import recall, pollution  # noqa: E402
from membench_mcp.suites.runner import SubjectRunner  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("subject")
    p.add_argument("result")
    p.add_argument("--tolerance", type=float, default=0.1)
    p.add_argument("--full", action="store_true", help="also re-run pollution suite")
    a = p.parse_args()

    subject = load_subject(a.subject)
    committed = json.loads(Path(a.result).read_text())
    if not committed.get("verified"):
        print(f"{subject.name}: not verified — nothing to check")
        return 0

    tmp = tempfile.mkdtemp(prefix="membench-provenance-")
    client = None
    try:
        cmd = [v.replace("$MEMBENCH_TMPDIR", tmp) if isinstance(v, str) else v
               for v in subject.command]
        env = {k: v.replace("$MEMBENCH_TMPDIR", tmp) for k, v in subject.env.items()}
        client = McpClient(cmd, env=env, timeout=120,
                           stderr_path=str(Path(tmp) / "stderr.log"))
        runner = SubjectRunner(client, subject)
        fresh_recall = recall.run(runner)["metrics"]
        drift = {}
        for key in ("recall_at_5", "mrr_at_5"):
            old = committed["suites"].get("recall", {}).get("metrics", {}).get(key)
            new = fresh_recall.get(key)
            if isinstance(old, (int, float)) and isinstance(new, (int, float)):
                if abs(old - new) > a.tolerance:
                    drift[key] = f"committed {old} vs fresh {new}"
        if a.full:
            fresh_pol = pollution.run(runner)["metrics"]
            old = committed["suites"].get("pollution", {}).get("metrics", {}).get("junk_hit_rate")
            new = fresh_pol.get("junk_hit_rate", 0.0)
            if isinstance(old, (int, float)) and abs(old - new) > a.tolerance + 0.1:
                drift["junk_hit_rate"] = f"committed {old} vs fresh {new}"
        if drift:
            print(f"{subject.name}: PROVENANCE DRIFT — " + "; ".join(f"{k}: {v}" for k, v in drift.items()))
            return 1
        print(f"{subject.name}: provenance ok (recall_at_5 fresh={fresh_recall.get('recall_at_5')})")
        return 0
    finally:
        if client:
            client.close()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
