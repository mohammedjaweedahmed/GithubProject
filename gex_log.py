#!/usr/bin/env python3
"""
Daily test of Edge GEX Lab's own trade ideas on 11 stocks. Signals only: it never places an order.

  python gex_log.py ideas FILES...            morning: write today's ideas to gex_ideas.csv
  python gex_log.py grade BARS.json...        evening: grade ungraded ideas into gex_trades.csv
  python gex_log.py status                    show progress

It runs the unchanged code of github.com/simonro/Edge-GEX-Lab (MIT licence) at one fixed version, fed
with saved Alpaca files instead of live requests. Rows already written are never changed.
The full plan and pass mark are in RESULTS.md, Test 15.
"""
import csv, dataclasses, hashlib, inspect, json, os, subprocess, sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import delayed_paper_trader as d

SYMBOLS = ["MU", "AAPL", "NVDA", "TSLA", "AMD", "AMZN", "MSFT", "META", "GOOGL", "NFLX", "AVGO"]
START = date(2026, 12, 23)
GEX_DIR = Path(os.environ.get("GEX_DIR", "/home/user/simonro/Edge-GEX-Lab"))
GEX_COMMIT = "d606559727fe22b80d2abaa6ad551ba72f22af45"
IDEAS, TRADES, DAYS = d.HERE / "gex_ideas.csv", d.HERE / "gex_trades.csv", d.HERE / "market_days.csv"
IDEA_FIELDS = ["day", "symbol", "made_at", "as_of", "spot", "environment", "idea", "side", "zone_low", "zone_high",
               "stop", "target", "note"]
TRADE_FIELDS = ["day", "symbol", "idea", "time", "side", "status", "entry", "stop", "target", "exit", "exit_time",
                "pct", "flip_pct", "late_pct"]
FIRST_SIGNAL = time(11, 0)         # no trade before this, so ideas are always saved first
MIN_MINUTES = 0.97                 # a day needs at least this share of its 1 minute bars
FROZEN = "9a83252d7f86"


def fingerprint():
    """Changes if the grading or this file's trade rules change."""
    parts = [json.dumps(d.RULES, sort_keys=True), str(d.DELAY_MIN), GEX_COMMIT, str(FIRST_SIGNAL), str(MIN_MINUTES)]
    parts += [inspect.getsource(f) for f in (d.play, d.grade, d.close_minute, find_signal, grade_idea, make_map, idea_rows)]
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:12]


# ---------------------------------------------------------------- saved Alpaca files
def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def read_files(files):
    """Sort saved files by what they hold. A cut off download is refused."""
    out = {"contracts": {}, "chains": {}, "daily": {}, "daily_raw": {}, "minute": {}}
    pages = {}
    for f in files:
        with open(f, encoding="utf-8") as h:
            j = json.load(h)
        j = j.get("data", j)
        if "option_contracts" in j:
            for r in j["option_contracts"]:
                out["contracts"].setdefault(r["underlying_symbol"], {})[r["symbol"]] = r
            if j.get("next_page_token"):
                pages["contracts"] = pages.get("contracts", 0) + 1
            else:
                pages["contracts_end"] = True
        elif "snapshots" in j:
            for k, v in j["snapshots"].items():
                out["chains"].setdefault(k[:-15], {})[k] = v
            sym = next(iter(j["snapshots"]), "x" * 16)[:-15]
            pages[sym] = pages.get(sym, False) or not j.get("next_page_token")
        elif "bars" in j:
            if j.get("next_page_token"):
                sys.exit(f"STOP: {f} is cut off. Fetch the rest.")
            for sym, bars in j["bars"].items():
                for b in bars:
                    # Daily bars are stamped midnight New York time.
                    daily = ts(b["t"]).astimezone(d.NY).time() == time(0, 0)
                    kind = "daily" if daily else "minute"
                    if daily and b["t"] in out["daily"].get(sym, {}):
                        old = out["daily"][sym][b["t"]]
                        if old["c"] != b["c"]:
                            sys.exit(f"STOP: {sym} has two different daily bars for {b['t']} (a split?). Nothing written.")
                    out[kind].setdefault(sym, {})[b["t"]] = b
    if pages.pop("contracts", 0) and not pages.pop("contracts_end", False):
        sys.exit("STOP: the contract list is cut off. Fetch the next page.")
    pages.pop("contracts_end", None)
    cut = [k for k, whole in pages.items() if not whole]
    if cut:
        sys.exit(f"STOP: option chain cut off for {', '.join(cut)}. Fetch the next page.")
    for kind in ("daily", "minute"):
        out[kind] = {s: [v[k] for k in sorted(v)] for s, v in out[kind].items()}
    return out


