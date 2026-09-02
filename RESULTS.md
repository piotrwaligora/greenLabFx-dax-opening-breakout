# daxDzida — Phase 1 results and verdict

Real MetaTrader 5 Strategy Tester output only. Nothing here is estimated or
simulated. Method, definitions, metrics and verdict rules were fixed in
`RESEARCH.md` **before** any data was seen; this file records what came back.

Broker **TickmillEU-Demo**, symbol **DE40**, *Every tick based on real ticks*
(100% history quality), 2025-12-01 → 2026-09-01, 19 020 678 ticks, 188 trading
sessions. Volume 0.01 lot (broker minimum), so headline numbers are in **index
points** (`RESEARCH.md` §7a). All six pre-registered configurations complete.

---

# VERDICT: **NO EDGE**

The simple DAX 08:55 breakout, executed mechanically, is **not worth pursuing
further** in this form.

Against the pre-registered rule — *NO EDGE if the setup generally shows negative
net expectancy, PF ≤ 1, or apparent profitability that is clearly unstable or
outlier-dependent* — all three limbs are satisfied:

1. **Five of six configurations lose money.** Net expectancy is negative in A1,
   A2, B1, B2 and C2.
2. **Five of six have PF ≤ 1**, ranging 0.869 to 0.983.
3. **The single exception, C1 (PF 1.125), is textbook outlier-dependent:**
   5 sessions out of 188 supply 88% of its result, and its sign flips when the
   cutoff moves 30 minutes.

### What this verdict does and does not claim

It claims: **no positive edge was found, and there is a structural reason why.**

It does **not** claim proven negative expectancy. Every configuration's 95%
confidence interval on expectancy straddles zero (A1: −4.71 to +3.04 pts/trade).
At n = 188 this study cannot distinguish any variant from a coin flip. That is
itself the finding: after nine months of real ticks, the setup produces nothing
that rises above noise, while the costs it must pay are large, certain and
measured.

---

## 1. Verification and reconciliation

**Parameter audit — no preset was mixed up.** Every one of the six HTML reports
was checked field by field against its pre-registered preset: `InpConfigId`,
cutoff, `InpSlMode`, `InpMaxReversals`, `InpMagic`, plus the ten common inputs
(zone 08:55–09:00, TP ×1.0, overshoot skip, timezone model, volume). All six
match exactly, all on DE40 / M1 / 2025.12.01–2026.09.01 / 100% real ticks.

**Report ↔ CSV reconciliation.**

| cfg | report trades | CSV sessions | report W/L | CSV W/L | report PF | CSV PF | net money |
|---|---|---|---|---|---|---|---|
| A1 | 188 | 188 | 106/82 | 106/82 | 0.93 | 0.935 | −1.99 ✓ |
| A2 | 188 | 188 | 106/82 | 106/82 | 0.93 | 0.935 | −1.99 ✓ |
| B1 | 188 | 188 | 138/50 | 138/50 | 0.87 | 0.869 | −5.09 ✓ |
| B2 | 188 | 188 | 152/36 | 152/36 | 0.98 | 0.983 | −0.79 ✓ |
| C1 | **267** | 188 | 168/99 | 110/78 | 1.07 | 1.125 | +2.59 ✓ |
| C2 | **267** | 188 | 169/98 | 110/78 | 0.97 | 0.965 | −1.35 ✓ |

The C1/C2 apparent discrepancy is definitional, not an error: MT5 counts each
*position* as a trade while the CSV holds one row per *session*. C1 and C2 each
contain 79 reversals, and 188 + 79 = 267 exactly. Net money reconciles to the
cent in all six.

