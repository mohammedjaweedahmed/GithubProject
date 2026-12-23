"""Tests for paper_log.py on simulated prices. No keys or network needed."""
import contextlib, io, json, tempfile, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import delayed_paper_trader as d
import paper_log as p


class PaperLog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.keep = p.LOG, p.START
        p.LOG, p.START = Path(self.tmp.name) / "log.csv", date(2026, 6, 1)
        self.bars = d.fake_bars(5)

    def tearDown(self):
        p.LOG, p.START = self.keep

    def file(self, bars, name="b.json"):
        f = Path(self.tmp.name) / name
        rows = [{"t": b["t"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **{k: b[k] for k in "ohlcv"}} for b in bars]
        f.write_text(json.dumps({"data": {"bars": {"MU": rows}}}))
        return str(f)

    def add(self, *files):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            p.main(["add", *files])
        return out.getvalue()

    def test_rule_is_frozen(self):
        self.assertEqual(p.fingerprint(), p.FROZEN)

    def test_changed_rule_stops_the_log(self):
        old = d.RULES["cost_pct_side"]
        d.RULES["cost_pct_side"] = 0
        try:
            with self.assertRaises(SystemExit):
                self.add(self.file(self.bars))
        finally:
            d.RULES["cost_pct_side"] = old
        self.assertFalse(p.LOG.exists())

    def test_matches_run_day_and_never_logs_twice(self):
        f = self.file(self.bars)
        self.add(f)
        first = p.LOG.read_text()
        want = [t for day in d.by_day(self.bars).values() for t in d.run_day(day, "MU", "x", True)]
        got = [r for r in p.load() if r["side"] != "none"]
        self.assertEqual([(t["time"], t["pct"]) for t in want], [(r["time"], r["pct"]) for r in got])
        self.assertEqual(len({r["day"] for r in p.load()}), 5)
        self.assertIn("Added days: none", self.add(f))
        self.assertEqual(p.LOG.read_text(), first)

    def test_incomplete_day_is_refused_then_retried(self):
        self.assertIn("Refused 2026-06-05: 389 of 390", self.add(self.file(self.bars[:-1])))
        self.assertIn("Added days: 2026-06-05", self.add(self.file(self.bars)))

    def test_days_before_start_are_ignored(self):
        p.START = date(2026, 6, 4)
        self.add(self.file(self.bars))
        self.assertEqual(min(r["day"] for r in p.load()), "2026-06-04")

    def test_too_fresh_prices_are_left_out(self):
        f = self.file(self.bars)
        last = self.bars[-1]["t"] + timedelta(minutes=1)
        self.assertEqual(len(p.read_bars([f], last)), len(self.bars) - d.DELAY_MIN)


if __name__ == "__main__":
    unittest.main()
