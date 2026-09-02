# daxDzida — Phase 1 results

Real MetaTrader 5 Strategy Tester output only. Nothing here is estimated or
simulated. Method and definitions are fixed in `RESEARCH.md`; this file records
what came back.

Broker **TickmillEU-Demo**, symbol **DE40**, *Every tick based on real ticks*,
2025-12-01 → 2026-09-01, 19 020 678 ticks. Volume 0.01 lot (broker minimum), so
all headline numbers are in **index points** (`RESEARCH.md` §7a).

| Run | Status |
|---|---|
| TZDIAG | done — clock verified, 188 usable sessions |
| **A1** | **done — see below** |
| A2, B1, B2, C1, C2 | not run yet |

**No verdict yet.** One of six configurations is complete.

---

## A1 — first breakout, TP 1.0 × range, SL at the opposite zone edge, exit 09:30

### Session accounting

| | |
|---|---|
| Sessions recorded | 188 (every eligible trading day) |
| Trades taken | 188 — **a breakout occurred on every single day** |
| NO_BREAKOUT / NO_TICKS / INVALID_ZONE | 0 / 0 / 0 |
| ENTRY_OVERSHOOT_BEYOND_TP / ENTRY_BEYOND_SL | 0 / 0 |
| LONG / SHORT | 101 / 87 |
| Double-breakout days | 113 (60.1%) |
| Breakouts per session | mean 2.27, max 7 |
| Out-of-order ticks | 0 |

The zone is never quiet: with a mean range of 24.63 points and price already
trading, something breaks out of it every day.

### Headline result

| Metric | Value |
|---|---|
| Net result | **−156.71 pts** |
| Net expectancy | **−0.834 pts/trade** (sd 27.11, **t = −0.42**) |
| Profit Factor | **0.935** |
| Win rate | 56.4% (106 W / 82 L) |
| Average win / loss | +21.11 / −29.20 pts |
| Max drawdown | 524.65 pts |
| Longest losing streak | 7 |
| Exits | TP 106 (56.4%), SL 82 (43.6%), **TIME 0** |
| Holding time | median 43.5 s, mean 128 s, max 27.5 min |
| Money cross-check | −1.99 account currency |

t = −0.42 means the result is **statistically indistinguishable from zero**. A1
does not demonstrate a negative edge; it demonstrates the *absence of a positive*
one, with a negative point estimate.

### Why the average loss exceeds the average win — a structural identity

| | |
|---|---|
| Mean zone range | 24.63 pts |
| Mean fill distance past the zone edge | **2.99 pts** |
| Mean distance entry → TP | 21.64 pts |
| Mean distance entry → SL | 27.61 pts |
| Implied reward : risk | **1 : 1.28** |
| Trades where risk > reward | **188 / 188 (100%)** |
| Break-even win rate required | **56.1%** — actual **56.4%** |

This is arithmetic, not luck. TP sits at `edge + range` while the stop sits at
the *opposite* edge, and the fill lands `gap` beyond the edge, so

```
reward = range − gap        risk = range + gap        risk − reward = 2 × gap
```

Every point of gap-through costs two points of payoff asymmetry. The observed
mean gap of 2.99 pts predicts a 5.98-pt spread between risk and reward; the
measured difference is 5.97.

The setup therefore lands almost exactly on its own break-even win rate. It is a
coin flip at a structurally unfavourable payoff ratio — before costs.

### Execution cost is what sinks it

| | |
|---|---|
| Gross result (BID-to-BID, "chart price") | **+204.61 pts**, PF **1.092** |
| Net result (tradable prices) | **−156.71 pts**, PF **0.935** |
| Cost paid | **361.32 pts = 1.922 pts/trade** |
| Spread at entry | mean 2.59, min 0.50, **max 15.60 pts** |
| Cost by direction | LONG 2.004 (entry spread), SHORT 1.827 (exit spread) |

