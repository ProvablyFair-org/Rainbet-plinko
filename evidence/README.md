# Evidence guide

[Investigation](../REPORT.md) · [Claim map](../claims/claims.md) · [Machine-readable source index](sources.json) · [Reproduction instructions](../README.md)

We played Plinko, recorded our rounds and captured the public game files on **11 December 2026**. The screenshots of the rules, description and leaderboard date to 12 December. A later visit to a live URL can show different content. The dated copies here define the inputs to this investigation.

## What players could see

| Record | What it shows | How it was preserved |
|---|---|---|
| [In-game Rules](screenshots/rules.png) | 99.00% for Low, Medium and High, 96.00% for Rain and a separate $1 million maximum payout | Screenshot of the RTP section |
| [Maximum in the Rules](screenshots/instructions.jpg) | Rain multipliers stack up to 10,000× | Brave screenshot of the game instructions |
| [Rain tooltip](screenshots/tooltip.jpg) | The award ranges from 2× to 100×, the ball drops again and the maximum is 10,000× | Brave screenshot of the first Rain slot on 16 rows |
| [Rules and tooltip](../raw/rules.txt) | The 10,000× maximum, repeat drop and 2×–100× Rain awards | Transcription of the Rules and one Rain bucket on the 16-row board in Brave |
| [Game description](screenshots/description.png) | The same multiplier maximum on the [public Plinko page](https://rainbet.com/casino/originals/plinko) | Screenshot and [short excerpt](../raw/game-description.txt) reviewed on 12 December |
| [Displayed tables](../raw/ui-tables.json) | Every bucket for 8–16 rows at each of four risk levels | Rendered labels and multiplier attributes read in Brave |
| [Lucky Wins](screenshots/lucky-wins.png) | Five displayed results at 10,000× and a game-level maximum RTP of 99% | Leaderboard screenshot |

The [historical review](history/README.md) covers the five wins in the screenshot and one additional bet found through a 2025 archive. It explains the [launch evidence](history/launch.json) and the two reconstructed results.

We kept the two browser JPEGs byte for byte. We removed text and EXIF metadata from the three PNGs without changing their image data. The [image metadata record](screenshots/metadata.json) gives the original and public hashes, the removed chunk types and hashes of the unchanged compressed image data. The checker validates the public bytes, PNG checksums and image data. Readers can compare the visible text themselves. The Lucky Wins image retains public abbreviated names and displayed amounts.

## Where the numbers come from

[Retrieval metadata](../raw/game-code/captures.json) includes original Rainbet URLs, UTC timestamps, response status, byte counts and SHA-256 hashes. The three archived site files have an added `.txt` extension and are read only as text.

| Asset | Use |
|---|---|
| [2uiwtfi377v2_.js](../raw/game-code/2uiwtfi377v2_.js.txt) | Board multipliers, bonus weights, a SHA-256 simulation routine and HMAC verification logic |
| [095qsbg782oet.js](../raw/game-code/095qsbg782oet.js.txt) | Independently parsed second copy of all boards and wheel weights |
| [3y82mfbz73fkf.js](../raw/game-code/3y82mfbz73fkf.js.txt) | Plinko’s displayed risk labels and RTP values |

The [input checker](../source/independent/inputs.py) requires both sets of board values and wheel weights to agree. It compares bucket by bucket with the interface and checks each advertised percentage against the Rules. The game files use `-1` for a bonus bucket. The interface capture uses `null`. The [normalized file](../normalized/configurations.json) preserves game order and uses `-1`. The 30 wheel percentages come from the game files and sum to 100%.

The [published verifier example](verifier/plinko-published.ts.txt) from [Rainbet’s verifier page](https://rainbet.com/provably-fair/game-verifier/plinko) describes how to form paths and pick weighted awards. Its configuration section contains example eight-row boards and two 1× wheel entries. The paytables used here come from the two archived assets. A matching replay supports the calculation at the sampled outcomes. Client-side code alone cannot establish every live server rule.

## Three questions with different evidence

1. **What return do the rules allow?** The [exact calculation](../analysis/report.md) gives the player the full 10,000× as soon as the running product reaches it. A later settlement restricted to that same maximum can only match or reduce that payment. All awards are at least 2×, so the calculation ends by the fourteenth consecutive bonus. The verifier example’s error guard above drop index 50 cannot affect this ceiling. The separate unlimited comparison allows repeated drops until an ordinary bucket and imposes no limit or error guard.
2. **Can we reproduce the December rounds?** We reproduced [every round in the dataset](../normalized/rounds.ndjson). The [session guide](../sessions/README.md) documents the inputs and the [replay summary](../analysis/replay.json) measures coverage. The observed win total plays no part in the RTP calculation.
3. **What happened on the leaderboard?** We found two revealed seeds among the [five current leaderboard records](history/public-records.json) and the [July archive result](history/launch.json). A separate SHA-256 simulation routine in the first game file limits the running product to 10,000× and can continue after a Rain award. Applying it to the two bets with revealed seeds [reproduces both final results](../analysis/history.json). An ordinary bucket crossed the limit in both reconstructions. Rainbet’s recorded drops for the five leaderboard results show a Rain award crossing first in two of them, and both rounds ended on that award at 10,000×. All five predate the March 2026 version change, so none tells us how a bonus crossing would settle today.

## Scope and integrity

We publish [selected Plinko fields](../raw/events.ndjson), the [retired fairness inputs](../sessions/plinko.json) and a [digest of our original recording](../sessions/archive.json). Private account and bet identifiers, balances, authentication details, unrelated games, replacement seeds and live wagering tools are excluded. The six historical links contain public bet identifiers. Two historical seed pairs are public. Fairness values can link a replay to an existing record.

The [manifest](../manifest.json) inventories every released file except itself and the [checksum list](../SHA256SUMS.txt). The checksum list also covers the manifest. Integrity checks detect differences from the saved files. Authenticating authorship or capture time would require independent confirmation.

[The audit at provably-fair.com](https://provably-fair.com/audits/rainbet) provided the original lead. ProvablyFair.org has no affiliation with that site. We collected our own evidence, played the games and independently calculated these results.
