# greenLabFx: DAX Opening-Range Breakout

A **greenLabFx** research project by greenLab: forex and CFD strategy research, done in the open.

**Does the popular "08:55 DAX breakout" make money once you pay real spreads?** This is a pre-registered,
reproducible falsification study of a simple opening-range breakout on the German DAX 40 index, backtested in the
MetaTrader 5 strategy tester on 19 million real ticks.

> **Verdict: NO EDGE.** Five of six pre-registered variants lose money; the sixth earns 88% of its result from five
> sessions out of 188. Not investment advice. This repository is research, not a trading system.

## The result in one table

Same 188 entries (Dec 2025 - Aug 2026, TickmillEU DE40, 100% real-tick history), six exit treatments fixed in advance:

| Variant | Stop | Exit by | Win rate | Profit factor | Net (index points) |
|---|---|---|---|---|---|
| A1 | opposite zone edge | 09:30 | 56.4% | 0.935 | -156.7 |
| A2 | opposite zone edge | 10:00 | 56.4% | 0.935 | -156.7 |
| B1 | none | 09:30 | 73.4% | 0.869 | -426.9 |
| B2 | none | 10:00 | 80.9% | 0.983 | -54.3 |
| C1 | none, one reversal | 09:30 | 58.5% | 1.125 | +255.0 (88% from 5 sessions) |
| C2 | none, one reversal | 10:00 | 58.5% | 0.965 | -83.6 |

Two measured reasons it fails:

1. **The spread eats the edge.** Four of five variants are profitable on chart (BID-to-BID) prices and unprofitable on
   tradable (ASK in, BID out) prices. A naive backtest would have reported A1 at PF 1.09 and called it a strategy.
2. **The geometry is skewed against it.** Entries fill on average 3 points past the zone edge, which shrinks the
   reward and grows the risk by the same amount: predicted asymmetry 5.98 points, measured 5.97.

## Why C1 was rejected even though it made money

C1 is the only variant in profit (+255 points, PF 1.125). The pre-registered rules say profitability that is clearly
unstable or outlier-dependent still counts as NO EDGE, and C1 fails on every check:

1. **Five sessions make the result.** Its five best days out of 188 supply +224 of the +255 points: 88% of the profit
   from 2.7% of the sessions. The other 183 sessions earn +31 points over nine months (PF 1.015). Remove the ten best
   days and C1 is negative (-148).
2. **Moving the exit by 30 minutes flips the sign.** C1 and C2 differ only in the cutoff (09:30 vs 10:00): C1 earns
   +255, C2 loses -84. The same change in the B variants helps by +373 instead of hurting. A real mechanism does not
   change direction with an unrelated parameter; noise does.
3. **It is not statistically significant.** The 95% confidence interval on expectancy is -3.49 to +6.20 points per
   trade (t = 0.55). At 188 sessions it cannot be told apart from a coin flip.
4. **It pays the most costs, and commission was not charged.** Reversals mean 267 positions instead of 188 and the
   highest cost per trade (2.18 points). With a live account's DE40 commission the +31 points from ordinary days
   would disappear.
5. **It is unstable month to month.** December -320, March -79, May +261: a market regime showing through, not a
   steady edge.

There is also a selection effect: all six variants share the same 188 entries, and when several versions of one setup
are tested, one of them is likely to finish in profit by chance. Picking the winner after the fact is the
multiple-testing trap the pre-registration exists to prevent.

Treating C1 seriously would take its own pre-registered study on data not yet seen (another period or broker), with
commission included.

Full analysis, confidence intervals, monthly stability and outlier tests: [RESULTS.md](RESULTS.md).

## How the study was made trustworthy

The question was narrow on purpose, and most of the work went into making sure the answer could not be wrong for a
boring reason.

- **Pre-registration.** Strategy rules, the six variants, the metrics and the verdict rules were written down in
  [RESEARCH.md](RESEARCH.md) before any backtest ran. No optimisation, no parameter search, no filters added later.
- **One source of truth for the logic.** The research state machine is written in the common subset of MQL5 and C++,
  so the regression suite compiles and tests *the same files* MetaEditor builds into the Expert Advisor.
- **Tests that prove they bite.** A deterministic C++ regression suite covers zone boundaries to the millisecond,
  BID/ASK fill semantics, gap-through entries, SL/TP ordering, double breakouts and DST switches. A mutation check
  breaks fourteen critical behaviours one at a time and fails if the suite stays green.
- **Timezone verified, not assumed.** A five-minute window is worthless if the clock is one hour out. A dedicated
  diagnostic run confirmed the broker clock (EET/EEST, constant Warsaw + 1 h) on all 188 days before the first
  research run.
- **Reconciled evidence.** Every MT5 report was checked field by field against its preset, and report totals were
  reconciled with the per-session CSVs to the cent. A prediction recorded before one run (A2 identical to A1) was
  confirmed afterwards.

## Repository layout

| Path | What it is |
|---|---|
| [RESEARCH.md](RESEARCH.md) | the pre-registration: question, rules, variants, metrics, verdict rules |
| [RESULTS.md](RESULTS.md) | real MT5 results and the verdict |
| `MQL5/Include/daxDzida/` | timezone/DST mathematics and the research state machine |
| `MQL5/Experts/daxDzida/` | thin MT5 adapter: ticks in, orders and CSV out |
| `MQL5/Presets/` | the six pre-registered presets plus the timezone diagnostic, generated from one script |
| `analysis/` | scripts that reproduce every number in RESULTS.md from the tester CSVs |
| `tests/` | regression suite, mutation check, MQL5 pre-flight syntax check |
| `tools/` | one-command MetaEditor build for Windows, with tests for its log parser |

## Running it

```bash
./tests/run_tests.sh        # regression tests, EA pre-flight, CSV schema, preset/matrix agreement
./tests/mutation_check.sh   # proves the suite catches broken logic
```

On Windows with MetaTrader 5 installed, `tools\compile.cmd` builds the EA; see [docs/MT5_SETUP.md](docs/MT5_SETUP.md).
The EA refuses to run outside the MT5 strategy tester.

## Limitations

Single broker, single symbol, one nine-month window, no out-of-sample period, no commission charged (live trading
would be worse), minimum fixed volume. Every 95% confidence interval on expectancy includes zero: this is a clear
"not worth pursuing", not a proven negative.

## Tools

MQL5, C++, Python, PowerShell, Bash. Built with Claude Code; research design, decisions and every backtest run by the
author.
