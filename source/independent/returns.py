"""Compute Plinko returns using exact arithmetic, with two checks on every board."""

import csv
import io
import json
import re
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path


MODES = ("low", "medium", "high", "rain")
ROWS = range(8, 17)
RAIN = -1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fixed(x, places, direction="nearest"):
    """Use integer division even for the last digit of a long exact fraction."""
    scale = 10 ** places
    whole, remainder = divmod(x.numerator * scale, x.denominator)
    if direction == "up":
        whole += int(remainder > 0)
    elif direction == "nearest":
        whole += int(2 * remainder >= x.denominator)
    else:
        require(direction == "down", "Invalid rounding direction")
    sign = "-" if whole < 0 else ""
    units, digits = divmod(abs(whole), scale)
    return f"{sign}{units}.{digits:0{places}d}"


def load_inputs(root):
    rules = (root / "raw/rules.txt").read_text(encoding="utf-8")
    rates = {}
    for mode in MODES:
        hits = re.findall(rf"^{mode.title()}\s+(\d+(?:\.\d+)?)%\s*$", rules, re.M)
        require(len(hits) == 1, f"Missing or ambiguous RTP for {mode}")
        rates[mode] = F(hits[0]) / 100
        expected = 96 if mode == "rain" else 99
        require(100 * rates[mode] == expected, f"Different RTP disclosure for {mode}")
    maximum = re.findall(r"max payout of ([0-9,]+)[x×]", rules)
    require(len(maximum) == 1, "Missing or ambiguous total maximum")
    cap = int(maximum[0].replace(",", ""))
    require(cap == 10_000, "Different Rain maximum")

    data = json.loads((root / "normalized/configurations.json").read_text(encoding="utf-8"),
                      parse_float=F)
    boards = {}
    for board in data["boards"]:
        mode, n = board["risk"], board["rows"]
        require(mode in MODES and type(n) is int and n in ROWS, "Unexpected board")
        require((mode, n) not in boards, f"Duplicate board {mode} {n}")
        buckets = [F(m) for m in board["multipliers"]]
        require(len(buckets) == n + 1, f"Incorrect bucket count for {mode} {n}")
        require(buckets.count(RAIN) == (2 if mode == "rain" else 0),
                f"Incorrect Rain bucket count for {mode} {n}")
        require(all(m == RAIN or m >= 0 and 10 % m.denominator == 0 for m in buckets),
                "Expected nonnegative ordinary payouts in tenths")
        boards[mode, n] = buckets
    require(len(boards) == len(MODES) * len(ROWS), "Missing boards")

    wheel = [(item["multiplier"], F(item["percent"]) / 100) for item in data["wheel"]]
    require(len(wheel) == 30 and sum(p for _, p in wheel) == 1, "Check wheel probabilities")
    require(all(type(w) is int and 2 <= w <= 100 and p > 0 and 100_000_000 % p.denominator == 0
                for w, p in wheel), "Invalid wheel award or weight")
    return rates, cap, boards, wheel


def backwards(buckets, wheel, cap):
    """Condition on the next drop, solving only reachable accumulated products."""
    n = len(buckets) - 1
    mass = defaultdict(F)
    for k, m in enumerate(buckets):
        mass[m] += F(comb(n, k), 2 ** n)
    q = mass.pop(RAIN, F(0))
    direct = sum(m * p for m, p in mass.items())
    factor = q * sum(w * p for w, p in wheel)
    require(factor < 1, "Uncapped model needs a convergent continuation")
    unbounded = direct / (1 - factor)
    if not q:
        return direct, unbounded, q, direct

    @lru_cache(maxsize=None)
    def value(a):
        if a >= cap:
            return F(cap)
        ordinary = sum(p * min(cap, a * m) for m, p in mass.items())
        bonus = q * sum(p * value(min(cap, a * w)) for w, p in wheel)
        return ordinary + bonus

    return value(1), unbounded, q, direct