def market_days():
    with open(DAYS, newline="", encoding="utf-8") as h:
        return list(csv.DictReader(h))


def load(path, numbers=()):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as h:
        rows = list(csv.DictReader(h))
    for r in rows:
        for k in numbers:
            r[k] = float(r[k]) if r[k] else None
    return rows


def append(path, fields, rows):
    fresh = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fields, lineterminator="\n")
        if fresh:
            w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- Edge GEX Lab, unchanged, on saved data
def gexlab():
    head = subprocess.run(["git", "-C", str(GEX_DIR), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(GEX_DIR), "status", "--porcelain", "--untracked-files=no"],
                           capture_output=True, text=True).stdout.strip()
    if head != GEX_COMMIT or dirty:
        sys.exit(f"STOP: Edge GEX Lab must be the unchanged version {GEX_COMMIT[:7]} in {GEX_DIR}.")
    if str(GEX_DIR) not in sys.path:
        sys.path.insert(0, str(GEX_DIR))
    os.environ["GEXLAB_SCHWAB"] = "0"
    os.environ["GEXLAB_NO_UPDATE_CHECK"] = "1"
    os.environ["GEXLAB_DEMO"] = "0"


def make_map(symbol, data, oi_fetch=None):
    """Edge GEX Lab's map and guidance for one stock. The clock is the newest option quote, and the stock price is
    the last full 1 minute bar before it, so nothing later than the quotes is used."""
    from gexlab import magnitude, service
    from gexlab.engine import gex as G
    from gexlab.engine.calendar import TradingCalendar
    from gexlab.guidance import build
    from gexlab.models import Spot
    from gexlab.sources import occ
    from gexlab.sources.alpaca import AlpacaCreds, AlpacaSource, FEED_STATE

    snaps = data["chains"][symbol]
    as_of = max(ts(v["latestQuote"]["t"]) for v in snaps.values() if v.get("latestQuote"))
    cal = TradingCalendar.from_alpaca(market_days())
    last = min(as_of, cal.close_dt(as_of.astimezone(d.NY).date()))
    bars = [b for b in data["minute"].get(symbol, []) if ts(b["t"]) + timedelta(minutes=1) <= last]
    if not bars or last - ts(bars[-1]["t"]) > timedelta(minutes=5):
        raise ValueError("no 1 minute price at the time of the option quotes")
    price, price_ts = float(bars[-1]["c"]), min(ts(bars[-1]["t"]) + timedelta(minutes=1), last)

    class Saved(AlpacaSource):
        def latest_trade(self, sym, hasher=None):
            return Spot(price, price_ts, "alpaca_sip")

        def session_close(self, sym, close, hasher=None):
            return Spot(price, close, "alpaca_sip", basis="regular_close")

        def contracts(self, sym, gte, lte, lo, hi, hasher=None, use_cache=True):
            return [r for r in data["contracts"][symbol].values()
                    if gte.isoformat() <= r["expiration_date"] <= lte.isoformat() and lo <= float(r["strike_price"]) <= hi]

        def snapshots(self, sym, feed, gte, lte, lo, hi, hasher=None):
            if feed != "indicative":
                return 403, {}
            want = {r["symbol"] for r in self.contracts(sym, gte, lte, lo, hi)}
            return 200, {k: {**v, "_received": as_of} for k, v in snaps.items() if k in want}

    FEED_STATE.update(options="indicative", options_checked=datetime.now().timestamp())
    src = Saved(creds=AlpacaCreds("none", "none", "paper"), client=object(), rate=object())
    overlay = lambda t, cs, at, cl, h: occ.apply_oi(t, cs, at, cl, h, fetch=oi_fetch)
    chain = src.fetch_chain(symbol, as_of, cal, oi_overlay=overlay)
    chain.contracts = G.finalize(chain.contracts, chain.spot.price, chain.valuation, cal)

    slot = service._Entry(chain)
    daily = data["daily"][symbol]
    done = magnitude.last_completed_session(cal, as_of)
    adv, atr = magnitude.adv_from_bars(daily, done), magnitude.atr_from_bars(daily, done)
    swap = {(service, "cached_chain"): lambda t: (chain, slot, False), (service, "get_calendar"): lambda now=None: cal,
            (service, "utc_now"): lambda: as_of, (service, "frozen_today"): lambda t, day: None,
            (service, "_vol_drift"): lambda *a, **k: None, (service.straddle, "payload"): lambda *a, **k: None,
            (magnitude, "get_adv"): lambda s, c, **k: {"symbol": s, "source": "saved", "as_of_session": str(done), **adv},
            (magnitude, "get_atr"): lambda s, c, **k: {"symbol": s, "source": "saved", "as_of_session": str(done), **atr},
            (magnitude, "history"): lambda t, before: []}
    keep = {k: getattr(*k) for k in swap}
    try:
        for (mod, name), f in swap.items():
            setattr(mod, name, f)
        m = service.build_map(symbol, None, True)
        return m, build.build(m), as_of
    finally:
        for (mod, name), f in keep.items():
            setattr(mod, name, f)