**The A2 prediction, recorded before A2 was run, is confirmed.** A1 produced zero
TIME exits, so `RESULTS.md` predicted A2 must be identical. Across all 188
sessions there are **zero differences in any trade field** (entry, exit, price,
P&L, MAE/MFE, levels) and the net differs by 0.0000 pts. Six diagnostic columns
do differ — `sessionTicks`, `avgSpreadSession`, `breakoutCount`,
`breakoutSequence`, `doubleBreakout`, `oppositeBreakTime` — because the session
record is snapshotted when the session ends and breakout tracking runs to the
cutoff, so A2 simply *observes* a 30-minute-longer window. A consequence worth
recording: **`doubleBreakout` counts are not comparable across cutoffs**
(A1 sees 113, A2 sees 127 on identical trades).

**All six configurations share the same 188 entries** — zero differences in any
entry field. Phase 1 therefore tested *one entry signal against six exit
treatments*. None rescued it.

---

## 2. Master results

| cfg | trades | win% | avg win | avg loss | expectancy | PF | net pts | max DD | streak | t |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 188 | 56.4% | +21.11 | −29.20 | **−0.834** | **0.935** | **−156.71** | 524.7 | 7 | −0.42 |
| A2 | 188 | 56.4% | +21.11 | −29.20 | **−0.834** | **0.935** | **−156.71** | 524.7 | 7 | −0.42 |
| B1 | 188 | 73.4% | +20.58 | −65.33 | **−2.271** | **0.869** | **−426.94** | 782.2 | 4 | −0.70 |
| B2 | 188 | 80.9% | +20.50 | −88.07 | **−0.289** | **0.983** | **−54.32** | 619.6 | 3 | −0.08 |
| C1 | 188 | 58.5% | +20.85 | −26.14 | **+1.356** | **1.125** | **+254.99** | 491.1 | 7 | +0.55 |
| C2 | 188 | 58.5% | +20.85 | −30.48 | **−0.444** | **0.965** | **−83.55** | 759.3 | 7 | −0.15 |

Note B1/B2's win rates of 73–81%. **High win rate, negative expectancy** — the
exact trap the pre-registration warned against. Removing the stop converts many
small losses into small wins and a few into catastrophic ones (worst MAE −217.8
pts), which is why B2 wins four times out of five and still loses money.

### Significance

| cfg | expectancy | sd | 95% CI | zero inside? |
|---|---|---|---|---|
| A1 | −0.834 | 27.11 | −4.71 … +3.04 | yes |
| B1 | −2.271 | 44.59 | −8.65 … +4.10 | yes |
| B2 | −0.289 | 48.60 | −7.24 … +6.66 | yes |
| C1 | +1.356 | 33.87 | −3.49 … +6.20 | yes |
| C2 | −0.444 | 41.51 | −6.38 … +5.49 | yes |

---

## 3. Why it fails — two measured mechanisms

### 3.1 A structural payoff asymmetry, present on 100% of trades

Fills land a mean **2.99 pts past the zone edge** (mean zone range 24.63). Since
TP sits at `edge + range` while the stop sits at the *opposite* edge:

```
reward = range − gap      risk = range + gap      risk − reward = 2 × gap
```

Predicted asymmetry 5.98 pts; measured 5.97. This is arithmetic, not variance.

| cfg | avg win | avg loss | W/L ratio | win% achieved | win% needed |
|---|---|---|---|---|---|
| A1 | +21.11 | −29.20 | 0.72 | 56.4% | **58.0%** |
| B1 | +20.58 | −65.33 | 0.31 | 73.4% | **76.0%** |
| B2 | +20.50 | −88.07 | 0.23 | 80.9% | **81.1%** |
| C1 | +20.85 | −26.14 | 0.80 | 58.5% | 55.6% |
| C2 | +20.85 | −30.48 | 0.68 | 58.5% | **59.4%** |

Every configuration except C1 falls short of its own break-even win rate, most of
them by 1.6–2.6 points. The setup is a near-coin-flip at a payoff ratio its own
geometry makes unfavourable.

### 3.2 Execution cost, which is what actually removes the money

