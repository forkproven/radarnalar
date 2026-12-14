# Build log — RadarNalar

## 2026-12-14 (Day 1, build window opens)

- Registration approved (email 2026-12-12 06:47 WIB). Indie track,
  open-weight only, solo.
- 07:32 WIB: organizer email "Nexus Access opens tomorrow!" — a separate
  email from Fireworks with the Nexus promo code and activation instructions
  is on its way. As of 09:09 WIB the promo-code email had **not** arrived in
  the registration inbox, so Nexus was not yet activated and **no Nexus use
  is claimed for today**.
- Day-1 work done without Nexus, honestly labelled: this repository was
  created inside the build window, with the signal engine, plain-language
  explanations (EN/ID), fresh/stale labelling, alert history, and tests.
- Next step once the promo code arrives: activate Nexus with the same
  registration email, connect the coding agent (open-weight only), and use
  Nexus for the data adapter, dashboard, and review passes. Each day's
  Nexus use will be recorded here; dashboard proof goes to the organizers
  through the private channel only.

## Known issues carried into Day 2 (to be fixed with Nexus, not silently today)

Adjudicated from a dual review on 2026-12-14: (1) volume baseline is the
fetched prior window (~47 candles), not yet the intended explicit prior 24;
(2) data age is measured from candle open, not close; (3) a simultaneous
breakout hides the unusual-volume headline; (4) no candle validation or
per-symbol error isolation yet. Planned Nexus-owned work: data-adapter
hardening and these fixes (15 Dec), alert lifecycle engine
(detected -> explained -> monitored -> confirmed/invalidated/expired) with
tests (16 Dec), dashboard (18 Dec). Each Nexus task will be logged here
with date, agent, model, files, commits, and test results before/after.
