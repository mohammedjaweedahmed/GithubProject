#!/usr/bin/env python3
"""
Monthly paper log for the chip demand idea (Test 18 in RESULTS.md).
Reads saved daily prices and never places an order.

  python chip_log.py check BARS.json     record this month's signal, grade finished ones
  python chip_log.py status              results so far
"""
import csv
import json
import random
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
CHECKS, RESULTS = HERE / "chip_checks.csv", HERE / "chip_results.csv"
STOCKS = "MU NVDA AMD AVGO INTC QCOM TXN LRCX AMAT KLAC MCHP".split()
LOOKBACK = HOLD = 60          # trading days
COST = 0.06                   # percent, both sides together
NEEDED, EACH_KIND = 24, 6
NY = ZoneInfo("America/New_York")


def load(path, now):
    """Daily bars as {symbol: {day: (open, close)}}, without a day that is still trading."""
    data = json.loads(Path(path).read_text())
    data = data.get("data", data)
    if data.get("next_page_token"):
        raise SystemExit("The download was cut off. Fetch it again with fewer days.")
    today, closed = str(now.date()), now.hour * 60 + now.minute >= 16 * 60 + 20
    out = {s: {b["t"][:10]: (b["o"], b["c"]) for b in bars if b["t"][:10] < today or (b["t"][:10] == today and closed)}
           for s, bars in data["bars"].items()}
    missing = [s for s in STOCKS + ["SPY", "SMH"] if not out.get(s)]
    if missing:
        raise SystemExit(f"No prices for {', '.join(missing)}. Nothing written.")
    return out


def move(bars, days, end):
    """Percent gain over LOOKBACK trading days up to the close of days[end]."""
    return (bars[days[end]][1] / bars[days[end - LOOKBACK]][1] - 1) * 100


def read(path):
    return list(csv.DictReader(path.open())) if path.exists() else []


def add(path, rows):
    if rows:
        new = not path.exists()
        with path.open("a", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
            if new:
                w.writeheader()
            w.writerows(rows)


def check(path, now=None):
    now = now or datetime.now(NY)
    bars = load(path, now)
    days = sorted(bars["SPY"])
    if (now.date() - datetime.fromisoformat(days[-1]).date()).days > 5:
        raise SystemExit(f"Prices are old (last day {days[-1]}). Nothing written.")
    if len(days) <= LOOKBACK or any(days[i] not in bars["SMH"] for i in (-1, -1 - LOOKBACK)):
        raise SystemExit("Not enough price history. Nothing written.")
    done = read(CHECKS)
    if any(r["checked"][:7] == str(now.date())[:7] for r in done):
        print("This month is already recorded.")
    else:
        smh, spy = move(bars["SMH"], days, len(days) - 1), move(bars["SPY"], days, len(days) - 1)
        row = {"checked": now.strftime("%Y-%m-%d %H:%M"), "signal_day": days[-1], "smh_60d_pct": f"{smh:.2f}",
               "spy_60d_pct": f"{spy:.2f}", "signal": "on" if smh > spy else "off"}
        add(CHECKS, [row])
        print(f"Signal {row['signal'].upper()} on {days[-1]}: SMH {smh:+.2f}%, SPY {spy:+.2f}% over {LOOKBACK} trading days.")
    graded = {r["signal_day"] for r in read(RESULTS)}
    for c in read(CHECKS):
        if c["signal_day"] in graded:
            continue
        if c["signal_day"] not in days:
            print(f"{c['signal_day']}: not in this download, fetch from an earlier date.")
            continue
        i = days.index(c["signal_day"]) + 1
        last = min(i + HOLD, len(days) - 1)
        if i >= len(days):
            print(f"{c['signal_day']} ({c['signal']}): starts at the next open.")
            continue
        finished = i + HOLD < len(days)
        def gain(s):
            b = bars[s]
            if days[i] not in b or days[last] not in b:
                return None
            return (b[days[last]][0 if finished else 1] / b[days[i]][0] - 1) * 100 - COST
        got = {s: gain(s) for s in STOCKS + ["SPY"]}
        if None in got.values():
            print(f"{c['signal_day']}: prices missing for {[s for s, v in got.items() if v is None]}, not graded.")
            continue
        avg = sum(got[s] for s in STOCKS) / len(STOCKS)
        print(f"{c['signal_day']} ({c['signal']}): {'FINISHED' if finished else f'day {last - i + 1} of {HOLD}'}, "
              f"chip stocks {avg:+.2f}%, SPY {got['SPY']:+.2f}%, MU {got['MU']:+.2f}%")
        if finished:
            add(RESULTS, [{"signal_day": c["signal_day"], "signal": c["signal"], "bought": days[i], "sold": days[last],
                           "chips_pct": f"{avg:.3f}", **{f"{s}_pct": f"{got[s]:.3f}" for s in ["SPY"] + STOCKS}}])


def extra(rows):
    return [float(r["chips_pct"]) - float(r["SPY_pct"]) for r in rows]


def status():
    rows = read(RESULTS)
    kinds = {k: extra([r for r in rows if r["signal"] == k]) for k in ("on", "off")}
    print(f"{len(read(CHECKS))} checks recorded, {len(rows)} finished.")
    for k, x in kinds.items():
        if x:
            print(f"Signal {k}: {len(x)} checks, chip stocks beat SPY by {sum(x) / len(x):+.2f}% on average")
    if len(rows) < NEEDED:
        print(f"Too early to judge: {len(rows)} of {NEEDED} finished checks.")
        return None
    rows = rows[:NEEDED]
    on, off = (extra([r for r in rows if r["signal"] == k]) for k in ("on", "off"))
    if min(len(on), len(off)) < EACH_KIND:
        print("RESULT: not enough checks of both kinds.")
        return None
    rng, means = random.Random(7), []
    while len(means) < 5000:
        pick = [rows[(s + j) % NEEDED] for s in rng.choices(range(NEEDED), k=NEEDED // 3) for j in range(3)]
        x = extra([r for r in pick if r["signal"] == "on"])
        if x:
            means.append(sum(x) / len(x))
    means.sort()
    lo, hi = means[125], means[4874]
    ok = lo > 0 and sum(on) / len(on) > sum(off) / len(off)
    print(f"RESULT: {'PASS' if ok else 'FAIL'}, signal months against SPY 95% range {lo:+.2f} to {hi:+.2f}%")
    return ok


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"] and len(sys.argv) == 3:
        check(sys.argv[2])
    elif sys.argv[1:] == ["status"]:
        status()
    else:
        print(__doc__)