| cfg | gross (BID-to-BID) | gross PF | net (tradable) | net PF | cost | cost/trade |
|---|---|---|---|---|---|---|
| A1 | **+204.61** | 1.092 | −156.71 | 0.935 | 361.32 | 1.922 |
| B1 | −119.22 | 0.963 | −426.94 | 0.869 | 307.72 | 1.637 |
| B2 | **+258.31** | 1.083 | −54.32 | 0.983 | 312.63 | 1.663 |
| C1 | **+663.93** | 1.364 | +254.99 | 1.125 | 408.94 | 2.175 |
| C2 | **+329.53** | 1.153 | −83.55 | 0.965 | 413.08 | 2.197 |

Read that column pair carefully. **Four of five configurations are profitable on
chart prices and unprofitable on tradable prices.** A backtest that used BID for
both entry and exit would have reported A1 at PF 1.09 and C2 at PF 1.15, and
would have been wrong in both cases.

Mean spread at entry is 2.59 pts (max 15.60) against a mean zone range of 24.63 —
roughly 10% of the entire structure, paid at the moment 51.6% of entries fire,
within one second of the Xetra open.

**Commission was not charged in these runs** (verified: after removing a single
EUR/USD rate the per-trade residual is −0.0009 account currency, i.e. FX drift).
A live account paying DE40 commission would be **worse** than every number here.

---

## 4. The cutoff and reversal effects contradict each other

This is the strongest single argument that what remains is noise.

| change | at one setting | at the other |
|---|---|---|
| cutoff 09:30 → 10:00 | B: **+372.62** pts (B1 → B2) | C: **−338.54** pts (C1 → C2) |
| add one reversal | at 09:30: **+681.93** pts (B1 → C1) | at 10:00: **−29.23** pts (B2 → C2) |

The *same* structural change — extending the session by 30 minutes, or allowing
one reversal — helps enormously in one configuration and hurts comparably in
another. A real mechanism does not behave like that. Two treatments whose sign
depends on an unrelated third parameter are two draws from noise.

(For A, the cutoff change is exactly zero, because no A trade ever survives to
09:30. That is a genuine structural fact, not noise.)

---

## 5. Stability and outlier dependence

### Monthly net points

| month | A1 | B1 | B2 | C1 | C2 |
|---|---|---|---|---|---|
| 2025-12 | −120.2 | +15.6 | +61.8 | −319.5 | −403.2 |
| 2026-01 | −48.2 | −51.7 | −68.2 | −63.7 | −61.2 |
| 2026-02 | +1.5 | +60.7 | +86.5 | +114.3 | +0.3 |
| 2026-03 | −264.8 | −349.1 | −156.0 | −79.2 | −157.1 |
| 2026-04 | −17.9 | −112.3 | −52.7 | +4.5 | +9.5 |
| 2026-05 | +260.9 | +214.6 | +294.6 | +261.0 | +301.0 |
| 2026-06 | +33.3 | +144.5 | +287.7 | +104.5 | −65.0 |
| 2026-07 | −18.9 | −367.3 | −387.9 | +177.7 | +242.1 |
| 2026-08 | +17.7 | +18.1 | −120.1 | +55.5 | +50.1 |
| **total** | **−156.7** | **−426.9** | **−54.3** | **+255.0** | **−83.6** |

No configuration manages more than 6 profitable months out of 9. Every variant
makes money in May 2026 and loses in January — that is a market regime showing
through a shared entry signal, not an edge.

### Outlier sensitivity (pre-registered)

| cfg | full | − best 1 | − top 5 | − top 10 | PF at −top 5 |
|---|---|---|---|---|---|
| A1 | −156.71 | −208.71 | −380.50 | −559.70 | 0.841 |
| B1 | −426.94 | −478.94 | −650.73 | −833.73 | 0.801 |
| B2 | −54.32 | −106.32 | −280.11 | −466.61 | 0.912 |
| **C1** | **+254.99** | **+202.99** | **+31.20** | **−148.00** | **1.015** |
| C2 | −83.55 | −135.55 | −307.34 | −486.54 | 0.871 |

