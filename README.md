# RadarNalar

**A deterministic tool that explains market signals in plain language — it never predicts prices.**

No model runs inside RadarNalar: every number is computed from public
candles with transparent rules, so a judge can reproduce each alert by
hand. The core engine was written before Nexus access was active (see
NEXUS_LOG.md); Nexus-assisted work is logged there task by task with
agent, model, and commit. The shipped signal engine is rule-based by
design.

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
python3 radarnalar.py --fixture data/sample.json --no-history   # synthetic test data
python3 radarnalar.py --summary                                # one-line table
python3 -m unittest discover -s tests -v
```

Python 3 standard library only — no dependencies. Tests (12) cover breakout up/down, unusual volume, quiet market, stale labelling, too-few-candles rejection, the exact prior-24 baseline, age-from-close, simultaneous breakout+volume, invalid-candle rejection, zero-median volume, and the summary table.

`data/sample.json` is **synthetic data written by hand for tests** — it is
not recorded market data, and its alerts are labelled `stale` for that
reason. Live runs fetch real Binance public klines at run time.

## Honest limits

- Signals describe the past candle; they are not predictions and not
  financial advice.
- One exchange, hourly candles, four assets — deliberately narrow so every
  number can be checked by hand.
- `stale` data is labelled, never silently presented as live.

## Build log

See `NEXUS_LOG.md` for the day-by-day build record. Nexus account
`ikhsanjr11` was created on 20 Dec 2026; redeeming the Nexus Pass is
blocked by a card check the author cannot complete without a credit
card, and the organizers were emailed on 20 Dec night asking for
card-free activation or alternative proof. No Nexus usage beyond
account creation is claimed, and no credentials or dashboard data live
in this repo.
