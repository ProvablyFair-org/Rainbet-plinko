# Plinko returns by setting

The [captured rules](../raw/rules.txt) give Rain a 96% return to player (RTP) and a whole-round maximum of 10,000×. At 96%, the expected cost of $1,000 in paid stakes is $40. Using the [captured payouts and wheel probabilities](../normalized/configurations.json), **8 of 9 Rain settings** fall short even with the most generous treatment of that maximum. Removing all payout ceilings leaves **7 of 9** below 96%.

## Rain

| Rows | RTP ceiling at 10,000× | Uncapped reference | Minimum expected loss per $1,000 wagered | Minimum extra vs $40 |
|---:|---:|---:|---:|---:|
| 8 | ≤94.044530% | 95.238095% | ≥$59.55 | $19.55 |
| 9 | ≤95.251508% | 95.415064% | ≥$47.48 | $7.48 |
| 10 | ≤96.690105% | 96.721266% | ≥$33.09 | No shortfall established |
| 11 | ≤94.466203% | 95.185315% | ≥$55.33 | $15.33 |
| 12 | ≤95.821168% | 95.980333% | ≥$41.78 | $1.78 |
| 13 | ≤92.148881% | 94.194118% | ≥$78.51 | $38.51 |
| 14 | ≤95.509401% | 96.023850% | ≥$44.90 | $4.90 |
| 15 | ≤95.748653% | 95.898249% | ≥$42.51 | $2.51 |
| 16 | ≤93.718539% | 94.621186% | ≥$62.81 | $22.81 |

The 10-row ceiling allows 96%. Its exact live return remains unknown. We round ceilings up to six decimal places and minimum losses down to cents, always starting from the exact values. Other percentages round to the nearest sixth decimal place. All comparisons use fractions before rounding.

For comparison, the arithmetic mean of the nine ceilings is **about 94.82%**. We added the nine exact fractions and divided by nine. This gives every row count equal weight. A return weighted by actual stakes would require wagering data by board. We compare each board separately with the 96% shown in the rules.

Each row represents one fixed board. The figures describe long-run expectations per dollar wagered, including money wagered again after wins. An extra Rain drop carries no new stake. An individual session can differ sharply from the expected result.

## How to reproduce the comparison

1. For `n` rows, count the paths with `k` right moves. Each bucket has probability `C(n, k) / 2^n` under independent fair left and right decisions. The value `-1` marks a Rain bucket.
2. An ordinary bucket multiplies the running product by its payout and ends the round. A Rain bucket multiplies it by a weighted wheel award and grants another drop. The mean wheel award is 5.94625× across 30 outcomes.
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
| 8 | 98.984375% | 98.906250% | 99.062500% |
| 9 | 98.984375% | 99.140625% | 99.062500% |
| 10 | 99.003906% | 98.906250% | 99.062500% |
| 11 | 99.003906% | 99.023438% | 99.160156% |
| 12 | 98.979492% | 98.989258% | 99.116211% |
| 13 | 98.999023% | 98.994141% | 99.086914% |
| 14 | 99.000244% | 98.994141% | 98.978271% |
| 15 | 99.000854% | 98.998413% | 99.026489% |
| 16 | 98.998718% | 98.988342% | 98.976440% |

## Checks and data

The [calculator](../source/independent/returns.py) compares a backward recursion with a forward enumeration. The second method counts binary paths directly and propagates integer ticket counts through successive drops. For its uncapped check, it values each unfinished branch at the first threshold crossing as its product times a fresh round, then solves for that fresh round. Both returns agree exactly on each board and terminal probability sums to one.

The [JSON](returns.json) and [CSV](returns.csv) include exact unit-stake fractions. For Rain, `comparison_return_exact` is the ceiling. For the other modes, it is the ordinary paytable expectation. A blank CSV or null JSON extra-loss field means the comparison establishes no shortfall. Percentages are in percentage units. Calculated returns use the game inputs alone, independently of how the recorded bets happened to turn out.
