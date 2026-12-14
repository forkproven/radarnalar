import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from radarnalar import Candle, analyse  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
