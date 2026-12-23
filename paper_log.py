#!/usr/bin/env python3
"""
Daily paper log for the unchanged MU rule. It reads saved prices and never places an order.

  python paper_log.py add bars1.json [bars2.json ...]   log every new, complete day in these files
  python paper_log.py status                            show progress

The files are 1 minute bars saved from Alpaca (all exchanges, split adjusted). Days already in
paper_log.csv are never changed. Days with missing minutes are refused, so they can be retried.
"""
import csv, hashlib, inspect, json, sys
from datetime import date, datetime, timedelta, timezone

import delayed_paper_trader as d

SYMBOL, START = "MU", date(2026, 12, 23)       # every day before this was already used for testing
LOG = d.HERE / "paper_log.csv"
FIELDS = ["day", "time", "side", "status", "entry", "stop", "target", "exit", "exit_time", "pct", "flip_pct", "late_pct"]
FROZEN = "20f5dc67c882"


def fingerprint():
    """Changes if the rule, its settings or the way trades are graded changes."""
    parts = [json.dumps(d.RULES, sort_keys=True), str(d.DELAY_MIN)]
    parts += [inspect.getsource(f) for f in (d.signal, d.add_indicators, d.play, d.grade, d.run_day, d.close_minute)]
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:12]


def read_bars(files, now=None):
    end = (now or datetime.now(timezone.utc)) - timedelta(minutes=d.DELAY_MIN)
    raw = {}
    for f in files:
        with open(f, encoding="utf-8") as h:
            j = json.load(h)
        j = j.get("data", j)
        for x in j["bars"].get(SYMBOL, []):
            raw[x["t"]] = x
    out = []
    for x in raw.values():
        t = datetime.fromisoformat(x["t"].replace("Z", "+00:00")).astimezone(d.NY)
        if d.in_session(t) and t + timedelta(minutes=1) <= end:
            out.append({"t": t, **{k: x[k] for k in "ohlcv"}})
    return sorted(out, key=lambda b: b["t"])


def load():
    if not LOG.exists():
        return []
    with open(LOG, newline="", encoding="utf-8") as h:
        rows = list(csv.DictReader(h))
    for r in rows:
        for k in ("entry", "stop", "target", "exit", "pct", "flip_pct", "late_pct"):
            r[k] = float(r[k]) if r[k] else None
    return rows


def new_rows(bars, logged, start=None):
    start, rows, refused = start or START, [], {}
    for day, b in sorted(d.by_day(bars).items()):
        if day < start or str(day) in logged:
            continue
        need = d.close_minute(day) - 570
        if len(b) != need:
            refused[str(day)] = f"{len(b)} of {need} minutes"
            continue
        trades = d.run_day(b, SYMBOL, "paper", True)
        for t in trades or [{"side": "none", "status": "no signal"}]:
            rows.append({"day": str(day), **{k: t.get(k) for k in FIELDS[1:]}})
    return rows, refused


def status(rows):
    days = sorted({r["day"] for r in rows})
    if not days:
        return print("No days logged yet.")
    print(f"{len(days)} days logged, {days[0]} to {days[-1]}. Rule {FROZEN}.")
    w, gaps = date.fromisoformat(days[0]), []
    while str(w) < days[-1]:
        if w.weekday() < 5 and str(w) not in days:
            gaps.append(str(w))
        w += timedelta(days=1)
    if gaps:
        print("Weekdays not logged (holiday or missed):", ", ".join(gaps))
    trades = [r for r in rows if r["pct"] is not None]
    for name, key in (("Rule", "pct"), ("Coin flip", "flip_pct"), ("16 min late", "late_pct")):
        xs = [r if key != "flip_pct" else {**r, key: (r["pct"] + r[key]) / 2} for r in trades if r[key] is not None]
        s = d.stats(xs, key)
        if s:
            rng = f", 95% range {s['lo']:+.3f} to {s['hi']:+.3f}%" if s["lo"] is not None else ""
            print(f"{name:12} {s['n']} trades, won {s['win']:.0f}%, avg {s['avg']:+.3f}%{rng}")
    print(d.verdict(d.stats(trades))[0])


def main(argv):
    if fingerprint() != FROZEN:
        sys.exit(f"STOP: the rule or its grading has changed ({fingerprint()}, expected {FROZEN}). Nothing logged.")
    if argv[:1] == ["add"] and argv[1:]:
        old = load()
        rows, refused = new_rows(read_bars(argv[1:]), {r["day"] for r in old})
        if rows:
            fresh = not LOG.exists()
            with open(LOG, "a", newline="", encoding="utf-8") as h:
                w = csv.DictWriter(h, FIELDS, lineterminator="\n")
                if fresh:
                    w.writeheader()
                w.writerows(rows)
        print("Added days:", ", ".join(sorted({r["day"] for r in rows})) or "none")
        for r in rows:
            print(" ", r["day"], (r["time"] or "")[11:16], r["side"], r["status"], "" if r["pct"] is None else f"{r['pct']:+.3f}%")
        for k, v in refused.items():
            print(f"Refused {k}: {v}")
        status(load())
    elif argv == ["status"]:
        status(load())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
