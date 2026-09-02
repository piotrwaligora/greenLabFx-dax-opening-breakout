#!/usr/bin/env python3
"""Compute the pre-registered Phase 1 metrics from a research session CSV.

    python3 analysis/analyze_sessions.py <daxDzida_<CFG>_<SYM>_sessions.csv>

Everything is computed in INDEX POINTS from the EA's own per-session record.
Money and MT5's percentage drawdown are near-zero at the 0.01-lot research
volume and carry no information (RESEARCH.md section 7a), so they are reported
only as a cross-check that costs are being applied.
"""
import csv
import sys
from collections import Counter, defaultdict


def f(row, key, default=0.0):
    v = (row.get(key) or "").strip()
    try:
        return float(v)
    except ValueError:
        return default


def drawdown(series):
    """Max peak-to-trough drawdown of a cumulative curve, in points."""
    peak = 0.0
    worst = 0.0
    running = 0.0
    for x in series:
        running += x
        peak = max(peak, running)
        worst = min(worst, running - peak)
    return -worst


def stats(vals):
    n = len(vals)
    if n == 0:
        return 0.0, 0.0, 0.0
    mean = sum(vals) / n
    if n < 2:
        return mean, 0.0, 0.0
    var = sum((x - mean) ** 2 for x in vals) / (n - 1)
    sd = var ** 0.5
    se = sd / (n ** 0.5)
    return mean, sd, (mean / se if se > 0 else 0.0)


def profit_factor(vals):
    gains = sum(x for x in vals if x > 0)
    losses = -sum(x for x in vals if x < 0)
    if losses == 0:
        return float("inf") if gains > 0 else 0.0
    return gains / losses


