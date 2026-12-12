# From each finding to the evidence

The [investigation](../REPORT.md) compares the Rain return shown to players with the return implied by Rainbet’s December 2026 game material. The [evidence guide](../evidence/README.md) identifies the sources. Run these checks from the repository root.

```sh
python3 source/independent/check.py
node source/verifier/check.mjs
python3 source/independent/check_history.py
```

The Python check rebuilds the inputs and calculations. The [Node checker](../source/verifier/check.mjs) separately verifies the returns and recorded play. The final command checks both historical reconstructions. Compare the screenshots visually with the transcriptions.

## What Rainbet disclosed

| Claim | Where to check | Scope |
|---|---|---|
| Rain shows 96% RTP. Low, Medium and High show 99%. | [Rules screenshot](../evidence/screenshots/rules.png), [Rules text](../raw/rules.txt) and [display declarations](../raw/game-code/3y82mfbz73fkf.js.txt). The [input checker](../source/independent/inputs.py) compares the four rates. | The game card separately lists a maximum RTP of 99%. The Rules give one figure for Rain across nine row choices. |
| Rain lists a 10,000× payout maximum and a separate $1 million cash maximum. | [Rules panel](../evidence/screenshots/instructions.jpg), [Rain bucket tooltip](../evidence/screenshots/tooltip.jpg), [recorded text](../raw/rules.txt), [game description screenshot](../evidence/screenshots/description.png), [transcription](../raw/game-description.txt) and [cash maximum shown in the panel](../evidence/screenshots/rules.png). | The calculation applies 10,000× to the whole wager. At accepted USD stakes up to $100, that amount cannot exceed $1 million. The wording leaves the order of settlement open. |
| All 36 paytables match the interface. Two game files agree on the 30 weighted bonus awards. | Compare [game file A](../raw/game-code/2uiwtfi377v2_.js.txt), [game file B](../raw/game-code/095qsbg782oet.js.txt) and [displayed buckets](../raw/ui-tables.json) with the [extracted tables and wheel](../normalized/configurations.json). | The interface check covers buckets. Wheel weights come from the game files. The [published verifier example](../evidence/verifier/plinko-published.ts.txt) has placeholder configurations. |

## What the calculations establish

| Claim | How to check | Scope |
|---|---|---|
| Eight of nine Rain settings cannot reach 96% under the captured rules and whole-round maximum. | The [calculator](../source/independent/returns.py) uses exact fractions in two directions. Filter [results](../analysis/returns.json) to `risk = rain` and count `below_advertised`. On 13 rows, the ceiling is 92.148881% rounded up. | The [proof](../analysis/report.md) pays the full maximum at the first crossing. It assumes the recorded probabilities, ordinary payouts and repeated bonus rules below the limit, with no compensating payments. Ten rows permits 96%. Exact live RTP remains unknown. |
| Seven Rain settings remain below 96% with every payout limit removed. | Use `uncapped_return_exact` and `uncapped_below_advertised` in the [same results](../analysis/returns.json). Only 10 and 14 rows exceed 96%. | This comparison repeats each bonus until an ordinary bucket ends the round. It is a hypothetical calculation. |
| The largest minimum expected losses per $1,000 wagered are $78.51 on 13 rows, $62.81 on 16 and $59.55 on 8. | In the [CSV](../analysis/returns.csv), use each Rain board’s exact return ceiling `U`. Loss is at least `1000 × (1 − U)`. Extra cost above the advertised $40 is at least `1000 × (0.96 − U)` where positive. Round down to cents. | Each figure concerns paid stakes on one setting. The analysis excludes currency rounding and promotions. Individual losses, total damages and compensation require additional evidence. |

## What the rounds establish

| Claim | Where to check | Scope |
|---|---|---|
| We reproduced all 2,227 recorded rounds, including 900 Rain rounds. | [Recorded stages](../raw/events.ndjson), [retired seed and checkpoints](../sessions/plinko.json), [replay code](../source/independent/replay.py), [per-round comparison](../normalized/rounds.ndjson) and [summary](../analysis/replay.json). | The [session notes](../sessions/README.md) explain how we recorded and replayed our wagers and what the replay checks. The RTP calculation uses the full tables and wheel. |
| None of the captured Rain rounds tested 10,000×. | The [Rain summary](../analysis/replay.json) shows 100 rounds per board, 49 bonus rounds, 54 spins, a 150× running maximum and a 45× final maximum. | These records cannot resolve the rule at the limit or establish long-run RTP. |
| Rainbet announced Rain was live by 22 July 2025. | [Operator post](https://t.me/Rainbetcom/310), [archive records](../evidence/history/launch.json) and [chronology](../evidence/history/README.md). | There are 507 calendar days to the 11 December 2026 capture. The onset and duration of any shortfall remain unknown. |
| A 16-row Rain wager of $0.30 on 25 July 2025 shows a $3,000 payout. | [Archived and public fields](../evidence/history/launch.json) and [four reconstructed drops](../analysis/history.json) give 2 × 18 × 15 × 22 = 11,880× before limits. | Applying the published maximum reproduces 10,000×. The December 2026 simulation inputs cannot establish all July odds or prove which routine ran. |
| Five separate wins in the December 2026 screenshot showed 10,000×. | [Lucky Wins screenshot](../evidence/screenshots/lucky-wins.png), [bet-panel transcriptions](../evidence/history/public-records.json) and [dates and public links](../evidence/history/README.md). | Only one of these five seeds was revealed. The dates come from the bet panels. The December calculation uses the published rule independently of these examples. |
| Two of the five leaderboard wins crossed 10,000× on a Rain award and ended there. | Rainbet’s [recorded drops](../evidence/history/public-records.json), checked by the [historical checker](../source/independent/check_history.py): 9 × 13 × 100 = 11,700× and 100 × 4 × 35 = 14,000×, both displayed as 10,000×. See [the table](../evidence/history/README.md). | Both bets predate the 26 March 2026 version change. No record shows a Rain crossing under today’s logic. |
| The revealed September 2025 example gives 13 × 50 × 22 = 14,300× before limits and displays 10,000×. | The [historical checker](../source/independent/check_history.py) uses a preserved SHA-256 helper. See the [three reconstructed drops](../analysis/history.json). | The ordinary final bucket first crossed the limit. The reconstruction cannot identify the exact historical implementation or today’s settlement order. |
