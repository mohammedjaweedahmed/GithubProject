"""Tests for chip_log.py on made-up prices. No keys or network needed."""
import json
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

import chip_log as c

DAYS = [str(d) for d in (date(2026, 1, 1) + timedelta(n) for n in range(300)) if d.weekday() < 5]


class Chip(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)
        old = c.CHECKS, c.RESULTS
        self.addCleanup(lambda: (setattr(c, "CHECKS", old[0]), setattr(c, "RESULTS", old[1])))
        c.CHECKS, c.RESULTS = self.dir / "c.csv", self.dir / "r.csv"

    def bars(self, n, smh=0.2, stock=0.3, token=None):
        def series(step):
            return [{"t": d + "T05:00:00Z", "o": 100 + i * step, "c": 100 + i * step + step / 2} for i, d in enumerate(DAYS[:n])]
        b = {s: series(stock) for s in c.STOCKS} | {"SPY": series(0.1), "SMH": series(smh)}
        p = self.dir / "b.json"
        p.write_text(json.dumps({"data": {"bars": b, "next_page_token": token}}))
        return p

    def at(self, n, hour=18):
        return datetime.fromisoformat(DAYS[n - 1]).replace(hour=hour, tzinfo=c.NY)

    def test_signal_on_and_off(self):
        c.check(self.bars(70), self.at(70))
        self.assertEqual(c.read(c.CHECKS)[0]["signal"], "on")
        c.CHECKS.unlink()
        c.check(self.bars(70, smh=0.05), self.at(70))
        self.assertEqual(c.read(c.CHECKS)[0]["signal"], "off")

    def test_once_a_month(self):
        c.check(self.bars(70), self.at(70))
        c.check(self.bars(70), self.at(70))
        self.assertEqual(len(c.read(c.CHECKS)), 1)

    def test_day_still_trading_is_not_used(self):
        c.check(self.bars(70), self.at(70, hour=12))
        self.assertEqual(c.read(c.CHECKS)[0]["signal_day"], DAYS[68])

    def test_buys_next_open_sells_60_days_later_with_costs(self):
        c.check(self.bars(70), self.at(70))
        c.check(self.bars(130), self.at(130))
        self.assertEqual(c.read(c.RESULTS), [])
        c.check(self.bars(131), self.at(131))
        r = c.read(c.RESULTS)[0]
        self.assertEqual((r["signal_day"], r["bought"], r["sold"]), (DAYS[69], DAYS[70], DAYS[130]))
        self.assertAlmostEqual(float(r["MU_pct"]), (139 / 121 - 1) * 100 - 0.06, places=2)
        c.check(self.bars(131), self.at(131))
        self.assertEqual(sum(x["signal_day"] == DAYS[69] for x in c.read(c.RESULTS)), 1)

    def test_bad_downloads_write_nothing(self):
        for p, now in ((self.bars(70, token="x"), self.at(70)),):
            self.assertRaises(SystemExit, c.check, p, now)
        self.assertRaises(SystemExit, c.check, self.bars(70), self.at(90))
        self.assertRaises(SystemExit, c.check, self.bars(50), self.at(50))
        self.assertFalse(c.CHECKS.exists())

    def test_verdict(self):
        def rows(on, off, n=24):
            c.RESULTS.unlink(missing_ok=True)
            c.add(c.RESULTS, [{"signal_day": str(i), "signal": "off" if i % 3 == 0 else "on",
                               "chips_pct": (off if i % 3 == 0 else on) + i % 2, "SPY_pct": 0} for i in range(n)])
        rows(5, 1)
        self.assertTrue(c.status())
        rows(5, 9)
        self.assertFalse(c.status())
        rows(-3, -9)
        self.assertFalse(c.status())
        rows(5, 1, n=23)
        self.assertIsNone(c.status())


if __name__ == "__main__":
    unittest.main()