A naive backtest on chart prices would report this setup as mildly profitable.
It is not. **The entire apparent edge, and more, is the opening spread.** Longs
pay it at the 09:00 entry, where the spread is widest; shorts pay it at exit.

Execution fidelity: MT5's actual fill matched the modelled entry price on
**188 of 188 trades**, mean difference 0.0000 pts.

### Timing

| First breakout after 09:00 | Sessions |
|---|---|
| within 1 s | 97 (51.6%) |
| within 10 s | 153 cumulative (81.4%) |
| within 60 s | 175 cumulative (93.1%) |
| later | 13 (6.9%) |

Half of all entries fire in the first second after the Xetra open. This is an
opening-auction trade, and it is priced like one.

### Stability

By month, points: Dec −120, Jan −48, Feb +2, **Mar −265**, Apr −18,
**May +261**, Jun +33, Jul −19, Aug +18. By weekday: Tue −292 (PF 0.54),
Wed +113, Thu +78, Fri +16, Mon −72.

Both slices swing wildly on n ≈ 20–39. Nothing here is a signal, and Phase 1
does not permit weekday or month filters. Recorded so the instability is on the
record, not as a lead.

### Outlier dependence

| | Net | Expectancy | PF |
|---|---|---|---|
| All 188 | −156.71 | −0.834 | 0.935 |
| drop best 1 | −208.71 | −1.116 | 0.913 |
| drop best 5 | −380.50 | −2.079 | 0.841 |
| drop best 10 | −559.70 | −3.144 | 0.766 |
| drop worst 5 | +132.99 | +0.727 | 1.063 |

Not carried by a few winners — removing them makes it worse. The result is
**loss-tail driven**: five bad days account for the whole deficit. That is the
opposite of a robust edge, and it is why the drawdown (525 pts) dwarfs the net
result (−157 pts).

### The double-breakout table is NOT a filter

Split by outcome: single-breakout days +1602.84 pts (96.0% win), double-breakout
days −1759.55 pts (30.1% win).

**This is a restatement of "won" versus "lost", not a tradable edge.** A double
breakout means price traversed the zone and reached the opposite edge — which,
in A1, *is* the stop. The second breakout is unknowable at entry time. Anyone
reading that split as "avoid double-breakout days" is reading a look-ahead.

### Two instrumentation subtleties found in the real data

Both are consequences of pre-registered definitions, both are now pinned by
regression tests, neither is a defect:

1. **A long stopped by an exact touch registers no breakout.** The stop fires at
   `bid <= zoneLow`; a breakout needs `bid < zoneLow` strictly. 15 sessions.
2. **A short's stop fires before its opposite breakout is recorded.** Shorts are
   stopped on the ASK, while the breakout counter watches the BID, so the ask
   crosses `zoneHigh` roughly one spread before the bid does — 37 sessions,
   median lag 1.4 s.

Consequence: **`doubleBreakout` understates** how often price really traversed
the zone in tradable terms. 53 of the 82 stop-outs had no prior BID-defined
opposite breakout, so the true traversal count is materially higher than 113.

### Commission: none applied, so these results are optimistic

The MT5 report shows no commission line, and a residual test confirms it: after
removing a single EUR→USD rate, the per-trade residual is −0.0009 account
currency, which is FX drift over nine months rather than a charge. Reconciliation
holds — 188 trades, PF 0.93, 106 W / 82 L, 7 consecutive losses and 100% real-tick
history quality all match the session CSV exactly.

**The measured cost is spread only.** A live account paying commission on DE40
would be *worse* than these numbers, never better. Stated explicitly because the
brief requires it.

### Prediction for A2, recorded before it is run

A1 produced **zero TIME exits** — every trade resolved at TP or SL before 09:30.
A2 only moves the cutoff to 10:00. **A2 must therefore be numerically identical
to A1.** If it is not, there is a bug. Recorded here so the check is falsifiable.
