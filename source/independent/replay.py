"""Offline verification of the retained Plinko paths and reported payouts."""
from collections import Counter
from decimal import Decimal, ROUND_FLOOR
from hashlib import sha256
import hmac
import json
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return format(value.normalize(), "f")


def encode(record):
    return json.dumps(record, separators=(",", ":"), sort_keys=True)


def read_config(root):
    source = root / "normalized/configurations.json"
    config = json.loads(source.read_bytes(), parse_float=Decimal)
    tables = {}
    for board in config["boards"]:
        key = board["risk"], board["rows"]
        values = list(map(Decimal, board["multipliers"]))
        require(key not in tables and len(values) == key[1] + 1, "Bad Plinko board")
        tables[key] = values
    require(set(tables) == {(m, r) for m in ("low", "medium", "high", "rain")
                            for r in range(8, 17)}, "Incomplete Plinko board set")
    wheel = []
    for slot in config["wheel"]:
        scaled = Decimal(slot["percent"]) * 1_000_000
        require(scaled == int(scaled) and scaled > 0, "Invalid wheel weight")
        wheel.append((Decimal(slot["multiplier"]), int(scaled)))
    require(len(wheel) == 30 and sum(w for _, w in wheel) == 100_000_000,
            "Incomplete wheel")
    return tables, wheel


def read_session(root):
    session = json.loads((root / "sessions/plinko.json").read_bytes())
    key, client = session["server_seed"], session["client_seed"]
    require(re.fullmatch("[0-9a-f]{64}", key) and re.fullmatch("[a-z0-9]{16}", client),
            "Session format differs from the reviewed capture")
    # The key and commitment use UTF-8 seed text, including all hexadecimal digits.
    require(sha256(key.encode()).hexdigest() == session["commitment"], "Seed mismatch")
    require(session["rotation_observed"] is True, "Missing rotation record")
    points = [(p["after_rounds"], p["next_nonce"]) for p in session["checkpoints"]]
    require(points == [(0, 0), (1, 24), (788, 811), (2227, 2250)],
            "Unexpected checkpoint positions")
    nonces, gaps = [], []
    for (i, start), (j, stop) in zip(points, points[1:]):
        after = start + j - i
        require(stop >= after, "Reused nonce in capture")
        nonces.extend(range(start, after))
        if stop > after:
            gaps.append([after, stop - 1])
    require(gaps == session["missing_nonces"], "Missing interval differs from checkpoints")
    return key.encode(), client, nonces, sum(b - a + 1 for a, b in gaps)


def words(key, prefix):
    block = 0
    while True:
        digest = hmac.digest(key, f"{prefix}:{block}".encode(), "sha256")
        for i in range(0, len(digest), 4):
            yield int.from_bytes(digest[i:i + 4], "big")
        block += 1