def idea_rows(day, symbol, g, as_of, made_at):
    base = {"day": str(day), "symbol": symbol, "made_at": made_at.isoformat(timespec="seconds"),
            "as_of": as_of.astimezone(d.NY).isoformat(timespec="seconds"), "spot": g["spot"],
            "environment": g["environment"]["kind"]}
    rows = [{**base, "idea": s["id"], "side": s["bias"], "zone_low": s["entry"]["low"], "zone_high": s["entry"]["high"],
             "stop": s["stop"]["price"], "target": s["targets"][0]["price"], "note": ""}
            for s in g["scenarios"] if s["bias"] in ("long", "short")]
    return rows or [{**base, "idea": "none", "note": " ".join(g["setup_notes"])[:300]}]


# ---------------------------------------------------------------- turning an idea into one trade
def find_signal(bars, idea, start):
    """Index of the 1 minute bar whose close triggers the idea, or None. Reads bars in order and never ahead.

    Break ideas (breakdown, breakout, flip): price closes past the far edge of the entry zone, coming from inside.
    Fade ideas: price touches the entry zone and that bar closes back in the trade direction ("stalls").
    A fade is off for the day once the stop price trades first."""
    s, fade = (1 if idea["side"] == "long" else -1), idea["idea"].startswith("fade")
    edge = idea["zone_high"] if s > 0 else idea["zone_low"]
    last = datetime.combine(start.date(), time(0, 0), d.NY) + timedelta(
        minutes=d.close_minute(start.date()) - d.RULES["max_hold_min"])
    for i, b in enumerate(bars):
        if b["t"] < start:
            continue
        if b["t"] + timedelta(minutes=1) > last:
            return None                                  # too late for a full hour before the close
        if fade:
            if (b["l"] if s > 0 else b["h"]) * s <= idea["stop"] * s:
                return None
            if (b["l"] if s > 0 else b["h"]) * s <= edge * s and (b["c"] - b["o"]) * s > 0:
                return i
        elif i and b["c"] * s >= edge * s and bars[i - 1]["c"] * s < edge * s:
            return i
    return None


def grade_idea(bars, idea):
    day = bars[0]["t"].date()
    made = datetime.fromisoformat(idea["made_at"]).astimezone(d.NY)
    start = max(datetime.combine(day, FIRST_SIGNAL, d.NY), made)
    out = {k: idea.get(k) for k in TRADE_FIELDS}
    i = find_signal(bars, idea, start)
    if i is None:
        return {**out, "status": "not triggered"}
    t = d.grade(bars, i, idea["side"], idea["stop"], idea["target"], idea["symbol"], "gex", True)
    return {**out, **{k: t[k] for k in TRADE_FIELDS if k in t}} if t else {**out, "status": "not triggered"}


def day_bars(raw, now=None):
    end = (now or datetime.now(timezone.utc)) - timedelta(minutes=d.DELAY_MIN)
    out = [{"t": ts(x["t"]).astimezone(d.NY), **{k: x[k] for k in "ohlcv"}} for x in raw]
    return d.by_day([b for b in out if d.in_session(b["t"]) and b["t"] + timedelta(minutes=1) <= end])