def block(title):
    print("\n" + "-" * 66)
    print(title)
    print("-" * 66)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"), delimiter=";"))
    if not rows:
        print("FAIL: empty session file")
        return 1

    cfg = rows[0]["configurationId"]
    sym = rows[0]["symbol"]
    print(f"configuration {cfg}   symbol {sym}   "
          f"{rows[0]['date']} -> {rows[-1]['date']}   {len(rows)} sessions")

    # ---------------------------------------------------------- sessions ---
    block("SESSION ACCOUNTING")
    states = Counter(r["sessionState"] for r in rows)
    for k, v in sorted(states.items(), key=lambda kv: -kv[1]):
        print(f"  {k:<28} {v:>4}")
    traded = [r for r in rows if int(r["legCount"] or 0) > 0]
    print(f"  {'-> trades taken':<28} {len(traded):>4}")

    dirs = Counter(r["entryDirection"] for r in traded)
    print(f"  LONG / SHORT                 {dirs.get('LONG', 0)} / {dirs.get('SHORT', 0)}")
    dbl = sum(1 for r in rows if r["doubleBreakout"].strip())
    print(f"  double-breakout days         {dbl}  ({100.0 * dbl / len(rows):.1f}% of sessions)")
    seqs = Counter(r["breakoutSequence"] for r in rows)
    print("  breakout sequences (top 8):")
    for s, c in seqs.most_common(8):
        print(f"      {s or '(none)':<12} {c:>4}")
    bc = [int(r["breakoutCount"] or 0) for r in rows]
    print(f"  breakouts per session: mean {sum(bc)/len(bc):.2f}, max {max(bc)}")

    if not traded:
        print("\nNo trades. Nothing further to compute.")
        return 0

    # ------------------------------------------------------------- core ---
    net = [f(r, "netPnLPoints") for r in traded]
    gross = [f(r, "grossPnLPoints") for r in traded]
    money = [f(r, "netPnLMoney") for r in traded]

    wins = [x for x in net if x > 0]
    losses = [x for x in net if x < 0]
    flats = [x for x in net if x == 0]
    exits = Counter(r["exitReason"] for r in traded)

    block("HEADLINE RESULT (index points, tradable prices)")
    mean, sd, t = stats(net)
    print(f"  trades                       {len(net)}")
    print(f"  net result                   {sum(net):+.2f} pts")
    print(f"  net expectancy per trade     {mean:+.3f} pts   (sd {sd:.2f}, t = {t:+.2f})")
    print(f"  Profit Factor                {profit_factor(net):.3f}")
    print(f"  win rate                     {100.0*len(wins)/len(net):.1f}%  "
          f"({len(wins)}W / {len(losses)}L / {len(flats)} flat)")
    print(f"  average win                  {sum(wins)/len(wins):+.2f} pts" if wins else "  average win  n/a")
    print(f"  average loss                 {sum(losses)/len(losses):+.2f} pts" if losses else "  average loss n/a")
    print(f"  max drawdown                 {drawdown(net):.2f} pts")
    print(f"  net money (cross-check)      {sum(money):+.2f} account ccy")

    block("EXECUTION COST (what the chart promises vs what is tradable)")
    print(f"  gross result (BID-to-BID)    {sum(gross):+.2f} pts")
    print(f"  net result   (tradable)      {sum(net):+.2f} pts")
    print(f"  cost paid                    {sum(gross) - sum(net):.2f} pts "
          f"({(sum(gross)-sum(net))/len(net):.3f} per trade)")
    print(f"  gross expectancy per trade   {sum(gross)/len(gross):+.3f} pts")
    print(f"  gross Profit Factor          {profit_factor(gross):.3f}")
    sp = [f(r, "spreadAtEntry") for r in traded]
    print(f"  spread at entry: mean {sum(sp)/len(sp):.2f}  min {min(sp):.2f}  max {max(sp):.2f} pts")
    slip = [f(r, "mtEntrySlippagePoints") for r in traded]
    nonzero = [x for x in slip if abs(x) > 1e-9]
    print(f"  MT5 fill vs model entry: {len(nonzero)} of {len(slip)} differ, "
          f"mean {sum(slip)/len(slip):+.4f} pts")

    block("EXITS")
    for k, v in sorted(exits.items(), key=lambda kv: -kv[1]):
        sub = [f(r, "netPnLPoints") for r in traded if r["exitReason"] == k]
        print(f"  {k:<18} {v:>4}  ({100.0*v/len(traded):>5.1f}%)   "
              f"sum {sum(sub):+8.2f}   mean {sum(sub)/len(sub):+7.3f} pts")
    tp_hits = exits.get("TP", 0)
    print(f"  TP hit rate                  {100.0*tp_hits/len(traded):.1f}%")

    block("RISK / SHAPE")
    hold = [f(r, "holdingSeconds") for r in traded]
    hold_sorted = sorted(hold)
    print(f"  holding time: mean {sum(hold)/len(hold):.1f}s   "
          f"median {hold_sorted[len(hold)//2]:.1f}s   max {max(hold):.1f}s")
    mae = [f(r, "maePoints") for r in traded]
    mfe = [f(r, "mfePoints") for r in traded]
    print(f"  MAE: mean {sum(mae)/len(mae):+.2f}  worst {min(mae):+.2f} pts")
    print(f"  MFE: mean {sum(mfe)/len(mfe):+.2f}  best  {max(mfe):+.2f} pts")
    rng = [f(r, "zoneRange") for r in rows if f(r, "zoneRange") > 0]
    rng_s = sorted(rng)
    print(f"  zone range: mean {sum(rng)/len(rng):.2f}  median {rng_s[len(rng_s)//2]:.2f}  "
          f"min {min(rng):.2f}  max {max(rng):.2f} pts")

    streak = worst_streak = 0
    for x in net:
        if x < 0:
            streak += 1
            worst_streak = max(worst_streak, streak)
        else:
            streak = 0
    print(f"  longest losing streak        {worst_streak}")

    # ------------------------------------------------------- dependence ---
    block("OUTLIER DEPENDENCE")
    ordered = sorted(net, reverse=True)
    for drop in (0, 1, 5, 10):
        kept = ordered[drop:]
        m, _, tt = stats(kept)
        print(f"  drop top {drop:>2} winners: net {sum(kept):+8.2f} pts   "
              f"expectancy {m:+.3f}   PF {profit_factor(kept):.3f}   t {tt:+.2f}")
    worst_first = sorted(net)
    for drop in (1, 5):
        kept = worst_first[drop:]
        print(f"  drop worst {drop:>2} losers : net {sum(kept):+8.2f} pts   "
              f"expectancy {sum(kept)/len(kept):+.3f}   PF {profit_factor(kept):.3f}")

    # ------------------------------------------------------------ slices --
    def slice_report(label, keyfn, order=None):
        block(f"BY {label}")
        groups = defaultdict(list)
        for r in traded:
            groups[keyfn(r)].append(f(r, "netPnLPoints"))
        keys = order if order else sorted(groups)
        print(f"  {'':<10} {'n':>4} {'net pts':>10} {'expect':>9} {'PF':>7} {'win%':>7}")
        for k in keys:
            v = groups.get(k)
            if not v:
                continue
            w = sum(1 for x in v if x > 0)
            print(f"  {str(k):<10} {len(v):>4} {sum(v):>+10.2f} {sum(v)/len(v):>+9.3f} "
                  f"{profit_factor(v):>7.2f} {100.0*w/len(v):>6.1f}%")

    slice_report("WEEKDAY", lambda r: r["dayOfWeek"], ["Mon", "Tue", "Wed", "Thu", "Fri"])
    slice_report("MONTH", lambda r: r["date"][:7])
    slice_report("DIRECTION", lambda r: r["entryDirection"], ["LONG", "SHORT"])
    slice_report("DOUBLE BREAKOUT", lambda r: "double" if r["doubleBreakout"].strip() else "single")

    return 0


if __name__ == "__main__":
    sys.exit(main())
