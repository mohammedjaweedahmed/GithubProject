"""Tests for gex_log.py on made up prices. No keys needed. The map test needs Edge GEX Lab (see gex_log.GEX_DIR)."""
import json, math, tempfile, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import delayed_paper_trader as d
import gex_log as g

DAY = date(2026, 12, 23)


def at(h, m=0):
    return datetime(2026, 12, 23, h, m, tzinfo=d.NY)


def flat(px=100.0, close=16):
    out, t = [], at(9, 30)
    while t < at(close):
        out.append({"t": t, "o": px, "h": px, "l": px, "c": px, "v": 100})
        t += timedelta(minutes=1)
    return out


def put(bars, h, m, o, hi, lo, c):
    b = next(b for b in bars if b["t"] == at(h, m))
    b.update(o=o, h=hi, l=lo, c=c)


def idea(kind="breakout", side="long", lo=101, hi=102, stop=99, target=105, made=at(10, 45)):
    return {"day": str(DAY), "symbol": "MU", "idea": kind, "side": side, "zone_low": lo, "zone_high": hi,
            "stop": stop, "target": target, "made_at": made.astimezone(timezone.utc).isoformat()}


def raw(bars):
    return [{**b, "t": b["t"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")} for b in bars]


class Trades(unittest.TestCase):
    def test_break_enters_next_bar(self):
        b = flat()
        put(b, 11, 30, 100, 102.5, 100, 102.2)
        put(b, 11, 31, 102.3, 105.5, 102.3, 105)
        t = g.grade_idea(b, idea())
        self.assertEqual((t["status"], t["entry"]), ("target", 102.3))
        self.assertAlmostEqual(t["pct"], (105 - 102.3) / 102.3 * 100 - 0.06)

    def test_break_needs_a_cross_not_a_wick(self):
        b = flat()
        put(b, 11, 30, 100, 103, 100, 101.9)
        self.assertEqual(g.grade_idea(b, idea())["status"], "not triggered")

    def test_nothing_before_eleven_or_before_saved(self):
        for hour, minute, made in ((10, 59, at(10, 40)), (11, 20, at(11, 25))):
            b = flat()
            put(b, hour, minute, 100, 103, 100, 102.5)
            self.assertEqual(g.grade_idea(b, idea(made=made))["status"], "not triggered")

    def test_no_signal_in_last_hour(self):
        b = flat()
        put(b, 15, 0, 100, 103, 100, 102.5)
        self.assertEqual(g.grade_idea(b, idea())["status"], "not triggered")

    def test_fade_waits_for_stall(self):
        f = idea("fade_put", "long", 98, 99, 97, 103)
        b = flat()
        put(b, 11, 10, 99.5, 99.5, 98.5, 98.6)     # touches the zone but closes down
        put(b, 11, 11, 98.6, 99.4, 98.5, 99.3)     # closes up: signal
        put(b, 11, 12, 99.4, 99.6, 99.2, 99.5)
        t = g.grade_idea(b, f)
        self.assertEqual((t["time"][11:16], t["entry"], t["status"]), ("11:11", 99.4, "time"))

    def test_fade_off_after_stop(self):
        b = flat()
        put(b, 11, 10, 99, 99, 96.5, 98.9)
        put(b, 11, 20, 98.6, 99.4, 98.5, 99.3)
        self.assertEqual(g.grade_idea(b, idea("fade_put", "long", 98, 99, 97, 103))["status"], "not triggered")

    def test_short_side_mirrors(self):
        b = flat()
        put(b, 11, 30, 100, 100, 97.5, 97.8)
        put(b, 11, 31, 97.8, 97.8, 94, 95)
        t = g.grade_idea(b, idea("breakdown", "short", 98, 99, 101, 95))
        self.assertEqual((t["status"], t["entry"]), ("target", 97.8))

    def test_stop_wins_a_tie(self):
        b = flat()
        put(b, 11, 30, 100, 102.5, 100, 102.2)
        put(b, 11, 31, 102.2, 106, 98, 100)
        self.assertEqual(g.grade_idea(b, idea())["status"], "stop")

    def test_no_peeking(self):
        b = flat()
        put(b, 11, 30, 100, 102.5, 100, 102.2)
        i = g.find_signal(b, idea(), at(11))
        changed = [dict(x) for x in b]
        for x in changed[i + 1:]:
            x.update(o=1, h=1, l=1, c=1)
        self.assertEqual(g.find_signal(changed, idea(), at(11)), i)


class Files(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.old = g.IDEAS, g.TRADES
        g.IDEAS, g.TRADES = self.dir / "i.csv", self.dir / "t.csv"

    def tearDown(self):
        g.IDEAS, g.TRADES = self.old

    def save(self, name, obj):
        p = self.dir / name
        p.write_text(json.dumps(obj))
        return str(p)

    def test_grade_once_and_refuse_short_days(self):
        i = {**idea(), "made_at": at(10, 45).isoformat(), "as_of": "", "spot": 100, "environment": "trend", "note": ""}
        g.append(g.IDEAS, g.IDEA_FIELDS, [i])
        b = flat()
        put(b, 11, 30, 100, 102.5, 100, 102.2)
        late = at(23)
        short = self.save("s.json", {"bars": {"MU": raw(b[:200])}, "next_page_token": None})
        full = self.save("f.json", {"bars": {"MU": raw(b)}, "next_page_token": None})
        g.cmd_grade([short], late)
        self.assertFalse(g.TRADES.exists())
        g.cmd_grade([full], late)
        before = g.TRADES.read_text()
        g.cmd_grade([full], late)
        self.assertEqual(g.TRADES.read_text(), before)
        self.assertEqual(len(before.splitlines()), 2)

    def test_cut_off_download_is_refused(self):
        p = self.save("c.json", {"snapshots": {"MU261224C00100000": {}}, "next_page_token": "more"})
        with self.assertRaises(SystemExit):
            g.read_files([p])

    def saved_morning(self, quote=at(10, 20), oi_day="2026-12-22"):
        """Made up chain: heavy calls at 105, fewer puts at 94, stock at 100."""
        q = quote.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows, snaps = [], {}
        for k in range(82, 119):
            for kind in ("call", "put"):
                sym = f"MU261224{kind[0].upper()}{k * 1000:08d}"
                oi = 90000 if (kind, k) == ("call", 105) else 60000 if (kind, k) == ("put", 94) else 500
                rows.append({"symbol": sym, "underlying_symbol": "MU", "root_symbol": "MU", "type": kind,
                             "expiration_date": "2026-12-24", "strike_price": str(k), "multiplier": "100",
                             "open_interest": str(oi), "open_interest_date": oi_day})
                snaps[sym] = {"impliedVolatility": 0.9, "latestQuote": {"bp": 1.0, "ap": 1.1, "t": q}}
        days = [x["date"] for x in g.market_days() if x["date"] < str(DAY)]
        daily = [{"t": f"{x}T05:00:00Z", "o": 100, "h": 102, "l": 98, "c": 100, "v": 1e6, "vw": 100} for x in days]
        more = [{**daily[0], "t": f"2026-11-{n:02d}T05:00:00Z"} for n in (16, 17, 18, 19, 20, 23, 24, 25, 27, 30)]
        return [self.save("a.json", {"option_contracts": rows, "next_page_token": None}),
                self.save("b.json", {"snapshots": snaps, "next_page_token": None}),
                self.save("d.json", {"bars": {"MU": more + daily}, "next_page_token": None}),
                self.save("m.json", {"bars": {"MU": raw(flat())}, "next_page_token": None})]

    def no_occ(self, ticker):
        raise RuntimeError("test")

    def test_ideas_from_a_morning_map(self):
        files = self.saved_morning()
        g.cmd_ideas(files, at(10, 40), self.no_occ)
        rows = g.load(g.IDEAS)
        self.assertTrue(rows and all(r["symbol"] == "MU" and r["idea"] != "none" for r in rows), rows)
        fade = next(r for r in rows if r["idea"] == "fade_call")
        self.assertEqual((fade["side"], float(fade["zone_high"])), ("short", 105.0))
        text = g.IDEAS.read_text()
        g.cmd_ideas(files, at(10, 45), self.no_occ)
        self.assertEqual(g.IDEAS.read_text(), text)

    def test_old_quotes_write_nothing(self):
        g.cmd_ideas(self.saved_morning(datetime(2026, 12, 22, 15, 59, tzinfo=d.NY)), at(10, 40), self.no_occ)
        self.assertFalse(g.IDEAS.exists())

    def test_old_open_interest_writes_nothing(self):
        g.cmd_ideas(self.saved_morning(oi_day="2026-12-18"), at(10, 40), self.no_occ)
        self.assertFalse(g.IDEAS.exists())

    def test_holiday_writes_nothing(self):
        g.cmd_ideas([], datetime(2026, 12, 25, 10, 40, tzinfo=d.NY))
        self.assertFalse(g.IDEAS.exists())


class Safety(unittest.TestCase):
    def test_frozen(self):
        self.assertEqual(g.fingerprint(), g.FROZEN)

    def test_no_order_code(self):
        text = Path(g.__file__).read_text().lower()
        for word in ("/v2/orders", "place_stock_order", "submit_order"):
            self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
