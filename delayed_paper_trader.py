#!/usr/bin/env python3
"""
Delayed-clock paper trader. Paper only: it reads market data and never places an order.

  python delayed_paper_trader.py demo                    fake data, no keys needed
  python delayed_paper_trader.py replay MU --days 30     past days, graded immediately
  python delayed_paper_trader.py live MU                 today, running 16 minutes behind
  python delayed_paper_trader.py log MU long --stop 98 --target 104 --note "GEX put wall"
  python delayed_paper_trader.py report                  rebuild report.html

Keys go in a file named .env beside this script:
  APCA_API_KEY_ID=...
  APCA_API_SECRET_KEY=...
"""
import argparse, hashlib, html, json, math, os, random, sys, time
import urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    NY = ZoneInfo("America/New_York")
except ZoneInfoNotFoundError:
    sys.exit("Time zone data is missing. Run:  python -m pip install tzdata")

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- settings
# Changing any of these starts a NEW rule id, so old and new results never mix.
RULES = {
    "start_after_min": 30,     # ignore the first 30 minutes
    "stop_atr": 4.0,           # stop distance = 4 x average 1-minute range
    "target_r": 1.5,           # target = 1.5 x the stop distance
    "max_hold_min": 60,        # close after an hour
    "max_trades_day": 3,
    "cost_pct_side": 0.03,     # spread + slippage per side, in percent of price
}
DELAY_MIN = 16                 # free data must be at least 15 minutes old; 1 spare


def signal(bars, i):
    """YOUR RULE. Return 'long', 'short' or None using bars[0..i] only.

    Starter rule: price crosses VWAP in the direction of the short-term trend.
    It is an example to test, not a proven strategy.
    """
    b, p = bars[i], bars[i - 1]
    if p["c"] <= p["vwap"] and b["c"] > b["vwap"] and b["ema9"] > b["ema21"]:
        return "long"
    if p["c"] >= p["vwap"] and b["c"] < b["vwap"] and b["ema9"] < b["ema21"]:
        return "short"
    return None


def rule_id():
    code = signal.__code__
    raw = json.dumps(RULES, sort_keys=True) + code.co_code.hex() + repr(code.co_consts[1:]) + repr(code.co_names)
    return hashlib.sha256(raw.encode()).hexdigest()[:6]


# ---------------------------------------------------------------- data
def load_keys():
    f = HERE / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))
    k, s = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not k or not s:
        sys.exit("Alpaca keys not found. Put them in .env beside this script (see the top of the file).")
    return {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s}


