# RadarNalar

**A deterministic tool that explains market signals in plain language — it never predicts prices.**

No model runs inside RadarNalar: every number is computed from public
candles with transparent rules, so a judge can reproduce each alert by
hand. Fireworks Nexus (open-weight) is the development environment for
this build; the shipped signal engine itself is rule-based by design.

Built new during the Fireworks Ultra-fast Buildathon (14–20 Dec 2026),
Indie track, open-weight models only, by Muhammad Ikhsan (solo).

## Why

Most crypto alert tools shout "BUY" or draw arrows. RadarNalar does the
opposite: for a small watchlist it checks two transparent signals and
explains, with the actual numbers, what happened, why it was flagged, and
what would invalidate the signal. When nothing unusual happens, it says so.

## Signals (transparent, reproducible)

1. **Unusual volume** — last completed hourly candle volume vs the median volume of
   the prior 24 completed candles (flagged at ≥ 2.0× median). A breakout takes precedence as the headline signal; a simultaneous unusual volume is still stated in the explanation, and the volume ratio is reported in every alert.
2. **Range breakout** — last completed close vs the high/low of the prior range,
   with the distance beyond the edge in percent.

Every alert includes: close price, volume ratio, prior range, breakout
distance, data age, `fresh`/`stale` status, an explanation in English and
Indonesian, and an invalidation condition. Alerts are appended to a JSONL
history (`data/alerts.jsonl`).

Watchlist: BTC, ETH, SOL, BNB (USDT pairs). One data source: Binance public market-data (data-api.binance.vision)
spot klines (no API key).

## Run

```bash
python3 radarnalar.py                 # live public data
python3 radarnalar.py --fixture data/sample.json --no-history
python3 -m unittest discover -s tests -v
```

Python 3 standard library only — no dependencies. Tests (11) cover breakout up/down, unusual volume, quiet market, stale labelling, too-few-candles rejection, the exact prior-24 baseline, age-from-close, simultaneous breakout+volume, invalid-candle rejection, and zero-median volume.

## Honest limits

- Signals describe the past candle; they are not predictions and not
  financial advice.
- One exchange, hourly candles, four assets — deliberately narrow so every
  number can be checked by hand.
- `stale` data is labelled, never silently presented as live.

## Build log

See `NEXUS_LOG.md` for the day-by-day build record. Nexus usage proof
(account ID + Analytics/Savings screenshot) is provided to the organizers
through the submission form's private fields; no credentials or dashboard
data live in this repo.
