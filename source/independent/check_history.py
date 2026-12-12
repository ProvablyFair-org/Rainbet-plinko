"""Reconstruct two public Rain results with the captured SHA-256 simulator."""

from datetime import date, datetime
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from uuid import UUID


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(message):
    return sha256(message.encode("utf-8")).hexdigest()


def spin(prefix, wheel):
    """Module 166934 uses a 100,000-ticket wheel and a last-entry fallback."""
    word = int(digest(prefix + ":ROULETTE")[:8], 16)
    ticket = word * 100_000 // 0xFFFFFFFF
    end = 0
    for multiplier, weight in wheel:
        end += weight
        if ticket < end:
            return multiplier, ticket
    # The highest possible word maps to 100,000, outside [0, 100,000).
    return wheel[-1][0], ticket


def reconstruct(inputs, board, wheel, limit, buckets, factors):
    server = inputs["server_seed"]
    require(digest(server) == inputs["server_seed_hash"], "Public seed hash mismatch")
    base = f"{server}:{inputs['client_seed']}:{inputs['nonce']}"
    running = Fraction(1)
    capped = Fraction(1)
    drops = []
    # Bound each check by its expected path length. This is not a game rule.
    for index in range(len(buckets)):
        prefix = f"{base}:{index}"
        hashed = digest(prefix + ":RAINMODE")
        path = "".join("1" if h > "7" else "0" for h in hashed[::4])
        bucket = path.count("1")
        factor = board[bucket]
        rain = factor == -1
        ticket = None
        if rain:
            factor, ticket = spin(prefix, wheel)
        running *= factor
        capped = min(limit, capped * factor)
        drops.append({
            "index": index,
            "path": path,
            "bucket_index": bucket,
            "kind": "rain" if rain else "ordinary",
            "wheel_ticket": ticket,
            "factor": str(factor),
            "before_any_limit": str(running),
            "simulator_running_multiplier": str(capped),
        })
        if not rain:
            break
    require([d["bucket_index"] for d in drops] == buckets, "Unexpected path")
    kinds = ["rain"] * (len(buckets) - 1) + ["ordinary"]
    require([d["kind"] for d in drops] == kinds, "Unexpected Rain positions")
    require([d["factor"] for d in drops] == factors, "Unexpected awards")
    return drops, running, capped


def check_july(record, board, wheel, limit):
    """Check the separate July result against the December capture."""
    inputs = record["replay_inputs"]
    require(record["bet_id"] == "4c3dd3f8-4ee9-4465-8ec5-609a0c927790"
            and record["date_shown"] == "2025-07-25" and record["mode"] == "rain"
            and record["rows"] == 16 and inputs["nonce"] == 43956,
            "Unexpected July example")
    drops, product, result = reconstruct(inputs, board, wheel, limit,
                                         [4, 4, 4, 2], ["2", "18", "15", "22"])
    require([d["wheel_ticket"] for d in drops] == [17274, 96549, 93766, None],
            "Unexpected July wheel tickets")
    require(product == 11_880 and result == record["displayed_multiplier"] == limit,
            "Reconstruction does not match the July result")
    stake = Fraction(record["amount_usd"])
    payout = stake * result
    require(stake == Fraction(3, 10) and payout == Fraction(record["payout_usd"]),
            "Reconstruction does not match the July payment display")
    first_crossing = next(d for d in drops if Fraction(d["before_any_limit"]) >= limit)
    require(first_crossing["kind"] == "ordinary", "Unexpected first crossing in July")
    return {
        "bet_id": record["bet_id"],
        "date_shown": record["date_shown"],
        "method": "SHA-256 simulation helper, module 166934, with the 16-row Rain table "
                  "and wheel captured in December 2026",
        "scope": "This reconstruction cannot establish which paytable or routine "
                 "Rainbet used in July 2025.",
        "server_seed_hash_matches": True,
        "reconstructed_drops": drops,
        "first_crossing": first_crossing["kind"],
        "before_any_limit": str(product),
        "displayed_amount_usd": record["amount_usd"],
        "before_any_limit_usd": str(stake * product),
        "displayed_multiplier_reproduced": str(result),
        "displayed_payout_usd_reproduced": str(payout),
        "distinguishes_stopping_rules": False,
    }


def check_recorded(records, config, wheel, limit):
    """Check Rainbet's own recorded drops for the five leaderboard results."""
    awards = {m for m, _ in wheel}
    out = []
    for r in records:
        table = [b for b in config["boards"] if b["risk"] == "rain" and b["rows"] == r["rows"]]
        require(len(table) == 1, "Expected one Rain table per board")
        board = [Fraction(v) for v in table[0]["multipliers"]]
        drops = r["recorded_drops"]
        require(r["recorded_final_multiplier"] == limit, "Unexpected recorded final")
        running = Fraction(1)
        crossing = None
        for i, d in enumerate(drops):
            factor = Fraction(d["factor"])
            if d["kind"] == "rain":
                require(board[d["bucket_index"]] == -1 and factor in awards,
                        "Recorded Rain drop outside the table or wheel")
            else:
                require(d["kind"] == "ordinary" and board[d["bucket_index"]] == factor,
                        "Recorded ordinary drop differs from the table")
            running *= factor
            recorded_running = Fraction(d["recorded_running_multiplier"])
            require(recorded_running in (running, min(running, limit)),
                    "Recorded running multiplier differs from the product")
            if crossing is None and running >= limit:
                crossing = d["kind"]
                require(i == len(drops) - 1, "Play recorded after the first crossing")
        require(crossing is not None and min(running, limit) == r["recorded_final_multiplier"],
                "Recorded drops do not reach the limit")
        out.append({
            "bet_id": r["bet_id"],
            "first_crossing": crossing,
            "last_drop_kind": drops[-1]["kind"],
            "before_any_limit": str(running),
            "recorded_final_multiplier": str(r["recorded_final_multiplier"]),
        })
    rain_first = sorted(o["bet_id"][:8] for o in out if o["first_crossing"] == "rain")
    require(rain_first == ["26d10d1e", "9047a2b1"], "Unexpected Rain crossings")
    return out


