# How far back can we trace Rain?

[Rainbet announced that Plinko Rain was live on 22 July 2025](https://t.me/Rainbetcom/310). The public announcement predates our 11 December 2026 capture by **507 calendar days**. Rainbet should review wagers back to the first live round. The records available to us cannot establish 507 days of shortfalls.

## Dated evidence

| Date | Public record | What we can establish |
|---|---|---|
| 5 March 2025 | [Archived game page](https://arquivo.pt/wayback/20250305090457/https://rainbet.com/casino/originals/plinko) | The risk selector in the saved HTML lists Low, Medium and High. One snapshot cannot rule out a separate rollout. |
| 22 July 2025 | [Rainbet’s post](https://t.me/Rainbetcom/310) · [Timestamped embed](https://t.me/Rainbetcom/310?embed=1&mode=tme) | At 15:03 UTC the operator said “Rain mode is live” in a Plinko update. The exact first paid round could be earlier. |
| 25 July 2025 | [Result](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=4c3dd3f8-4ee9-4465-8ec5-609a0c927790) · [Fairness inputs](https://rainbet.com/casino/originals/plinko?modal=bet&tab=fair&betId=4c3dd3f8-4ee9-4465-8ec5-609a0c927790) | At 18:45:21 UTC a $0.30 stake returned $3,000 at 10,000×. The result panel identifies 16-row Rain. |
| 27 July 2025 | [Rainbet on X](https://x.com/rainbetcom/status/1949407917062631873) · [Contemporaneous forum post](https://bitcointalk.org/index.php?topic=5479271.780#msg65629429) | The X post promotes a $10,000 prize. The forum describes a 10,000× target. A challenge alone cannot tell us the payout limit. |
| 2 September 2025 | [Archived Plinko page](https://arquivo.pt/wayback/20250902160254/https://rainbet.com/casino/originals/plinko) | The captured instructions describe stacking and a 10,000× maximum in Rain. Lucky Wins entry 3 contains the July bet ID and settlement. The footer links the operator’s Telegram channel. |
| 25 December 2025 | [Archived Plinko page](https://arquivo.pt/wayback/20251225081141/https://rainbet.com/casino/originals/plinko) | The same maximum appears in the saved Plinko instructions. |
| 26 March 2026 | [Verifier version selector](https://rainbet.com/provably-fair/game-verifier/plinko) | Rainbet marks the start of its current logic at 18:00 UTC. The label alone cannot date a change to paytables, bonus weights, settlement or advertised RTP. |
| 8–9 December 2026 | [Earlier independent reporting](https://provably-fair.com/audits/rainbet) | The original report dates its own source collection and play checks to these days. Our calculation uses our own captures. |
| 11–12 December 2026 | [Game files](../../raw/game-code/captures.json) · [Rules](../../raw/rules.txt) · [RTP](../screenshots/rules.png) · [10,000× limit](../screenshots/description.png) | We recorded our gameplay and the inputs on 11 December. The screenshots show the figures visible to players on 12 December. |

### How to check the archive

The [source record](launch.json) contains the archive links, timestamps, file lengths, fingerprints and selected fields. We checked the original HTML bytes against the Base32 SHA-1 digests in the [Arquivo.pt index](https://arquivo.pt/textsearch?versionHistory=rainbet.com%2Fcasino%2Foriginals%2Fplinko&maxItems=50) and recorded SHA-256 hashes. Use each `original_file` link for the archived bytes. A replay with a toolbar can alter the HTML.

In the [September source](https://arquivo.pt/noFrame/replay/20250902160254id_/https://rainbet.com/casino/originals/plinko), search for the July bet ID and `plinko_instructions`. The page data under `__NEXT_DATA__` contains `props.pageProps.gameDetails.statistics.luckiest_wins` and `props.pageProps.dictionary`. Both September and December captures also include the 10,000× limit in the Rain tooltip text under `rain_mode_multiplier_description`. Those strings document the archived instructions. The [live tooltip capture](../screenshots/tooltip.jpg) shows how the game displayed the rule on 12 December 2026. The archived record establishes the displayed amounts and date. On 12 December 2026, we checked the mode, rows and revealed inputs in Rainbet’s public result and fairness panels.

The Wayback Machine also indexes Plinko pages on [12 July](https://web.archive.org/web/20250712185152/https://rainbet.com/casino/originals/plinko) and [24 July 2025](https://web.archive.org/web/20250724094958/https://rainbet.com/casino/originals/plinko). We could not inspect those pages. The accessible archives did not supply a complete historical set of Rain paytables and wheel weights.

## The July result on a $0.30 stake

The public seed matches its displayed SHA-256 commitment. Using the captured simulation routine and **December 2026** wheel and 16-row table gives the following reconstruction. These are calculated drops. The bet panel shows the final result. Drop and bucket indices start at zero.

| Drop index | Bucket | Factor | Running product |
|---:|---:|---|---:|
| 0 | 4 | Rain 2× | 2× |
| 1 | 4 | Rain 18× | 36× |
| 2 | 4 | Rain 15× | 540× |
| 3 | 2 | Ordinary 22× | 11,880× |

The product would pay $3,564 without a limit. Applying 10,000× gives $3,000, exactly the amount in the archived leaderboard. The $564 difference is a comparison with a hypothetical unlimited round. Rainbet’s published rule caps the multiplier, so this calculation does not establish an unpaid balance.

The [offline checks](../../source/independent/check_history.py) reconstruct July and September using the same simulation helper. See [the calculated paths and tickets](../../analysis/history.json). In each case the ordinary slot crossed first. These two matches support a historical multiplier limit. They cannot establish the odds of unobserved events, which code ran at the time or when the measured RTP gap began.

### A note on the public verifier

Opening the July bet’s verification link on 12 December 2026 and selecting the pre-March source showed **0.2×** in the Outcome panel. The legacy example shown there describes a single path and omits the Rain wheel. We used the separate simulation routine captured from the game for the reconstructions. The interface difference alone cannot establish a settlement error.

## The five wins on the December 2026 leaderboard

The [12 December Lucky Wins screenshot](../screenshots/lucky-wins.png) shows five Plinko results at exactly 10,000×. We inspected the linked bet and fairness panels on 11 December 2026. The dates below come from the bet panels, which include the year. Our December calculation uses the maximum in the [in-game Rules](../../raw/rules.txt).

| Public bet | Rain rows | Multiplier shown | Server seed revealed at review |
|---|---:|---:|---|
| [9 Dec 2025](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=164cd122-170a-4203-9ae9-7376145cf784) | 16 | 10,000× | No |
| [9 Dec 2025](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=26d10d1e-9713-4997-928f-1e29b01d1931) | 8 | 10,000× | No |
| [25 Mar 2026](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=8277cd1c-1666-4de2-a761-f91b03abd32f) | 16 | 10,000× | No |
| [6 Mar 2026](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=9047a2b1-c929-4a47-ba76-c80b176e194a) | 16 | 10,000× | No |
| [22 Sep 2025](https://rainbet.com/casino/originals/plinko?modal=bet&tab=result&betId=9175cbbe-38b5-4494-97ca-cb653726ebd6) | 16 | 10,000× | Yes |

The [transcription](public-records.json) keeps the fairness inputs needed for the fifth result alone, and Rainbet’s recorded drops for all five. Two leaderboard entries showed different dollar equivalents in their individual bet panels. We could not establish conversion timing or hidden precision and make no claim of a payout error from those differences.

### Recorded drops

Rainbet’s public result record for each bet lists every drop: the bucket, the Rain award or ordinary payout, and the running multiplier. We read these records on 11 December 2026. The [historical checker](../../source/independent/check_history.py) confirms each factor against the December table and wheel and multiplies them out.

| Public bet | Drops | Before any limit | First to cross 10,000× | Displayed |
|---|---|---:|---|---:|
| 9 Dec 2025, 16 rows | Rain 4×, Rain 19×, ordinary 500× | 38,000× | Ordinary slot | 10,000× |
| 9 Dec 2025, 8 rows | Rain 9×, Rain 13×, Rain 100× | 11,700× | **Rain award** | 10,000× |
| 25 Mar 2026, 16 rows | Rain 8×, 5×, 6×, 2×, ordinary 22× | 10,560× | Ordinary slot | 10,000× |
| 6 Mar 2026, 16 rows | Rain 100×, Rain 4×, Rain 35× | 14,000× | **Rain award** | 10,000× |
| 22 Sep 2025, 16 rows | Rain 13×, Rain 50×, ordinary 22× | 14,300× | Ordinary slot | 10,000× |

A Rain bucket normally drops another ball. In the two Rain crossings the record ends on the award that crossed the limit, so those rounds ended at 10,000×. In every record the limit was first reached on the last drop, so none shows play continuing after the limit. All five predate the 26 March 2026 version change.

### The 22 September result

Run `python3 source/independent/check_history.py` from the repository root. The [checker](../../source/independent/check_history.py) compares its reconstruction with [the saved calculation](../../analysis/history.json). It reads the archived source as bytes and runs offline.

The revealed server seed hashes to the commitment shown in the public panel. We applied the SHA-256 simulation helper in module 166934 of the [captured game bundle](../../raw/game-code/2uiwtfi377v2_.js.txt) with the [16-row Rain table and wheel](../../normalized/configurations.json). The helper takes the high bit of every fourth hexadecimal digit of the path hash. For a Rain bucket it scales the first 32 bits of a separate hash into the weighted wheel. The code counts both drop and bucket indices from zero.

| Drop index | Bucket | Factor | Running product before limits |
|---:|---:|---:|---:|
| 0 | 4 | Rain 13× | 13× |
| 1 | 12 | Rain 50× | 650× |
| 2 | 2 | Ordinary 22× | 14,300× |

Limiting this product to 10,000× reproduces the displayed $500,000 on a $50 stake. Only the last, ordinary bucket crosses the limit. Immediate payment at the limit, limiting the running product and continuing, and limiting just the final result all agree for this path. A hypothetical $500,000 cash ceiling would also give the same dollar result.

The panel showed the final result without the intermediate drops. Rainbet’s result record lists the same three drops as this reconstruction. The reconstruction cannot establish which routine ran in September 2025, commitment timing, wallet credit or the treatment of a bonus crossing the limit today. These five selected wins do not estimate RTP.
