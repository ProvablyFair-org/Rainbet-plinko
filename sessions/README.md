# How to read the Plinko capture

We played and recorded Plinko on 11 December 2026. Our recording contains 2,227 successful Plinko responses, including all 900 Rain responses. Each retained request used a USD 0.10 stake. The checker replays the recorded outcomes and compares the payout field on each response. Our last balance check came before the Rain rounds, so the recording cannot establish subsequent account credits for Rain.

We excluded 23 missing responses from the replay and inferred the round counters (nonces) from request order and four checkpoints. These details affect the coverage of our replay. The [RTP calculation](../analysis/report.md) uses Rainbet’s tables, wheel probabilities and payout rules independently of the session.

## Public inputs

[events.ndjson](../raw/events.ndjson) is a field selection from the request and response pairs in their original order. Each line represents one paid bet, even if it contains several Rain drops. Decimal strings preserve numeric values without retaining display formatting. Timestamps, bet and account identifiers, balance data, transport details and unrelated games are omitted.

| Public field | Source | Meaning |
|---|---|---|
| `risk`, `rows` | Request `riskType`, `rowCount` | The extractor checks the risk echoed in the response. |
| `stake` | Request `betAmount` | USD wager |
| `multiplier`, `payout` | Result `multiplier`, `currency_payout` | Final multiplier and reported gross USD return |
| `stages[]` | Result `pathResult[]` | All recorded drops, in order |
| `path`, `bucket`, `bucket_multiplier` | Stage `path`, `bucketIndex`, `bucketMultiplier` | Left is 0 and right is 1. The bucket is the sum of the bits. A value of −1 denotes Rain. |
| `wheel_multiplier`, `accumulated_multiplier` | Stage `rouletteMultiplier`, `accumulatedMultiplier` | Present in Rain mode only. Ordinary buckets have a null wheel award. |

[plinko.json](plinko.json) contains one retired server seed, its recorded SHA-256 commitment, our fixed client seed `pfauditrainbet01` and four readings of the next nonce. A later reading shows a different seed pair and a reset counter. The public file records that observation as a flag and omits the replacement pair. We recorded the reveal separately in our original archive. Hashing the revealed text checks its consistency with the commitment. Independent authentication of the original web responses and timing would require additional evidence.

## Assigning a nonce

Individual responses do not report the nonce. We assign one counter value per paid bet in request order and test each assignment by reconstructing the full response. Checkpoints count retained bets up to each reading.

| Retained bets so far | Next nonce shown | Interpretation |
|---:|---:|---|
| 0 | 0 | Start of the Plinko sequence |
| 1 | 24 | Nonce 0 recorded, then 23 responses missing |
| 788 | 811 | 787 further bets accounted for |
| 2,227 | 2,250 | 1,439 further bets accounted for |

The missing interval runs from nonce 1 to 23 inclusive. Our records attribute it to Low mode on 8 rows. The counter readings establish the gap but cannot verify those settings or payments. The 8-row Low board has 27 retained responses. Other ordinary settings have 50 each and all nine Rain settings have 100 each.

## Replaying a round

[replay.py](../source/independent/replay.py) treats both seeds as UTF-8 text. It follows the path and wheel procedure described by [Rainbet's verifier](https://rainbet.com/provably-fair/game-verifier/plinko) using the [captured configurations](../normalized/configurations.json). The displayed verifier's example tables are placeholders.

1. Use the server seed as the HMAC-SHA256 key. For ordinary modes the message is `client:nonce:plinko:block`. For Rain it is `client:nonce:drop:plinko:block`. Drop and block counters start at zero. Take the first 8–16 bits, most significant first, for the path.
2. A Rain bucket uses a separate message `client:nonce:drop:rain:plinko:block`. Read unsigned big-endian 32-bit words. Scale the ordered percentages by 1,000,000 for a total of 100,000,000 tickets. Reject words at or above 4,200,000,000 before taking the remainder modulo 100,000,000. Two words were rejected in these records.
3. Multiply by the wheel award and drop again, or multiply by the ordinary bucket and finish. After the first drop the procedure floors the running product to two decimal places. Check every reported stage, the final multiplier and the gross payout against stake times multiplier.

[rounds.ndjson](../normalized/rounds.ndjson) links back by one-based `event_line` and adds the inferred nonce and reproduced outcomes. [replay.json](../analysis/replay.json) summarizes the checks. None of the Rain rounds approached 10,000×. The largest running multiplier reached 150× and the largest final multiplier was 45×. These replays cover ordinary play and cannot resolve settlement at the maximum. The long-run return calculation uses the complete probability distribution.

## Private provenance check

The public replay runs entirely on the files above. Custodians of the original ZIP can also use [project_plinko.py](../source/independent/project_plinko.py) to compare both input files byte for byte with a fresh projection. The optional checker pins the archive digest, validates the archive's internal checksums and manifest, and reads the two Plinko recordings in order. It never runs code from the archive. Keep the original ZIP outside the repository.

Original archive SHA-256 `7429c5315d147d84da066a1303ba89d13168e723bf65387336756ea89bdeb452`.
