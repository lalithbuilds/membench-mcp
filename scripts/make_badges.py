"""Generate earned badges (SVG) per subject from real result JSONs.

Thin wrapper over membench_mcp.badge — the canonical implementation lives in
the package so `membench badge` and this script can never drift.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from membench_mcp.badge import badge_for_result


def main() -> int:
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "site/badges")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted(Path("results").glob("*.json")):
        try:
            d = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
        svg = badge_for_result(d)
        if svg is None:
            continue
        (out_dir / f"{d['subject']}.svg").write_text(svg)
        r = d.get("suites", {}).get("recall", {}).get("metrics", {})
        rows.append(d["subject"])
        print(f"badge: {d['subject']}")
    print(f"{len(rows)} badges in {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
