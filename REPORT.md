# Rainbet Plinko lists 96% RTP for Rain. Eight of nine boards fall short.

ProvablyFair.org · 12 December 2026

Rainbet advertises **96% return to player (RTP)** for Plinko’s Rain mode. With its 10,000× payout limit, **eight of nine settings fall short**. Their maximum theoretical returns range from **about 92.15% to 95.82%**.

At 96% RTP, players would expect to lose **$40 per $1,000 wagered** over time.

The gap is largest on **13 rows**, where the expected loss is at least **$78.51 per $1,000 wagered**. That’s nearly twice the cost implied by the rules. The next two largest gaps are on 16 rows and 8 rows.

| Rain board | Expected loss per $1,000 wagered | Extra cost above $40 |
|---|---:|---:|
| 13 rows | At least $78.51 | At least $38.51 |
| 16 rows | At least $62.81 | At least $22.81 |
| 8 rows | At least $59.55 | At least $19.55 |

**Ten rows is the only exception.** The calculation leaves room for a 96% return on that board. Even if we remove every payout limit, seven of the nine boards still fall short.

[Check your board](#check-your-board) · [See what the gap costs players](#what-this-means-for-players) · [Browse the evidence repository](https://github.com/ProvablyFair-org/rainbet-plinko)

## What the rules say

The [game page](https://rainbet.com/casino/originals/plinko) lists a maximum RTP of 99%. The in-game rules give the figure for each mode. Low, Medium and High show 99%. **Rain shows 96%.**

![Rainbet’s Plinko rules show 96.00% for Rain and a separate $1 million cash limit.](evidence/screenshots/rules.png)

Pick a row count between 8 and 16. Each row sends the ball left or right. An ordinary slot applies its multiplier and ends the round. A Rain slot gives you a wheel award from 2× to 100× and another drop at no extra cost. The multipliers stack.

In [round 1,879 of our recording](raw/events.ndjson#L1879), we bet $0.10 on 13 rows. Two consecutive Rain awards took the multiplier to 3 × 50 = 150×. The last ball landed in a 0.3× slot. The [reported payout](normalized/rounds.ndjson#L1879) was **150 × 0.3 = 45×, or $4.50**.

Rainbet’s [in-game Rules](evidence/screenshots/instructions.jpg), [Rain slot tooltip](evidence/screenshots/tooltip.jpg) and its [game description](raw/game-description.txt) give a **10,000× maximum** for the stacked multipliers. We applied it to the whole round.

![Rainbet’s Plinko description states that Rain Mode’s stacking multipliers can reach a 10,000× maximum payout.](evidence/screenshots/description.png)

## Check your board

Changing the number of rows changes the routes to each slot, the payouts and the chance of triggering Rain. The first RTP column gives each board’s **ceiling**, the highest long-run return possible under the rules and odds we captured. The next column shows what the same board would return without a payout limit.

| Rain rows | RTP ceiling at 10,000× | RTP without limits | Minimum expected loss per $1,000 wagered | Minimum extra vs $40 |
|---:|---:|---:|---:|---:|
| 8 | ≤94.044530% | 95.238095% | $59.55 | $19.55 |
| 9 | ≤95.251508% | 95.415064% | $47.48 | $7.48 |
| 10 | ≤96.690105% | 96.721266% | $33.09 | No shortfall established |
| 11 | ≤94.466203% | 95.185315% | $55.33 | $15.33 |
| 12 | ≤95.821168% | 95.980333% | $41.78 | $1.78 |
| 13 | ≤92.148881% | 94.194118% | $78.51 | $38.51 |
| 14 | ≤95.509401% | 96.023850% | $44.90 | $4.90 |
| 15 | ≤95.748653% | 95.898249% | $42.51 | $2.51 |
| 16 | ≤93.718539% | 94.621186% | $62.81 | $22.81 |

*We round RTP ceilings up to six decimal places and dollar minimums down to cents. Unlimited returns use standard rounding to six decimal places. We calculate each figure from the [exact fractions](analysis/returns.json).*

On **14 rows**, removing the maximum brings the return just above 96%. On **13 rows**, removing it raises the return to about 94.19%, still 1.81 percentage points short. The unlimited result on 12 rows is much closer, about 0.02 points short.

## What this means for players

At 96% RTP, a player would expect to lose $40 over a long series of bets totalling $1,000. On **11 rows**, the calculated minimum is **$55.33 per $1,000 wagered**. That’s at least $15.33 more than the rules imply, even though this board sits outside the three largest gaps.

**What counts as $1,000 wagered?** Add up your paid bets on that board, including winnings you bet again. A thousand $1 bets count as $1,000 in wagers, even if you deposited much less. Free Rain drops add nothing to that total. Actual sessions can differ sharply from the long-run figures.

**Does it affect small bets?** On a $1 bet, the 10,000× maximum is $10,000. At $100, it reaches Rainbet’s separate $1 million cash limit. For accepted dollar stakes up to $100, the multiplier limit alone gives the figures above if payouts scale with the stake. The calculation excludes promotions and currency rounding.

## Why the ceiling holds

Imagine two consecutive 100× Rain awards. The running multiplier has reached 10,000×. Does the game pay immediately or drop another ball?

In our calculation, we credit the full 10,000× immediately. Even if the game continues, the round cannot pay more under the stated maximum. If an ordinary slot ends the round first, we credit the accumulated product up to the same limit. **Any other way of settling the round after the first crossing can only match or lower that return.**

We assume independent 50/50 turns, independent wheel draws with the captured probabilities and the recorded payout rules before the limit. If Rainbet uses different odds or adds another payment, it should show how those rules change the calculation.

On 8 rows, 70 of the 256 possible paths reach the centre. Just eight reach each of the two Rain slots. That gives a 16 in 256 chance of Rain, or 6.25%, on each drop. We counted the routes to every slot on every board and included every possible chain of bonus awards. The smallest award is 2×, so even 14 consecutive minimum awards reach the limit.

We checked the [36 paytables and 30 wheel weights](normalized/configurations.json) in two game files and matched every paytable to the [game interface](raw/ui-tables.json). The [published verifier example](evidence/verifier/plinko-published.ts.txt) explains the procedure but uses placeholder payouts. The [mathematical proof and full results](analysis/report.md) show how we calculated the returns with exact fractions and checked them a second way.

## All 2,227 recorded rounds matched

We played Plinko on 11 December 2026. We matched the revealed server seed to its recorded commitment and [replayed all 2,227 rounds in our dataset](sessions/README.md). Every path, slot, bonus award, multiplier and reported payout matched.

The [900 Rain rounds](analysis/replay.json) included 100 bets on each board. Of those, 49 triggered the bonus and five triggered it twice. The largest running multiplier reached 150× and the highest final result was 45×. **No recorded round tested the 10,000× maximum.**

The replays tell us how the game handled bets we actually played. The RTP calculation uses the probabilities and payouts of every possible result, including rare bonus chains.

## Rain was live by 22 July 2025

Rainbet [announced Rain mode on 22 July 2025](https://t.me/Rainbetcom/310). Three days later, a player [bet $0.30 on 16 rows and won $3,000](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=4c3dd3f8-4ee9-4465-8ec5-609a0c927790). We found the bet ID in [an archived copy of Rainbet’s Plinko page](https://arquivo.pt/wayback/20250902160254/https://rainbet.com/casino/originals/plinko). The page also describes a 10,000× maximum.

Using the bet’s revealed seed and a simulation routine in the game files we captured in December 2026, we [reconstructed three Rain awards and an ordinary slot](analysis/history.json). The product was **2 × 18 × 15 × 22 = 11,880×**. That would pay $3,564 without a limit, well below the separate $1 million cash limit. Applying the 10,000× maximum gives exactly $3,000.

![All five displayed Lucky Wins on Rainbet’s Plinko leaderboard show 10,000×.](evidence/screenshots/lucky-wins.png)

The [five wins shown above](evidence/history/README.md) are separate from the July bet. All five show 10,000×. We could also reconstruct [the 22 September 2025 win](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=9175cbbe-38b5-4494-97ca-cb653726ebd6). In both examples the ordinary slot crossed the limit. Rainbet’s own result records list every drop of the five wins ([transcribed here](evidence/history/public-records.json)). In two of them, from 9 December 2025 and 6 March 2026, a Rain award crossed first: 9 × 13 = 117× followed by a 100× award, and 100 × 4 = 400× followed by a 35× award. Both rounds ended on that award at 10,000×, although a Rain bucket normally drops another ball. Both bets predate the 26 March 2026 version change, so they cannot show how a Rain crossing settles today.

**How long have players faced the shortfall?** We can trace Rain back more than 16 months before our 11 December 2026 review. [Rainbet’s verifier](https://rainbet.com/provably-fair/game-verifier/plinko) marks a change on 26 March 2026. The [historical records](evidence/history/README.md) don’t establish when the 96% figure first appeared or when each board used the odds we tested. Our figures apply to the December configuration.

## The finding

**Rainbet lists Rain at 96% RTP. Eight of nine boards cannot reach it under the published 10,000× maximum.** Seven still fall short even with unlimited payouts. Players can change the long-run cost of their bets simply by moving the row selector, yet the rules give them one figure for Rain.

## What Rainbet should do

1. **Show the return before the bet.** Display the RTP for the selected row count after payout limits.
2. **Publish the calculation.** Give the live paytables, bonus odds, any additional awards and the rule for settling a bonus at 10,000×. Show how each board reaches 96%.
3. **Identify affected wagers.** Review winning and losing bets from the first live Rain round. Publish the dates each board used each paytable, set of wheel odds, payout limit and displayed RTP.
4. **Compensate players on all eight affected boards.** Cover eligible wagers on 8, 9, 11, 12, 13, 14, 15 and 16 rows for each period when the return fell short. Publish the calculation and give players a way to check their own wagers.

If you played Rain, keep your bet IDs, dates, stakes, row counts and screenshots of the rules. The expected cost difference alone cannot establish an individual refund or the total cost to players.

## Sources and evidence

[The original Rainbet audit at provably-fair.com](https://provably-fair.com/audits/rainbet) brought this issue to our attention. ProvablyFair.org has no affiliation with provably-fair.com. We independently captured Rainbet’s game files and rules, played and replayed our own bets, checked the historical records and calculated the returns.

[Evidence repository](https://github.com/ProvablyFair-org/rainbet-plinko) · [Commit history](https://github.com/ProvablyFair-org/rainbet-plinko/commits/main)

[Run the checks offline](README.md) · [Browse the evidence](evidence/README.md) · [Trace each claim](claims/claims.md)
