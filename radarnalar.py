#!/usr/bin/env python3
"""RadarNalar — explains market signals, never predicts prices.

Day-1 MVP for the Fireworks Ultra-fast Buildathon (Indie, open-weight only).
Two transparent signals over one data source:
  1. unusual volume  — latest candle volume vs the median of prior candles
  2. range breakout  — latest close vs the high/low of the prior range
Every alert carries the numbers behind it, a plain-language explanation
(English + Indonesian), an invalidation condition, and a fresh/stale status.
No price prediction, no buy/sell recommendation.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

WATCHLIST = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"]
# Single data source (public, no key): Binance spot klines.
BINANCE_KLINES = "https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
STALE_AFTER_SECONDS = 2 * 3600  # hourly candles: >2h old = stale


@dataclass
class Candle:
    open_time_ms: int
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class Alert:
    symbol: str
    signal: str            # "unusual_volume" | "range_breakout_up" | "range_breakout_down" | "none"
    close: float
    volume_ratio: float    # latest volume / median prior volume
    range_high: float
    range_low: float
    breakout_pct: float    # distance beyond range edge, % (0 if inside)
    data_age_seconds: float
    status: str            # "fresh" | "stale"
    explanation_en: str
    explanation_id: str
    invalidation_en: str
    invalidation_id: str
    generated_at: float


def parse_binance_klines(rows: list) -> list[Candle]:
    return [
        Candle(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]))
        for r in rows
    ]


def fetch_candles(symbol: str, interval: str = "1h", limit: int = 26) -> list[Candle]:
    url = BINANCE_KLINES.format(symbol=symbol, interval=interval, limit=limit)
    req = urllib.request.Request(url, headers={"User-Agent": "RadarNalar/0.1"})
    with urllib.request.urlopen(req, timeout=20) as resp:  # noqa: S310 - fixed public API host
        return parse_binance_klines(json.loads(resp.read().decode()))


def analyse(symbol: str, candles: list[Candle], now: float | None = None,
            volume_threshold: float = 2.0, interval_seconds: int = 3600) -> Alert:
    now = time.time() if now is None else now
    # Drop the still-forming candle: its partial volume would always look
    # "quiet" against full prior candles. Signals use the last completed one.
    if candles and candles[-1].open_time_ms / 1000.0 + interval_seconds > now:
        candles = candles[:-1]
    if len(candles) < 8:
        raise ValueError(f"{symbol}: need at least 8 completed candles, got {len(candles)}")
    for c in candles:
        if not all(v == v and abs(v) != float("inf") for v in
                   (c.open, c.high, c.low, c.close, c.volume)):
            raise ValueError(f"{symbol}: non-finite candle value")
        if min(c.open, c.high, c.low, c.close) <= 0 or c.volume < 0 or c.high < c.low:
            raise ValueError(f"{symbol}: invalid candle (price<=0, volume<0, or high<low)")
    # Explicit baseline: the prior 24 completed candles (fewer only when the
    # fetched window is shorter, which the explanation states honestly).
    prior, latest = candles[-25:-1], candles[-1]
    median_vol = statistics.median(c.volume for c in prior)
    volume_ratio = latest.volume / median_vol if median_vol > 0 else 0.0
    range_high = max(c.high for c in prior)
    range_low = min(c.low for c in prior)
    # Age is measured from candle close, not open.
    age = max(0.0, now - (latest.open_time_ms / 1000.0 + interval_seconds))
    status = "fresh" if age <= STALE_AFTER_SECONDS else "stale"

    breakout_pct = 0.0
    if latest.close > range_high:
        signal = "range_breakout_up"
        breakout_pct = (latest.close - range_high) / range_high * 100
    elif latest.close < range_low:
        signal = "range_breakout_down"
        breakout_pct = (range_low - latest.close) / range_low * 100
    elif volume_ratio >= volume_threshold:
        signal = "unusual_volume"
    else:
        signal = "none"

    base_en = (f"{symbol} closed at {latest.close:g}. Volume was {volume_ratio:.2f}x the median "
               f"of the previous {len(prior)} candles. Prior range: {range_low:g}–{range_high:g}.")
    base_id = (f"{symbol} ditutup di {latest.close:g}. Volume {volume_ratio:.2f}x median "
               f"{len(prior)} candle sebelumnya. Rentang sebelumnya: {range_low:g}–{range_high:g}.")
    if median_vol == 0:
        base_en += " Prior median volume was zero, so no volume ratio is claimed."
        base_id += " Median volume sebelumnya nol, jadi tidak ada rasio volume yang diklaim."
    elif signal.startswith("range_breakout") and volume_ratio >= volume_threshold:
        # Simultaneous breakout + unusual volume: headline is the breakout,
        # but the volume signal is stated, not hidden.
        base_en += " Volume was also unusual at the same time."
        base_id += " Volumenya juga tidak biasa pada saat yang sama."
    if signal == "range_breakout_up":
        expl_en = base_en + f" Price closed {breakout_pct:.2f}% above the prior range high — a breakout, not a prediction."
        expl_id = base_id + f" Harga ditutup {breakout_pct:.2f}% di atas batas atas rentang — ini breakout, bukan ramalan."
        inv_en = f"Invalid if a later candle closes back at or below {range_high:g}."
        inv_id = f"Batal bila candle berikutnya ditutup kembali di atau di bawah {range_high:g}."
    elif signal == "range_breakout_down":
        expl_en = base_en + f" Price closed {breakout_pct:.2f}% below the prior range low — a breakdown, not a prediction."
        expl_id = base_id + f" Harga ditutup {breakout_pct:.2f}% di bawah batas bawah rentang — ini breakdown, bukan ramalan."
        inv_en = f"Invalid if a later candle closes back at or above {range_low:g}."
        inv_id = f"Batal bila candle berikutnya ditutup kembali di atau di atas {range_low:g}."
    elif signal == "unusual_volume":
        expl_en = base_en + " Trading activity is unusually high while price is still inside its prior range."
        expl_id = base_id + " Aktivitas perdagangan jauh lebih ramai dari biasa, harga masih di dalam rentangnya."
        inv_en = f"Invalid if volume returns below {volume_threshold:g}x median without a range breakout."
        inv_id = f"Batal bila volume kembali di bawah {volume_threshold:g}x median tanpa breakout rentang."
    else:
        expl_en = base_en + " No unusual volume and no range breakout. Nothing to explain — and that is the point."
        expl_id = base_id + " Tidak ada volume tidak biasa dan tidak ada breakout. Tidak ada yang perlu dijelaskan — dan itu intinya."
        inv_en = "Re-check on the next candle."
        inv_id = "Cek lagi pada candle berikutnya."

    return Alert(symbol, signal, latest.close, round(volume_ratio, 4), range_high, range_low,
                 round(breakout_pct, 4), round(age, 1), status,
                 expl_en, expl_id, inv_en, inv_id, now)


def append_history(alerts: list[Alert], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        for a in alerts:
            fh.write(json.dumps(asdict(a), ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="RadarNalar — explain signals, do not predict prices.")
    p.add_argument("--symbols", default=",".join(WATCHLIST))
    p.add_argument("--fixture", help="JSON file {symbol: [binance kline rows]} instead of live fetch")
    p.add_argument("--history", default="data/alerts.jsonl")
    p.add_argument("--no-history", action="store_true")
    p.add_argument("--summary", action="store_true",
                   help="human-readable one-line-per-symbol table instead of JSON")
    args = p.parse_args(argv)

    symbols = [s.strip().upper() for s in args.symbols.split(",") if s.strip()]
    fixture = json.loads(Path(args.fixture).read_text()) if args.fixture else None
    alerts = []
    failures = 0
    for symbol in symbols:
        # Per-symbol isolation: one bad fetch/series must not kill the run.
        try:
            candles = parse_binance_klines(fixture[symbol]) if fixture else fetch_candles(symbol)
            alerts.append(analyse(symbol, candles))
        except Exception as exc:  # noqa: BLE001 - reported, other symbols continue
            failures += 1
            print(f"{symbol}: skipped ({exc})", file=sys.stderr)
    if not args.no_history and alerts:
        append_history(alerts, Path(args.history))
    if args.summary:
        print(f"{'symbol':<10} {'signal':<20} {'close':>10} {'vol':>6} {'status':<6} reason")
        for a in alerts:
            reason = a.explanation_en.split(". ", 2)[-1]
            print(f"{a.symbol:<10} {a.signal:<20} {a.close:>10g} {a.volume_ratio:>5.2f}x "
                  f"{a.status:<6} {reason}")
    else:
        print(json.dumps([asdict(a) for a in alerts], indent=2, ensure_ascii=False))
    return 0 if alerts else 1


if __name__ == "__main__":
    sys.exit(main())