def spin(key, prefix, wheel):
    total = sum(w for _, w in wheel)
    limit = (2 ** 32 // total) * total
    for rejected, word in enumerate(words(key, prefix)):
        if word >= limit:
            continue
        ticket = word % total
        for multiplier, weight in wheel:
            if ticket < weight:
                return multiplier, rejected
            ticket -= weight
        raise ValueError("Ticket outside wheel")


def reproduce(key, client, nonce, risk, rows, table, wheel):
    """Recreate the published outcome procedure only within the observed range."""
    stages = []
    discarded = 0
    running = Decimal(1)
    for index in range(51):
        suffix = f":{index}" if risk == "rain" else ""
        word = next(words(key, f"{client}:{nonce}{suffix}:plinko"))
        path = [(word >> (31 - i)) & 1 for i in range(rows)]
        slot = sum(path)
        bucket = table[slot]
        stage = {"path": path, "bucket": slot, "bucket_multiplier": number(bucket)}
        award = None
        if bucket == -1:
            require(risk == "rain", "Unexpected Rain bucket")
            award, skipped = spin(key, f"{client}:{nonce}:{index}:rain:plinko", wheel)
            discarded += skipped
        factor = award if award is not None else bucket
        running = factor if not index else (running * factor).quantize(
            Decimal("0.01"), rounding=ROUND_FLOOR)
        if risk == "rain":
            stage["wheel_multiplier"] = number(award) if award is not None else None
            stage["accumulated_multiplier"] = number(running)
        stages.append(stage)
        if award is None:
            return stages, running, discarded
    raise ValueError("Published recursion guard reached")


def build(root: Path) -> dict[str, bytes]:
    tables, wheel = read_config(root)
    key, client, nonces, missing = read_session(root)
    events = (root / "raw/events.ndjson").read_bytes().splitlines()
    require(len(nonces) == len(events), "Response count differs from checkpoint coverage")
    normalized, rain_stage_max, rain_final = [], [], []
    amounts, coverage, spins = Counter(), Counter(), Counter()
    for line, (raw, nonce) in enumerate(zip(events, nonces), start=1):
        record = json.loads(raw)
        risk, rows = record["risk"], record["rows"]
        require((risk, rows) in tables, f"Unknown setting at event {line}")
        table = tables[risk, rows]
        stages, multiplier, rejected = reproduce(key, client, nonce, risk, rows, table, wheel)
        stake = Decimal("0.1")
        payout = stake * multiplier
        expected = {
            "risk": risk, "rows": rows, "stake": number(stake),
            "stages": stages, "multiplier": number(multiplier), "payout": number(payout),
        }
        # Compare the complete projection, including every bit and every reported factor.
        for field, value in expected.items():
            require(encode(record[field]) == encode(value), f"{field} mismatch at event {line}")
        require(set(record) == set(expected), f"Extra fields at event {line}")
        prizes = [s["wheel_multiplier"] for s in stages if s.get("wheel_multiplier")]
        normalized.append(encode({
            "event_line": line, "inferred_nonce": nonce, "risk": risk, "rows": rows,
            "buckets": [s["bucket"] for s in stages], "wheel_multipliers": prizes,
            "wheel_words_rejected": rejected, "multiplier": number(multiplier),
            "stake": number(stake), "payout": number(payout),
        }))
        coverage[risk, rows] += 1
        amounts[risk, rows] += payout
        if risk == "rain":
            spins[len(prizes)] += 1
            rain_final.append(multiplier)
            rain_stage_max.append(max(Decimal(s["accumulated_multiplier"]) for s in stages))

    settings, by_mode = [], Counter()
    for risk, rows in sorted(tables):
        n = coverage[risk, rows]
        expected = 100 if risk == "rain" else 27 if (risk, rows) == ("low", 8) else 50
        require(n == expected, f"Coverage mismatch for {risk} {rows}")
        by_mode[risk] += n
        settings.append({"risk": risk, "rows": rows, "rounds": n,
                         "stake_total": number(Decimal("0.1") * n),
                         "payout_total": number(amounts[risk, rows])})
    summary = {
        "rounds": len(events), "matched": len(normalized), "excluded": missing,
        "commitment_matches": True, "by_mode": dict(by_mode),
        "stake_total": number(Decimal("0.1") * len(events)),
        "payout_total": number(sum(amounts.values())),
        "rain": {
            "rounds": by_mode["rain"], "bonus_rounds": by_mode["rain"] - spins[0],
            "bonus_spins": sum(count * n for count, n in spins.items()),
            "double_bonus_rounds": spins[2],
            "max_running_multiplier": number(max(rain_stage_max)),
            "max_final_multiplier": number(max(rain_final)),
            "at_or_above_10000": sum(v >= 10000 for v in rain_stage_max),
            "stake_total": number(Decimal("0.1") * by_mode["rain"]),
            "payout_total": number(sum(amounts["rain", r] for r in range(8, 17))),
        },
        "settings": settings,
    }
    return {
        "normalized/rounds.ndjson": ("\n".join(normalized) + "\n").encode(),
        "analysis/replay.json": (json.dumps(summary, indent=2) + "\n").encode(),
    }
