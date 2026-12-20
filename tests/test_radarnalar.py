import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from radarnalar import Candle, analyse, main  # noqa: E402
import contextlib
import io
import json
import tempfile
import os

NOW = 1_800_000_000.0


def candles(latest_close, latest_volume, n=24):
    rows = [Candle(int((NOW - (n - i) * 3600) * 1000), 100, 110, 90, 100, 10) for i in range(n)]
    rows.append(Candle(int(NOW * 1000), 100, max(110, latest_close), min(90, latest_close),
                       latest_close, latest_volume))
    return rows


class TestRadarNalar(unittest.TestCase):
    def test_breakout_up(self):
        a = analyse("BTCUSDT", candles(121, 10), now=NOW + 3600)
        self.assertEqual(a.signal, "range_breakout_up")
        self.assertAlmostEqual(a.breakout_pct, 10.0)
        self.assertEqual(a.status, "fresh")
        self.assertIn("110", a.invalidation_en)

    def test_breakout_down(self):
        a = analyse("ETHUSDT", candles(81, 10), now=NOW + 3600)
        self.assertEqual(a.signal, "range_breakout_down")
        self.assertAlmostEqual(a.breakout_pct, 10.0)

    def test_unusual_volume_inside_range(self):
        a = analyse("SOLUSDT", candles(100, 35), now=NOW + 3600)
        self.assertEqual(a.signal, "unusual_volume")
        self.assertAlmostEqual(a.volume_ratio, 3.5)

    def test_quiet_market_says_none(self):
        a = analyse("BNBUSDT", candles(100, 11), now=NOW + 3600)
        self.assertEqual(a.signal, "none")

    def test_stale_data_is_labelled(self):
        a = analyse("BTCUSDT", candles(121, 10), now=NOW + 4 * 3600)
        self.assertEqual(a.status, "stale")

    def test_too_few_candles_rejected(self):
        with self.assertRaises(ValueError):
            analyse("BTCUSDT", candles(100, 10)[:5], now=NOW + 3600)

    def test_baseline_is_prior_24_not_whole_window(self):
        rows = candles(100, 20, n=48)
        for r in rows[:24]:
            r.volume = 1000  # older half must not enter the baseline
        a = analyse("BTCUSDT", rows, now=NOW + 3600)
        self.assertAlmostEqual(a.volume_ratio, 2.0)
        self.assertIn("previous 24 candles", a.explanation_en)

    def test_age_measured_from_candle_close(self):
        a = analyse("BTCUSDT", candles(100, 10), now=NOW + 3600)
        self.assertAlmostEqual(a.data_age_seconds, 0.0)

    def test_simultaneous_breakout_and_volume_both_stated(self):
        a = analyse("BTCUSDT", candles(121, 35), now=NOW + 3600)
        self.assertEqual(a.signal, "range_breakout_up")
        self.assertIn("also unusual", a.explanation_en)

    def test_invalid_candle_rejected(self):
        rows = candles(100, 10)
        rows[3].high, rows[3].low = 80, 90
        with self.assertRaises(ValueError):
            analyse("BTCUSDT", rows, now=NOW + 3600)

    def test_zero_median_volume_claims_no_ratio(self):
        rows = candles(100, 10)
        for r in rows[:-1]:
            r.volume = 0
        a = analyse("BTCUSDT", rows, now=NOW + 3600)
        self.assertEqual(a.volume_ratio, 0.0)
        self.assertIn("no volume ratio is claimed", a.explanation_en)


class TestSummaryOutput(unittest.TestCase):
    def test_summary_table_one_line_per_symbol(self):
        base = 1_700_000_000
        rows = {"BTCUSDT": [[int((base + i * 3600) * 1000), "100", "110", "90",
                              "100", "10"] for i in range(24)]}
        rows["BTCUSDT"].append([int((base + 24 * 3600) * 1000), "100", "121", "90", "121", "10"])
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(rows, fh)
            path = fh.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(["--fixture", path, "--no-history", "--summary",
                           "--symbols", "BTCUSDT"])
            out = buf.getvalue()
            self.assertEqual(rc, 0)
            self.assertIn("range_breakout_up", out)
            self.assertIn("BTCUSDT", out)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