def build(root: Path) -> dict[str, bytes]:
    public = json.loads((root / "evidence/history/public-records.json").read_bytes())
    july = json.loads((root / "evidence/history/launch.json").read_bytes())["public_bet"]
    config = json.loads((root / "normalized/configurations.json").read_bytes(),
                        parse_float=str)
    bundle = (root / "raw/game-code/2uiwtfi377v2_.js.txt").read_bytes()
    require(sha256(bundle).hexdigest() == config["sha256"],
            "The captured simulation source differs from the configuration reference")
    records = public["records"]
    version = public["current_logic_since_utc"]
    require(version == "2026-03-26T18:00:00Z", "Unexpected verifier boundary")
    cutoff = datetime.strptime(version, "%Y-%m-%dT%H:%M:%SZ").date()
    require(len(records) == len({UUID(r["bet_id"]) for r in records}) == 5,
            "Expected five distinct public results")
    require(UUID(july["bet_id"]) not in {UUID(r["bet_id"]) for r in records},
            "The July result must be separate from the five leaderboard entries")
    for r in records:
        require(date.fromisoformat(r["date_shown"]) < cutoff, "Check the version")
        require(r["mode"] == "rain" and r["rows"] in (8, 16), "Unexpected board")
        require(r["displayed_multiplier"] == 10_000, "Unexpected multiplier")
        require(r["server_seed_revealed"] is ("replay_inputs" in r),
                "Inconsistent seed disclosure")
    disclosed = [r for r in records if r["server_seed_revealed"]]
    require(len(disclosed) == 1, "Expected one publicly revealed result")
    record = disclosed[0]
    require(record["bet_id"] == "9175cbbe-38b5-4494-97ca-cb653726ebd6"
            and record["rows"] == 16 and record["date_shown"] == "2025-09-22",
            "Unexpected historical example")
    tables = [b for b in config["boards"] if b["risk"] == "rain" and b["rows"] == 16]
    require(len(tables) == 1 and len(tables[0]["multipliers"]) == 17,
            "Expected one complete 16-row Rain table")
    board = [Fraction(v) for v in tables[0]["multipliers"]]
    wheel = []
    for item in config["wheel"]:
        weight = Fraction(item["percent"]) * 1_000
        require(weight.denominator == 1 and weight > 0, "Invalid wheel weight")
        wheel.append((Fraction(item["multiplier"]), int(weight)))
    require(len(wheel) == 30 and sum(w for _, w in wheel) == 100_000,
            "Unexpected simulator wheel")
    inputs = record["replay_inputs"]
    limit = 10_000
    drops, product, result = reconstruct(inputs, board, wheel, limit,
                                         [4, 12, 2], ["13", "50", "22"])
    require(product == 14_300 and result == record["displayed_multiplier"],
            "Reconstruction does not match the public result")
    stake = Fraction(inputs["displayed_amount_usd"])
    payout = stake * result
    require(stake == 50 and payout == Fraction(inputs["displayed_payout_usd"]),
            "Reconstruction does not match the public payment display")
    first_crossing = next(d for d in drops if Fraction(d["before_any_limit"]) >= limit)
    require(first_crossing["kind"] == "ordinary", "Unexpected first crossing")
    recorded = check_recorded(records, config, wheel, limit)
    require([(d["bucket_index"], str(d["factor"])) for d in
             next(r for r in records if r is record)["recorded_drops"]]
            == [(d["bucket_index"], d["factor"]) for d in drops],
            "Rainbet's recorded drops differ from the September reconstruction")
    summary = {
        "results_before_version_change": len(records),
        "bet_id": record["bet_id"],
        "method": "SHA-256 simulation helper, module 166934, with captured table and wheel",
        "server_seed_hash_matches": True,
        "reconstructed_drops": drops,
        "first_crossing": first_crossing["kind"],
        "before_any_limit": str(product),
        "displayed_multiplier_reproduced": str(result),
        "displayed_payout_usd_reproduced": str(payout),
        "distinguishes_stopping_rules": False,
        "july_2025": check_july(july, board, wheel, limit),
        "leaderboard_recorded_drops": recorded,
    }
    return {"analysis/history.json": (json.dumps(summary, indent=2) + "\n").encode()}


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[2]
    for filename, expected in build(repo).items():
        if (repo / filename).read_bytes() != expected:
            raise SystemExit(f"Historical reconstruction differs from {filename}")
    print("Five leaderboard records and a separate July result checked. "
          "Two disclosed examples reconstructed.")