def forwards(buckets, wheel, cap):
    """Enumerate paths and push integer counts forward one drop at a time.

    All states at the same depth share a denominator. Ordinary branches get
    the wheel's full ticket count because no wheel is drawn on those paths.
    """
    n = len(buckets) - 1
    routes = Counter(bin(path).count("1") for path in range(1 << n))
    paying = Counter()
    rain_routes = 0
    for slot, count in routes.items():
        if buckets[slot] == RAIN:
            rain_routes += count
        else:
            paying[int(10 * buckets[slot])] += count
    tickets = [(w, int(p * 100_000_000)) for w, p in wheel]
    total = sum(freq for _, freq in tickets)
    require(total == 100_000_000, "Invalid wheel ticket count")
    active = {1: 1}
    denominator = 1
    probability = paid = ordinary_value = continued_value = F(0)
    while active:
        denominator *= (1 << n) * total
        later = Counter()
        ended = paid_tenths = ordinary_tenths = continued = 0
        for a, paths in active.items():
            for tenths, count in paying.items():
                weight = paths * count * total
                ended += weight
                ordinary_tenths += weight * a * tenths
                final = min(10 * cap, a * tenths) if rain_routes else a * tenths
                paid_tenths += weight * final
            if rain_routes:
                for w, freq in tickets:
                    weight = paths * rain_routes * freq
                    if a * w >= cap:
                        ended += weight
                        paid_tenths += weight * cap * 10
                        # No-limit continuation has value a*w times a fresh round.
                        continued += weight * a * w
                    else:
                        later[a * w] += weight
        probability += F(ended, denominator)
        paid += F(paid_tenths, 10 * denominator)
        ordinary_value += F(ordinary_tenths, 10 * denominator)
        continued_value += F(continued, denominator)
        active = later
    require(probability == 1, "Forward calculation lost probability mass")
    require(continued_value < 1, "Uncapped continuation does not converge")
    return paid, ordinary_value / (1 - continued_value), probability


def calculate(rates, cap, boards, wheel):
    results = []
    for mode in MODES:
        for n in ROWS:
            table = boards[mode, n]
            comparison, uncapped, q, direct = backwards(table, wheel, cap)
            check, reference, mass = forwards(table, wheel, cap)
            require((comparison, uncapped) == (check, reference),
                    f"Independent calculations disagree for {mode} {n}")
            gap = rates[mode] - comparison
            results.append({
                "risk": mode,
                "rows": n,
                "advertised_rtp_percent": fixed(100 * rates[mode], 2),
                "comparison_type": "upper_bound" if q else "ordinary_paytable",
                "comparison_rtp_percent": fixed(100 * comparison, 6, "up" if q else "nearest"),
                "uncapped_rtp_percent": fixed(100 * uncapped, 6),
                "below_advertised": comparison < rates[mode],
                "uncapped_below_advertised": uncapped < rates[mode],
                "minimum_expected_loss_per_1000": fixed(1000 * (1 - comparison), 2, "down"),
                "minimum_extra_loss_per_1000": fixed(1000 * gap, 2, "down") if gap > 0 else None,
                "comparison_return_exact": str(comparison),
                "uncapped_return_exact": str(uncapped),
                "rain_probability_exact": str(q),
                "ordinary_contribution_exact": str(direct),
                "terminal_probability_exact": str(mass),
            })
    rain = [r for r in results if r["risk"] == "rain"]
    return {
        "gross_multiplier_cap": cap,
        "wheel_mean_exact": str(sum(w * p for w, p in wheel)),
        "rain_below_advertised": sum(r["below_advertised"] for r in rain),
        "uncapped_rain_below_advertised": sum(r["uncapped_below_advertised"] for r in rain),
        "results": results,
    }