def fetch(symbol, start, end):
    """1-minute bars from Alpaca, regular session only. Never asks for data newer than the delay."""
    end = min(end, datetime.now(timezone.utc) - timedelta(minutes=DELAY_MIN))
    if end <= start:
        return []
    headers, out, token = load_keys(), [], None
    while True:
        q = {"timeframe": "1Min", "feed": "sip", "adjustment": "split", "limit": 10000,
             "start": start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "end": end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        if token:
            q["page_token"] = token
        url = f"https://data.alpaca.markets/v2/stocks/{urllib.parse.quote(symbol)}/bars?{urllib.parse.urlencode(q)}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:200]
            if e.code in (400, 401, 403, 422):
                sys.exit(f"Alpaca refused the request ({e.code}): {msg}")
            raise
        for x in d.get("bars") or []:
            t = datetime.fromisoformat(x["t"].replace("Z", "+00:00")).astimezone(NY)
            # a bar is usable only once its whole minute has finished
            if in_session(t) and t + timedelta(minutes=1) <= end:
                out.append({"t": t, "o": x["o"], "h": x["h"], "l": x["l"], "c": x["c"], "v": x["v"]})
        token = d.get("next_page_token")
        if not token:
            return out


def close_minute(d):
    """Market close in minutes after midnight. Handles the usual 1 pm early closes."""
    thanksgiving = date(d.year, 11, 1)
    thanksgiving += timedelta(days=(3 - thanksgiving.weekday()) % 7 + 21)
    early = (d.month, d.day) in ((12, 24), (7, 3)) or d == thanksgiving + timedelta(days=1)
    return 13 * 60 if early else 16 * 60


def in_session(t):
    return t.weekday() < 5 and 570 <= t.hour * 60 + t.minute < close_minute(t.date())


def by_day(bars):
    days = {}
    for b in bars:
        days.setdefault(b["t"].date(), []).append(b)
    for day in days.values():
        add_indicators(day)
    return days


def add_indicators(bars):
    pv = vol = 0.0
    e9 = e21 = bars[0]["c"]
    atr, prev = bars[0]["h"] - bars[0]["l"], bars[0]["c"]
    for b in bars:
        pv += (b["h"] + b["l"] + b["c"]) / 3 * b["v"]
        vol += b["v"]
        e9 += (b["c"] - e9) * 2 / 10
        e21 += (b["c"] - e21) * 2 / 22
        tr = max(b["h"], prev) - min(b["l"], prev)
        atr += (tr - atr) / 14
        prev = b["c"]
        b.update(vwap=pv / vol if vol else b["c"], ema9=e9, ema21=e21, atr=atr)


# ---------------------------------------------------------------- paper fills and grading
def play(bars, i0, side, stop, target, day_done):
    """Enter at the open of bar i0. Returns (status, exit_index, entry, exit, pct after costs)."""
    s = 1 if side == "long" else -1
    entry = bars[i0]["o"]
    if (entry - stop) * s <= 0 or (target - entry) * s <= 0:
        return ("missed", i0, entry, entry, None)      # price already passed the stop or target
    limit = bars[i0]["t"] + timedelta(minutes=RULES["max_hold_min"])

    def done(status, j, px):
        return (status, j, entry, px, (px - entry) * s / entry * 100 - 2 * RULES["cost_pct_side"])

    for j in range(i0, len(bars)):
        b = bars[j]
        if j > i0 and b["t"] >= limit:
            return done("time", j, b["o"])
        if j > i0 and (b["o"] - stop) * s <= 0:
            return done("stop", j, b["o"])             # gapped through the stop: take the worse price
        if (b["l"] if s > 0 else b["h"]) * s <= stop * s:
            return done("stop", j, stop)               # stop and target in one bar counts as a stop
        if (b["h"] if s > 0 else b["l"]) * s >= target * s:
            return done("target", j, target)
    if day_done:
        return done("close", len(bars) - 1, bars[-1]["c"])
    return ("open", len(bars) - 1, entry, bars[-1]["c"], None)


def grade(bars, i, side, stop, target, symbol, source, day_done, note=""):
    """Grade a signal seen when bar i finished. Entry is the NEXT bar, so there is no peeking."""
    if i + 1 >= len(bars):
        return None
    st, j, entry, exit_, pct = play(bars, i + 1, side, stop, target, day_done)
    if st == "missed":
        return {"id": f"{source}-{symbol}-{bars[i]['t']:%Y%m%d%H%M}", "source": source, "symbol": symbol,
                "time": bars[i]["t"].isoformat(), "side": side, "status": "missed", "entry": entry,
                "stop": stop, "target": target, "exit": None, "exit_time": None, "pct": None,
                "flip_pct": None, "late_pct": None, "late_status": None, "note": note, "_exit": i + 1}
    # Coin-flip benchmark: the same moment and distances, opposite direction.
    other = "short" if side == "long" else "long"
    f = play(bars, i + 1, other, 2 * entry - stop, 2 * entry - target, day_done)
    # Late test: the entry you would really get by acting on a delayed alert.
    late_t = bars[i]["t"] + timedelta(minutes=1 + DELAY_MIN)
    k = next((n for n in range(i + 1, len(bars)) if bars[n]["t"] >= late_t), None)
    if k is not None:
        lt = play(bars, k, side, stop, target, day_done)
        late_status, late_pct = lt[0], lt[4]
    else:
        late_status, late_pct = ("missed" if day_done else "open"), None
    return {"id": f"{source}-{symbol}-{bars[i]['t']:%Y%m%d%H%M}", "source": source, "symbol": symbol,
            "time": bars[i]["t"].isoformat(), "side": side, "status": st, "entry": entry, "stop": stop,
            "target": target, "exit": None if st == "open" else exit_,
            "exit_time": None if st == "open" else bars[j]["t"].isoformat(), "pct": pct,
            "flip_pct": f[4], "late_pct": late_pct, "late_status": late_status, "note": note, "_exit": j}


def run_day(bars, symbol, source, day_done):
    trades, i = [], 1
    while i < len(bars) - 1 and len(trades) < RULES["max_trades_day"]:
        mins = bars[i]["t"].hour * 60 + bars[i]["t"].minute - 570
        left = close_minute(bars[i]["t"].date()) - 570 - mins
        side = signal(bars, i) if mins >= RULES["start_after_min"] and left > 15 else None
        if side and bars[i]["atr"] > 0:
            s = 1 if side == "long" else -1
            dist = RULES["stop_atr"] * bars[i]["atr"]
            px = bars[i]["c"]
            t = grade(bars, i, side, px - s * dist, px + s * dist * RULES["target_r"], symbol, source, day_done)
            if t:
                trades.append(t)
                if t["status"] == "open":
                    break
                i = max(i + 1, t["_exit"])
                continue
        i += 1
    return trades


# ---------------------------------------------------------------- storage
def store(name):
    return HERE / name


def load(name):
    f = store(name)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def save(name, rows):
    tmp = store(name + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    tmp.replace(store(name))


def merge(name, new, rid):
    rows = {(r["rule"], r["id"]): r for r in load(name)}
    for t in new:
        t = {k: v for k, v in t.items() if not k.startswith("_")}
        t["rule"] = "manual" if t["source"] == "manual" else rid
        rows[(t["rule"], t["id"])] = t
    out = sorted(rows.values(), key=lambda r: r["time"])
    save(name, out)
    return out


# ---------------------------------------------------------------- statistics
def stats(rows, key="pct"):
    vals = [(r["time"][:10], r[key]) for r in rows if r.get(key) is not None]
    if not vals:
        return None
    xs = [v for _, v in vals]
    n, mean = len(xs), sum(xs) / len(xs)
    wins, losses = [x for x in xs if x > 0], [x for x in xs if x <= 0]
    days = {}
    for d, v in vals:
        days.setdefault(d, []).append(v)
    lo = hi = None
    if len(days) >= 5:   # resample whole days, because trades on one day are related
        rng, groups, means = random.Random(7), [(sum(g), len(g)) for g in days.values()], []
        for _ in range(2000):
            pick = rng.choices(groups, k=len(groups))
            means.append(sum(p[0] for p in pick) / sum(p[1] for p in pick))
        means.sort()
        lo, hi = means[50], means[1949]
    return {"n": n, "days": len(days), "avg": mean, "win": len(wins) / n * 100,
            "avg_win": sum(wins) / len(wins) if wins else 0, "avg_loss": sum(losses) / len(losses) if losses else 0,
            "lo": lo, "hi": hi}


def verdict(st):
    if not st:
        return "No finished trades yet", "wait"
    if st["n"] < 100 or st["days"] < 20:
        return f"Too early to judge: {st['n']} finished trades over {st['days']} days. Aim for 100 trades and 20 days.", "wait"
    if st["lo"] > 0:
        return "Profitable in this test. Now confirm it on new days without changing the rule.", "good"
    if st["hi"] < 0:
        return "Losing after costs. Do not trade this rule.", "bad"
    return "No proven edge. The result could be luck.", "wait"


# ---------------------------------------------------------------- report page
CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#17202b;--dim:#5c6877;--line:#dde2e8;--good:#0b7a4b;--bad:#b3261e;--wait:#8a5a00;--price:#2a62c9}
@media(prefers-color-scheme:dark){:root{--bg:#10151b;--card:#19212a;--ink:#e8edf2;--dim:#9aa7b5;--line:#2c3742;--good:#4cc38a;--bad:#ff8a80;--wait:#e8b04a;--price:#7da7f5}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:20px 16px 48px}h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:28px 0 8px}
p{margin:4px 0}.dim{color:var(--dim);font-size:14px}.good{color:var(--good)}.bad{color:var(--bad)}.wait{color:var(--wait)}
.banner{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:16px 0;font-weight:600}
.scroll{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:8px 12px;text-align:right;white-space:nowrap;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}th{color:var(--dim);font-weight:600}tr:last-child td{border-bottom:0}
svg{display:block;width:100%;height:auto}
"""


def pc(x):
    return "-" if x is None else f'<span class="{"good" if x > 0 else "bad" if x < 0 else ""}">{x:+.3f}%</span>'


def chart(bars, trades):
    if len(bars) < 2:
        return ""
    W, H, L, R, T, B = 960, 280, 12, 70, 14, 26
    lo, hi = min(b["l"] for b in bars), max(b["h"] for b in bars)
    span = (hi - lo) or 1
    t0 = bars[0]["t"]
    total = max((bars[-1]["t"] - t0).total_seconds(), 1)
    X = lambda t: L + (t - t0).total_seconds() / total * (W - L - R)
    Y = lambda p: T + (hi - p) / span * (H - T - B)
    pts = " ".join(f"{X(b['t']):.1f},{Y(b['c']):.1f}" for b in bars)
    vw = " ".join(f"{X(b['t']):.1f},{Y(b['vwap']):.1f}" for b in bars)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Price and VWAP with paper entries">',
         f'<polyline points="{vw}" fill="none" stroke="var(--dim)" stroke-dasharray="4 4"/>',
         f'<polyline points="{pts}" fill="none" stroke="var(--price)" stroke-width="2"/>']
    for p in (hi, (hi + lo) / 2, lo):
        s.append(f'<text x="{W-R+8}" y="{Y(p)+4:.0f}" font-size="12" fill="var(--dim)">{p:.2f}</text>')
    for b, a in ((bars[0], "start"), (bars[-1], "end")):
        s.append(f'<text x="{X(b["t"]):.0f}" y="{H-6}" font-size="12" text-anchor="{a}" fill="var(--dim)">{b["t"]:%H:%M} ET</text>')
    for tr in trades:
        t = datetime.fromisoformat(tr["time"]).astimezone(NY)
        if not t0 <= t <= bars[-1]["t"]:
            continue
        x, y, d = X(t), Y(tr["entry"]), 1 if tr["side"] == "long" else -1
        c = "var(--good)" if (tr["pct"] or 0) > 0 else "var(--bad)" if (tr["pct"] or 0) < 0 else "var(--wait)"
        s.append(f'<path d="M{x:.1f} {y+4*d:.1f}l-7 {12*d}h14z" fill="{c}"/>')
    return '<div class="scroll">' + "".join(s) + '</svg></div><p class="dim">Solid: price. Dashed: VWAP. ' \
           'Triangle up: long. Triangle down: short. Green won, red lost, amber is open.</p>'


def report(name, rid, title, bars=None, refresh=False, clock=None):
    rows = load(name)
    out = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'{"<meta http-equiv=refresh content=30>" if refresh else ""}<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>'
           f'<h1>{html.escape(title)}</h1>']
    if clock:
        out.append(f'<p>Software clock <b>{clock:%H:%M} ET</b>. Real market time {clock + timedelta(minutes=DELAY_MIN):%H:%M} ET, '
                   f'{DELAY_MIN} minutes ahead.</p>')
    out.append('<p class="dim">Paper trades only. Percentages are the move in the stock after costs, not option profit.</p>')
    if bars:
        out.append(chart(bars, [r for r in rows if r["rule"] in (rid, "manual") and r["status"] != "missed"]))
    groups = [(f"Automatic rule {rid}", [r for r in rows if r["rule"] == rid]),
              ("Signals you logged", [r for r in rows if r["rule"] == "manual"])]
    for label, g in groups:
        if not g:
            continue
        st = stats(g)
        msg, cls = verdict(st)
        out.append(f'<h2>{label}</h2><div class="banner {cls}">{msg}</div>')
        fin = [r for r in g if r["pct"] is not None]
        ds = sorted({r["time"][:10] for r in fin})
        cut = ds[int(len(ds) * .7)] if len(ds) >= 10 else None
        coin = [{"time": r["time"], "pct": (r["pct"] + r["flip_pct"]) / 2} for r in fin if r["flip_pct"] is not None]
        lines = [("All trades, on the delayed clock", st), ("Same moments, coin-flip direction", stats(coin)),
                 (f"Entered {DELAY_MIN} min late (real-life test)", stats(g, "late_pct"))]
        if cut:
            lines += [("First 70% of days (for tuning)", stats([r for r in fin if r["time"][:10] < cut])),
                      ("Last 30% of days (the honest check)", stats([r for r in fin if r["time"][:10] >= cut]))]
        out.append('<div class="scroll"><table><tr><th>Test</th><th>Trades</th><th>Won</th><th>Avg win</th><th>Avg loss</th>'
                   '<th>Avg per trade</th><th>Likely range (95%)</th></tr>')
        for lab, s in lines:
            if s:
                rg = f"{s['lo']:+.3f} to {s['hi']:+.3f}%" if s["lo"] is not None else "needs 5 days"
                out.append(f"<tr><td>{lab}</td><td>{s['n']}</td><td>{s['win']:.0f}%</td><td>{pc(s['avg_win'])}</td>"
                           f"<td>{pc(s['avg_loss'])}</td><td>{pc(s['avg'])}</td><td>{rg}</td></tr>")
        out.append("</table></div>")
        late = sum(r["late_status"] == "missed" for r in g)
        out.append(f'<p class="dim">{late} of {len(g)} signals could not be entered {DELAY_MIN} minutes late, because price had already '
                   'passed the stop or target, or the day had ended.</p>')
        out.append('<h2>Latest signals</h2><div class="scroll"><table><tr><th>Signal time (ET)</th><th>Stock</th><th>Side</th><th>Entry</th>'
                   '<th>Stop</th><th>Target</th><th>Exit</th><th>Result</th><th>After costs</th><th>If late</th><th>Note</th></tr>')
        for r in reversed(g[-40:]):
            ex = f"{r['exit']:.2f}" if r["exit"] is not None else "-"
            lt = pc(r["late_pct"]) if r["late_pct"] is not None else (r["late_status"] or "-")
            out.append(f"<tr><td>{r['time'][:16].replace('T', ' ')}</td><td>{html.escape(r['symbol'])}</td><td>{r['side']}</td>"
                       f"<td>{r['entry']:.2f}</td><td>{r['stop']:.2f}</td><td>{r['target']:.2f}</td><td>{ex}</td><td>{r['status']}</td>"
                       f"<td>{pc(r['pct'])}</td><td>{lt}</td><td>{html.escape(r.get('note') or '')}</td></tr>")
        out.append("</table></div>")
    out.append("</main></body></html>")
    f = store("report_demo.html" if name == "trades_demo.json" else "report.html" if name == "trades_live.json" else "report_replay.html")
    f.write_text("".join(out), encoding="utf-8")
    return f, rows


def summary(rows, rid):
    g = [r for r in rows if r["rule"] == rid]
    for lab, key in (("on delayed clock", "pct"), (f"{DELAY_MIN} min late", "late_pct")):
        s = stats(g, key)
        if s:
            print(f"  {lab:18} {s['n']:4} trades  {s['win']:.0f}% won  average {s['avg']:+.3f}% per trade")
    print("  " + verdict(stats(g))[0])


# ---------------------------------------------------------------- commands
def fake_bars(days=60, seed=11):
    """Pure random prices. An honest tester must find no edge here."""
    rng, out, px, d = random.Random(seed), [], 100.0, date(2026, 6, 1)
    while days:
        if d.weekday() < 5:
            t = datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY)
            while in_session(t):
                o = px
                path = [o]
                for _ in range(12):
                    path.append(path[-1] * math.exp(rng.gauss(0, 0.0002)))
                px = path[-1]
                out.append({"t": t, "o": o, "h": max(path), "l": min(path), "c": px, "v": rng.randint(5000, 50000)})
                t += timedelta(minutes=1)
            days -= 1
        d += timedelta(days=1)
    return out


def cmd_history(name, title, symbol, bars, source):
    rid = rule_id()
    days = by_day(bars)
    trades = [t for day in days.values() for t in run_day(day, symbol, source, True)]
    rows = [r for r in load(name) if not (r["rule"] == rid and r["symbol"] == symbol)]
    save(name, rows)
    merge(name, trades, rid)
    f, rows = report(name, rid, title, bars=list(days.values())[-1])
    print(f"{len(days)} days, rule {rid}")
    summary(rows, rid)
    print(f"Report: {f}")


def cmd_replay(a):
    now = datetime.now(NY)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    bars = fetch(a.symbol, today - timedelta(days=a.days), today)
    if not bars:
        sys.exit("No bars came back. Check the symbol and try more days.")
    store("trades_replay.json").unlink(missing_ok=True)      # one symbol and period per replay report
    cmd_history("trades_replay.json", f"Replay: {a.symbol}", a.symbol, bars, "replay")


def grade_manual(symbol, day_bars, day_done):
    """Grade signals logged by hand, using the delayed bar they were stamped with."""
    out = []
    for m in load("manual_signals.json"):
        t = datetime.fromisoformat(m["time"]).astimezone(NY)
        if m["symbol"] != symbol or t.date() != day_bars[0]["t"].date():
            continue
        i = max((n for n, b in enumerate(day_bars) if b["t"] <= t), default=None)
        if i is None:
            continue
        g = grade(day_bars, i, m["side"], m["stop"], m["target"], symbol, "manual", day_done, m.get("note", ""))
        if g:
            g["id"], g["time"] = m["id"], m["time"]
            out.append(g)
    return out


def refresh_live(symbol, start, clock):
    """Grade every day from start to the delayed clock. Safe to repeat."""
    rid, bars, new = rule_id(), fetch(symbol, start, clock), []
    days = by_day(bars)
    for d, day in days.items():
        done = clock >= datetime(d.year, d.month, d.day, tzinfo=NY) + timedelta(minutes=close_minute(d))
        new += run_day(day, symbol, "live", done) + grade_manual(symbol, day, done)
    merge("trades_live.json", new, rid)
    return rid, (list(days.values())[-1] if days else None)


def cmd_live(a):
    print(f"Paper only. Watching {a.symbol}, {DELAY_MIN} minutes behind the market. Press Ctrl+C to stop.")
    print("Run this on each day you want counted. Restarting on the same day is safe.")
    seen, opened = {}, False
    # reach back a few days on the first pass, so trades left open last time get finished
    unfinished = [r["time"] for r in load("trades_live.json") if r["symbol"] == a.symbol and "open" in (r["status"], r["late_status"])]
    unfinished += [m["time"] for m in load("manual_signals.json") if m["symbol"] == a.symbol
                   and not any(r["id"] == m["id"] for r in load("trades_live.json"))]
    first = min((datetime.fromisoformat(x).astimezone(NY) for x in unfinished), default=None)
    while True:
        clock = datetime.now(NY) - timedelta(minutes=DELAY_MIN)
        start = clock.replace(hour=0, minute=0, second=0, microsecond=0)
        if first:
            start = min(start, first.replace(hour=0, minute=0, second=0, microsecond=0))
        try:
            rid, day = refresh_live(a.symbol, start, clock)
            first = None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            print(f"  connection problem, will retry: {e}")
            time.sleep(30)
            continue
        f, rows = report("trades_live.json", rid, f"Delayed paper trading: {a.symbol}", day, True, clock)
        if not opened:
            print(f"Open this page, it refreshes by itself: {f}")
            opened = True
        for r in rows:
            if r["symbol"] == a.symbol and r["rule"] in (rid, "manual") and seen.get(r["id"]) != r["status"]:
                if r["time"][:10] == f"{clock:%Y-%m-%d}":
                    res = f"{r['pct']:+.3f}%" if r["pct"] is not None else ""
                    print(f"  {r['time'][11:16]} ET {r['side']:5} entry {r['entry']:.2f} stop {r['stop']:.2f} target {r['target']:.2f}  {r['status']} {res}")
                seen[r["id"]] = r["status"]
        if clock.weekday() >= 5 or clock.hour * 60 + clock.minute >= close_minute(clock.date()) + 1:
            print("The delayed session is over.")
            summary(rows, rid)
            return
        time.sleep(60)


def cmd_log(a):
    clock = datetime.now(NY) - timedelta(minutes=DELAY_MIN)
    if not in_session(clock):
        sys.exit("The delayed clock is outside market hours, so nothing was logged.")
    if (a.target - a.stop) * (1 if a.side == "long" else -1) <= 0:
        sys.exit("For a long, the target must be above the stop. For a short, below it.")
    # stamp the last FINISHED delayed minute; entry is the minute after it
    t = clock.replace(second=0, microsecond=0) - timedelta(minutes=1)
    rows = load("manual_signals.json")
    rows.append({"id": f"manual-{a.symbol}-{datetime.now(timezone.utc):%Y%m%d%H%M%S}", "symbol": a.symbol, "time": t.isoformat(),
                 "side": a.side, "stop": a.stop, "target": a.target, "note": a.note})
    save("manual_signals.json", rows)
    print(f"Logged {a.side} {a.symbol} at software clock {clock:%H:%M} ET. Keep 'live {a.symbol}' running to grade it.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("demo")
    s.add_parser("report")
    r = s.add_parser("replay"); r.add_argument("symbol", type=str.upper); r.add_argument("--days", type=int, default=30)
    l = s.add_parser("live"); l.add_argument("symbol", type=str.upper)
    g = s.add_parser("log"); g.add_argument("symbol", type=str.upper); g.add_argument("side", choices=["long", "short"])
    g.add_argument("--stop", type=float, required=True); g.add_argument("--target", type=float, required=True)
    g.add_argument("--note", default="")
    a = p.parse_args()
    if a.cmd == "demo":
        store("trades_demo.json").unlink(missing_ok=True)
        cmd_history("trades_demo.json", "Demo: random fake prices", "FAKE", fake_bars(), "demo")
    elif a.cmd == "replay":
        cmd_replay(a)
    elif a.cmd == "live":
        cmd_live(a)
    elif a.cmd == "log":
        cmd_log(a)
    else:
        print(f"Report: {report('trades_live.json', rule_id(), 'Delayed paper trading')[0]}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. Results are saved.")
