"""Compare a privately held original archive with the two public replay inputs.

The public checker needs no ZIP. This optional tool reads only the pinned
archive, in memory. It never extracts files, executes ZIP members or writes data.
"""
import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

EXPECTED = "7429c5315d147d84da066a1303ba89d13168e723bf65387336756ea89bdeb452"
BASE = "rainbet-evidence/"


def require(condition):
    if not condition:
        raise ValueError("Unexpected source archive structure or data")


def decimal(value):
    require(type(value) in (str, int, Decimal))
    result = Decimal(value)
    require(result.is_finite() and -1 <= result <= 10000)
    return format(result.normalize(), "f")


def project_round(event):
    request = event["reqBody"]
    result = event["resBody"]["result"]
    require(event["status"] == 201 and event["resBody"]["success"] is True)
    require(request["currency"].lower() == "usd")
    require(request["riskType"] == result["riskType"] in ("low", "medium", "high", "rain"))
    rows = request["rowCount"]
    require(type(rows) is int and 8 <= rows <= 16)
    require(decimal(request["betAmount"]) == "0.1")
    stages = []
    for stage in result["pathResult"]:
        path = stage["path"]
        require(len(path) == rows and all(type(x) is int and x in (0, 1) for x in path))
        require(type(stage["bucketIndex"]) is int and stage["bucketIndex"] == sum(path))
        item = {
            "path": path,
            "bucket": stage["bucketIndex"],
            "bucket_multiplier": decimal(stage["bucketMultiplier"]),
        }
        if request["riskType"] == "rain":
            wheel = stage["rouletteMultiplier"]
            item["wheel_multiplier"] = None if wheel is None else decimal(wheel)
            item["accumulated_multiplier"] = decimal(stage["accumulatedMultiplier"])
        stages.append(item)
    return {
        "risk": request["riskType"],
        "rows": rows,
        "stake": decimal(request["betAmount"]),
        "multiplier": decimal(result["multiplier"]),
        "payout": decimal(result["currency_payout"]),
        "stages": stages,
    }


def project(z):
    def read(name):
        return z.read(BASE + name)

    def data(name):
        return json.loads(read(name), parse_float=Decimal)

    require(len(z.namelist()) == len(set(z.namelist())))
    checks = read("SHA256SUMS.txt").decode().splitlines()
    require(len(checks) == 39)
    for line in checks:
        digest, name = line.split("  ", 1)
        require(sha256(read(name)).hexdigest() == digest)
    manifest = data("manifest.json")["files"]
    require(len(manifest) == 38)
    for entry in manifest:
        raw = read(entry["path"])
        require(len(raw) == entry["bytes"] and sha256(raw).hexdigest() == entry["sha256"])

    reveal = data("raw/seeds/revealed-seed-2026-12-11.json")
    key, client = reveal["server_seed"], reveal["client_seed"]
    require(re.fullmatch("[a-f0-9]{64}", key))
    require(re.fullmatch("[a-z]{14}[0-9]{2}", client) and "audit" in client and "rainbet" in client)
    require(client in read("source/collector/README.md").decode())
    commitment = sha256(key.encode()).hexdigest()
    require(commitment == reveal["hash_server_seed"])
    checkpoints, rounds = [], []
    active, rotated = False, False
    for filename in ("rainbet-plinko-part0.json", "rainbet-plinko-part2-2026-12-11T14-41-46-957Z.json"):
        for event in data("raw/capture/" + filename)["events"]:
            response = event.get("resBody")
            if not isinstance(response, dict):
                continue
            if "hashed_server_seed" in response:
                if response["hashed_server_seed"] == commitment:
                    require(not rotated and response["client_seed"] == client)
                    active = True
                    checkpoints.append({"after_rounds": len(rounds), "next_nonce": int(response["nonce"])})
                elif active:
                    require(int(response["nonce"]) == 0 and response["client_seed"] != client)
                    active, rotated = False, True
                continue
            result = response.get("result")
            if isinstance(result, dict) and "pathResult" in result:
                require(active)
                rounds.append(project_round(event))

    require(rotated and not active and len(rounds) == 2227)
    require([(r["after_rounds"], r["next_nonce"]) for r in checkpoints] ==
            [(0, 0), (1, 24), (788, 811), (2227, 2250)])
    session = {
        "server_seed": key,
        "client_seed": client,
        "commitment": commitment,
        "checkpoints": checkpoints,
        "missing_nonces": [[1, 23]],
        "rotation_observed": rotated,
    }
    return {
        "raw/events.ndjson": "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rounds),
        "sessions/plinko.json": json.dumps(session, indent=2) + "\n",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Private original ZIP")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2],
                        help="Public repository root")
    args = parser.parse_args()
    if sha256(args.archive.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit("Archive digest differs from the reviewed original.")
    with ZipFile(args.archive) as archive:
        files = project(archive)
    for name, content in files.items():
        if (args.root / name).read_bytes() != content.encode():
            raise SystemExit("Projection mismatch in " + name)
    print("Private ZIP checks passed. Both Plinko inputs match byte for byte.")


if __name__ == "__main__":
    main()
