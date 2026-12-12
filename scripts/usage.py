#!/usr/bin/env python3
"""cc-usage - report Claude Code token spend + 5h window headroom from local transcripts."""
import json
import glob
import os
import sys
import time
from datetime import datetime, timezone, timedelta

PROJ = os.path.expanduser("~/.claude/projects")
PRICE = {  # $/Mtok in, out
    "opus": (15.0, 75.0),
    "sonnet": (3.0, 15.0),
    "haiku": (1.0, 5.0),
}


def price(model):
    m = (model or "").lower()
    for k, v in PRICE.items():
        if k in m:
            return v
    return (3.0, 15.0)


def rows(since):
    for path in glob.glob(os.path.join(PROJ, "**", "*.jsonl"), recursive=True):
        try:
            if os.path.getmtime(path) < since.timestamp():
                continue
            proj = os.path.basename(os.path.dirname(path)).replace("-Users-", "")
            for line in open(path, "r", errors="ignore"):
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                u = (d.get("message") or {}).get("usage")
                ts = d.get("timestamp")
                if not u or not ts:
                    continue
                t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                if t < since:
                    continue
                yield t, proj, (d.get("message") or {}).get("model"), u
        except OSError:
            continue


def main():
    window = timedelta(hours=5)
    now = datetime.now(timezone.utc)
    cut = now - window
    tot = {"in": 0, "cache_w": 0, "cache_r": 0, "out": 0}
    per = {}
    n = 0
    for _t, proj, model, u in rows(cut):
        n += 1
        tin = u.get("input_tokens", 0)
        cw = u.get("cache_creation_input_tokens", 0)
        cr = u.get("cache_read_input_tokens", 0)
        out = u.get("output_tokens", 0)
        tot["in"] += tin
        tot["cache_w"] += cw
        tot["cache_r"] += cr
        tot["out"] += out
        pin, pout = price(model)
        cost = ((tin + cw * 1.25 + cr * 0.1) * pin + out * pout) / 1_000_000
        p = per.setdefault(proj, [0, 0.0])
        p[0] += tin + cw + cr + out
        p[1] += cost

    billed = tot["in"] + tot["cache_w"] + tot["out"] + tot["cache_r"] * 0.1
    pct = min(billed / 3_000_000 * 100, 100) if billed else 0
    bar = "#" * int(pct / 4)
    print(f"cc-usage  window: last 5h  msgs: {n}  {now:%H:%M}Z")
    print(f"  in {tot['in']:,}  cache-w {tot['cache_w']:,}  cache-r {tot['cache_r']:,}  out {tot['out']:,}")
    print(f"  [{bar:<25}] {pct:4.1f}% of 5h token budget (est)")
    if per:
        print("  top burners:")
        for proj, (tok, cost) in sorted(per.items(), key=lambda kv: -kv[1][1])[:5]:
            print(f"    {tok:>10,} tok  ~${cost:6.3f}  {proj[:60]}")
    if pct > 70:
        print("  ! over 70% - pace yourself, next reset rolls off your oldest tokens")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
    else:
        main()