def report(data):
    rain = [r for r in data["results"] if r["risk"] == "rain"]
    standard = {(r["rows"], r["risk"]): r["comparison_rtp_percent"]
                for r in data["results"] if r["risk"] != "rain"}
    lines = []
    for row in rain:
        extra = row["minimum_extra_loss_per_1000"]
        cost = f"${extra}" if extra is not None else "No shortfall established"
        lines.append(f'| {row["rows"]} | ≤{row["comparison_rtp_percent"]}% | '
                     f'{row["uncapped_rtp_percent"]}% | ≥${row["minimum_expected_loss_per_1000"]} | '
                     f'{cost} |')
    equal_mean = sum(F(r["comparison_return_exact"]) for r in rain) / len(rain)
    rain_table = "\n".join(lines)
    other_table = "\n".join(
        f"| {n} | " + " | ".join(standard[n, mode] + "%" for mode in MODES[:-1]) + " |"
        for n in ROWS)
    return f"""# Plinko returns by setting

The [captured rules](../raw/rules.txt) give Rain a 96% return to player (RTP) and a whole-round maximum of 10,000×. At 96%, the expected cost of $1,000 in paid stakes is $40. Using the [captured payouts and wheel probabilities](../normalized/configurations.json), **{data['rain_below_advertised']} of 9 Rain settings** fall short even with the most generous treatment of that maximum. Removing all payout ceilings leaves **{data['uncapped_rain_below_advertised']} of 9** below 96%.

## Rain

| Rows | RTP ceiling at 10,000× | Uncapped reference | Minimum expected loss per $1,000 wagered | Minimum extra vs $40 |
|---:|---:|---:|---:|---:|
{rain_table}

The 10-row ceiling allows 96%. Its exact live return remains unknown. We round ceilings up to six decimal places and minimum losses down to cents, always starting from the exact values. Other percentages round to the nearest sixth decimal place. All comparisons use fractions before rounding.

For comparison, the arithmetic mean of the nine ceilings is **about {fixed(100 * equal_mean, 2)}%**. We added the nine exact fractions and divided by nine. This gives every row count equal weight. A return weighted by actual stakes would require wagering data by board. We compare each board separately with the 96% shown in the rules.

Each row represents one fixed board. The figures describe long-run expectations per dollar wagered, including money wagered again after wins. An extra Rain drop carries no new stake. An individual session can differ sharply from the expected result.

## How to reproduce the comparison

1. For `n` rows, count the paths with `k` right moves. Each bucket has probability `C(n, k) / 2^n` under independent fair left and right decisions. The value `-1` marks a Rain bucket.
2. An ordinary bucket multiplies the running product by its payout and ends the round. A Rain bucket multiplies it by a weighted wheel award and grants another drop. The mean wheel award is {fixed(F(data['wheel_mean_exact']), 5)}× across 30 outcomes.
3. Start at `a = 1`. On a Rain award that reaches or exceeds 10,000×, pay exactly 10,000× immediately. Clip ordinary terminal products at the same maximum.

With `q` the chance of a Rain bucket, `p[k]` the chance of bucket `k`, and `b[w]` the wheel probability of award `w`, evaluate the following recursion at 1.

```text
V(a) = 10000                                      if a >= 10000
V(a) = sum over ordinary k of p[k] × min(10000, a × multiplier[k])
     + q × sum over awards w of b[w] × V(a × w)   otherwise
```

Every award is at least 2×, so at most 14 consecutive awards reach the threshold. For the unlimited comparison, let `S` be the probability-weighted ordinary payout on one drop. The return `R` solves `R = S + q × mean(wheel) × R`. The continuation factor is below 1 on every board.

### Check the 13-row result by hand

There are 8,192 equally likely paths. The two Rain buckets require 3 or 10 right moves, with 286 paths each. The chance of a Rain award on a single drop is therefore `572 / 8192 = 143 / 2048`. Weighting the ordinary payouts by their path counts gives `S = 22563 / 40960`. Every wheel award is an integer and every ordinary multiplier is in tenths, so flooring the product to two decimal places leaves it unchanged.

With the [wheel weights](../normalized/configurations.json), the mean award is `4757 / 800`. For the **unlimited** comparison, calculate `(22563 / 40960) / (1 − (143 / 2048) × (4757 / 800)) = 100280 / 106461`, or 94.194118%. For the **10,000× ceiling**, individual awards matter. Two successive 100× Rain awards already reach the maximum. The recursion above assigns that branch the entire 10,000× and evaluates all other branches with their own products. The result rounds up to 92.148881%.

## Why the ceiling holds

Consider two settlements using the same path and bonus awards up to the first crossing. If an ordinary bucket ends the round first, both use the same clipped product. If a Rain award crosses the threshold first, our comparison already gives the player the full amount allowed for the round. A later settlement under that maximum can pay at most the same amount. This proves the bound without having to infer the exact stopping order. Stopping immediately can sometimes help compared with continuing an unlimited game, so we compute the two scenarios separately.

The proof assumes the captured tables and independent wheel draws apply below the threshold, the ordinary product rule holds and no extra payment or changed probability compensates for the limit. The actual server return could be lower. A different rule outside these assumptions would require its own calculation. We exclude promotions, monetary rounding and any additional dollar limit. At a $0.10 stake, 10,000× is $1,000, well below the separate $1 million cash maximum.

## Other risk settings

The rules list Low, Medium and High at 99%. For these boards, the table below gives the exact paytable expectation rounded to six decimal places using the same path probabilities. There are no bonus continuations on these settings.

| Rows | Low | Medium | High |
|---:|---:|---:|---:|
{other_table}

## Checks and data

The [calculator](../source/independent/returns.py) compares a backward recursion with a forward enumeration. The second method counts binary paths directly and propagates integer ticket counts through successive drops. For its uncapped check, it values each unfinished branch at the first threshold crossing as its product times a fresh round, then solves for that fresh round. Both returns agree exactly on each board and terminal probability sums to one.

The [JSON](returns.json) and [CSV](returns.csv) include exact unit-stake fractions. For Rain, `comparison_return_exact` is the ceiling. For the other modes, it is the ordinary paytable expectation. A blank CSV or null JSON extra-loss field means the comparison establishes no shortfall. Percentages are in percentage units. Calculated returns use the game inputs alone, independently of how the recorded bets happened to turn out.
"""


def build(root: Path) -> dict[str, bytes]:
    data = calculate(*load_inputs(root))
    table = io.StringIO(newline="")
    writer = csv.DictWriter(table, fieldnames=list(data["results"][0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data["results"])
    return {
        "analysis/returns.json": (json.dumps(data, indent=2) + "\n").encode("utf-8"),
        "analysis/returns.csv": table.getvalue().encode("utf-8"),
        "analysis/report.md": report(data).encode("utf-8"),
    }