# ---------------------------------------------------------------- commands
def cmd_ideas(files, now=None, oi_fetch=None):
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(d.NY).date()
    if not any(r["date"] == str(today) for r in market_days()) or today < START:
        return print(f"{today} is not a trading day in market_days.csv. Nothing written.")
    seen = {r["symbol"] for r in load(IDEAS) if r["day"] == str(today)}
    data = read_files(files)
    gexlab()
    rows = []
    for s in SYMBOLS:
        if s in seen:
            continue
        try:
            m, g, as_of = make_map(s, data, oi_fetch)
            local = as_of.astimezone(d.NY)
            if local.date() != today or not time(9, 45) <= local.time() < FIRST_SIGNAL:
                raise ValueError(f"option quotes are from {local:%Y-%m-%d %H:%M}, not this morning")
            if not (m["oi_freshness"] or {}).get("fresh"):
                raise ValueError(f"open interest is old ({m['oi_source']['fallback_reason'] or m['oi_source']['label']})")
            rows += idea_rows(today, s, g, as_of, now)
        except Exception as e:                           # one bad stock must not hide the others
            print(f"{s}: FAILED, not written, can be retried: {type(e).__name__}: {e}")
    if rows:
        append(IDEAS, IDEA_FIELDS, rows)
    for r in rows:
        print(r["symbol"], r["environment"], r["idea"], r.get("side", ""), r.get("zone_low", ""), r.get("zone_high", ""),
              "stop", r.get("stop", ""), "target", r.get("target", ""), r["note"])


def cmd_grade(files, now=None):
    data = read_files(files)
    done = {(r["day"], r["symbol"], r["idea"]) for r in load(TRADES)}
    bars = {s: day_bars(b, now) for s, b in data["minute"].items()}
    rows, short = [], {}
    for idea in load(IDEAS, ("spot", "zone_low", "zone_high", "stop", "target")):
        if idea["idea"] == "none" or (idea["day"], idea["symbol"], idea["idea"]) in done:
            continue
        day = date.fromisoformat(idea["day"])
        b, need = bars.get(idea["symbol"], {}).get(day, []), d.close_minute(day) - 570
        if len(b) < MIN_MINUTES * need or (b[-1]["t"].hour * 60 + b[-1]["t"].minute) < d.close_minute(day) - 5:
            short[f"{idea['day']} {idea['symbol']}"] = f"{len(b)} of {need} minutes"
            continue
        rows.append(grade_idea(b, idea))
    if rows:
        append(TRADES, TRADE_FIELDS, rows)
    for r in rows:
        print(r["day"], r["symbol"], r["idea"], r["side"], (r["time"] or "")[11:16], r["status"],
              "" if r["pct"] is None else f"{r['pct']:+.3f}%")
    for k, v in short.items():
        print(f"Not graded yet, {k}: {v}")
    cmd_status()


def cmd_status():
    ideas, trades = load(IDEAS), load(TRADES, ("pct", "flip_pct", "late_pct"))
    days = sorted({r["day"] for r in ideas})
    n = sum(r["idea"] != "none" for r in ideas)
    print(f"{len(days)} days, {n} ideas, {sum(r['pct'] is not None for r in trades)} finished trades.")
    finished = [r for r in trades if r["pct"] is not None]
    flip = [{**r, "flip_pct": (r["pct"] + r["flip_pct"]) / 2} for r in finished if r["flip_pct"] is not None]
    for name, key, xs in (("Ideas", "pct", finished), ("Coin flip", "flip_pct", flip), ("16 min late", "late_pct", finished)):
        s = d.stats(xs, key)
        if s:
            rng = f", 95% range {s['lo']:+.3f} to {s['hi']:+.3f}%" if s["lo"] is not None else ""
            print(f"{name:12} {s['n']} trades, won {s['win']:.0f}%, avg {s['avg']:+.3f}%{rng}")
    print(d.verdict(d.stats(finished))[0])


def main(argv):
    if fingerprint() != FROZEN:
        sys.exit(f"STOP: the trade rules or grading have changed ({fingerprint()}, expected {FROZEN}). Nothing written.")
    cmds = {"ideas": cmd_ideas, "grade": cmd_grade}
    if argv[:1] == ["status"]:
        cmd_status()
    elif argv[:1] and argv[0] in cmds and argv[1:]:
        cmds[argv[0]](argv[1:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
