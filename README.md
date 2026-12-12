# Rainbet Plinko evidence and reproduction

ProvablyFair.org · 12 December 2026 · v1.0.0

Rainbet’s [in-game Rules](evidence/screenshots/rules.png) show **96.00% RTP for Rain**. With the captured paytables, bonus probabilities and stated 10,000× maximum, **eight of nine Rain boards cannot reach 96%**. Even if the player receives the full maximum immediately at the first crossing, the 13-row board can return **at most 92.148881%**. Removing all payout limits still leaves **seven boards below 96%**.

[Read the investigation](REPORT.md) · [See all 36 settings and the proof](analysis/report.md) · [Check each claim](claims/claims.md) · [Explore the evidence](evidence/README.md)

## What a player would expect

At 96%, the expected cost of $1,000 wagered is $40. These three boards show the largest gaps under the stated maximum.

| Rain board | Highest modeled RTP | Minimum expected loss per $1,000 wagered | Minimum extra cost |
|---|---:|---:|---:|
| 13 rows | 92.148881% | $78.51 | $38.51 |
| 16 rows | 93.718539% | $62.81 | $22.81 |
| 8 rows | 94.044530% | $59.55 | $19.55 |

These are long-run figures per paid stake. The model assumes independent fair turns, the captured wheel distribution and repeated drops on Rain awards. It excludes promotions, rounding of money and any separate cash limit. The 10-row ceiling permits 96%. The calculation cannot determine a player’s actual loss or refund.

We played Plinko and reproduced **all 2,227 rounds in our dataset**, including 900 Rain rounds. None tested the maximum. The return ceilings follow from the [published maximum](evidence/screenshots/description.png) and the captured game inputs. How the live server settles a bonus at the threshold remains open.

Rainbet [announced Rain on 22 July 2025](https://t.me/Rainbetcom/310). The [six public 10,000× results](evidence/history/README.md) include a $0.30 bet from 25 July found in an archived leaderboard. The historical evidence cannot date the onset of the calculated shortfall.

## Verify offline

Run from this folder with Python 3.9 or later. The default check uses the standard library, reads the included files and leaves them unchanged.

```sh
python3 source/independent/check.py
```

This checks the captured sources, reconstructs all 36 boards, computes the returns with two exact methods, replays the session, checks both historical examples and compares the generated outputs and file hashes. For just the historical examples, run `python3 source/independent/check_history.py`.

A second implementation uses Node.js 18 or later. It starts from the interface tables and a separate copy of the wheel, checks the exact returns with integer arithmetic and replays every retained round.

```sh
node source/verifier/check.mjs
```

Both checks work without an account, network connection, private ZIP or third-party packages. They place no wagers and never execute archived website code.

## Rebuild

Run the checks against the distributed files first. Rebuilding replaces the derived files, manifest and checksums. Use Python, Node and npm.

```sh
npm run setup
npm run build
npm test
```

`setup` only reports that no packages are needed. `build` runs `python3 source/independent/check.py --write`. `test` runs both the Python and Node checks. Keep unrelated files outside this folder. The release checker enforces an explicit file list.

## What is included

| File | Purpose |
|---|---|
| [Source index](evidence/sources.json) | Dated inputs, URLs, sizes and SHA-256 digests |
| [Rules](raw/rules.txt) · [RTP image](evidence/screenshots/rules.png) · [Game description](evidence/screenshots/description.png) · [10,000× rule](evidence/screenshots/instructions.jpg) · [Rain tooltip](evidence/screenshots/tooltip.jpg) · [Lucky Wins](evidence/screenshots/lucky-wins.png) | What players saw and the limits described |
| [Game assets](raw/game-code/captures.json) · [Interface](raw/ui-tables.json) · [Verifier](evidence/verifier/plinko-published.ts.txt) | First-party references for outcome logic and payouts |
| [Configurations](normalized/configurations.json) | All 36 boards and the 30 wheel weights |
| [Replay inputs](raw/events.ndjson) · [Session guide](sessions/README.md) · [Reconstructed rounds](normalized/rounds.ndjson) | Our recorded wagers, replay method and coverage |
| [Returns CSV](analysis/returns.csv) · [Exact JSON](analysis/returns.json) · [Replay](analysis/replay.json) · [History](analysis/history.json) | Calculations and coverage |
| [Python](source/independent/check.py) · [Node](source/verifier/check.mjs) | Offline checks |
| [Manifest](manifest.json) · [Checksums](SHA256SUMS.txt) | File roles and byte integrity |

Our full session archive stays private to protect account details. We publish a [digest and provenance record](sessions/archive.json) and an [optional comparison tool](source/independent/project_plinko.py) for anyone who already holds that exact archive. The public files contain everything required to reproduce the calculations and replay our Plinko results.

## Credit and corrections

[The Rainbet audit at provably-fair.com](https://provably-fair.com/audits/rainbet) alerted us to the issue. ProvablyFair.org has no affiliation with provably-fair.com. We independently collected the game material, played and recorded our bets, wrote the verification code and calculated the results.

Send corrections or additional evidence to [audit@provablyfair.org](mailto:audit@provablyfair.org). The [license](LICENSE) covers our code under MIT and our original research and data under CC BY 4.0. Third-party materials retain their owners’ rights.