**C1 in detail.** Its five best sessions — 2026-03-23 (+52), 2026-04-02 (+45),
2026-06-24 (+45), 2026-05-29 (+43), 2026-07-08 (+39) — total **+223.79 of its
+254.99**. That is **88% of the result from 2.7% of the sessions**. The other 183
sessions produce **+31.20 points over nine months** at PF 1.015. Remove ten
sessions and C1 is negative.

This is precisely the disqualifying pattern named in the pre-registration.

---

## 6. Risk shape

| cfg | TP% | SL% | TIME% | MAE mean | MAE worst | MFE mean | hold median | hold max |
|---|---|---|---|---|---|---|---|---|
| A1 | 56.4 | 43.6 | 0.0 | −17.62 | −60.60 | +14.76 | 43.5 s | 27.5 min |
| B1 | 72.3 | 0.0 | 27.7 | −35.57 | **−190.80** | +17.61 | 199.2 s | 30.0 min |
| B2 | 77.1 | 0.0 | 22.9 | −39.79 | **−217.80** | +18.56 | 199.2 s | 60.0 min |
| C1 | 88.3 | 0.0 | 11.7 | −23.95 | −138.80 | +21.22 | 111.3 s | 30.0 min |
| C2 | 89.4 | 0.0 | 10.6 | −26.80 | **−241.50** | +21.38 | 111.3 s | 60.0 min |

Drawdowns of 491–782 points dwarf every net result (−427 to +255). Removing the
stop (B, C) buys a higher win rate at the price of an unbounded loss tail: worst
single-session excursions of −191 to −242 points against a mean zone range of 25.

Weekday results swing from −439 to +324 points on n ≈ 37 per cell. Recorded as
the pre-registered stability check; Phase 1 forbids weekday filters, and these
numbers are exactly why that rule is sensible.

---

## 7. What was ruled out, and what was not

**Ruled out:** that the plain mechanical 08:55 breakout, on this instrument, in
this window, with this broker's real spreads, is worth building on. Six
pre-registered exit treatments on one entry signal; five lose, the sixth is five
lucky sessions.

**Not ruled out, and out of scope for Phase 1:**

- A different instrument, broker or spread environment. The result is spread-
  dominated, so a venue with a materially tighter 09:00 spread would change the
  arithmetic — though it would still have to overcome the 2 × gap asymmetry.
- The source trader's discretionary overlay. Phase 1 deliberately tested the
  *dumb mechanical core*, which is the honest thing to test first, and that core
  does not stand on its own.
- Any entry that avoids paying the opening spread, or a TP/SL geometry that is
  not structurally skewed by gap-through. Both are different hypotheses and would
  need their own pre-registration.

**Limitations of this study**, restated plainly: single broker, single symbol,
one nine-month window, no out-of-sample period, no commission modelled (real
trading would be worse), fixed minimum volume, and no modelled slippage beyond
the tester's real spreads. MT5's fill matched the modelled entry on 188/188 A1
trades, so execution modelling itself is sound.

This is a **preliminary** Phase 1 answer. It is not a proven negative, and it is
not the last word on the DAX morning session — it is a clear answer to the one
question that was asked.

---

## 8. Phase 1 run log

| Run | Result |
|---|---|
| TZDIAG | clock verified (EET/EEST, constant Warsaw+1h, tzFlag 0 on all 188 days); 188 of 196 weekdays usable, 8 exchange holidays |
| A1 | −156.71 pts, PF 0.935 |
| A2 | identical to A1 in every trade field (predicted in advance) |
| B1 | −426.94 pts, PF 0.869 |
| B2 | −54.32 pts, PF 0.983 |
| C1 | +254.99 pts, PF 1.125 — 88% from 5 sessions |
| C2 | −83.55 pts, PF 0.965 |

Reproduce any number with:

```bash
python3 analysis/analyze_sessions.py <daxDzida_<CFG>_DE40_sessions.csv>
python3 analysis/analyze_tzdiag.py  <daxDzida_TZDIAG_DE40_days.csv>
```
