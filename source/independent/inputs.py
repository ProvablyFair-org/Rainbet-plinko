"""Recover the numerical inputs from archived text, without evaluating JavaScript."""
import hashlib
import json
import re
import struct
import zlib
from fractions import Fraction as F

import inventory

ASSETS = ("2uiwtfi377v2_.js", "095qsbg782oet.js", "3y82mfbz73fkf.js")
HOST = "https://rainbet.com/_next/static/chunks/"
BOARD = re.compile(r'multipliers:\[([0-9.,e-]+)\],risk:(\w+\.\w+|"\w+"),rows:(\d+),type:"normal"')
WHEEL = re.compile(r'\{multiplier:([0-9]+),percent:([0-9.]+)\}')


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def decode_tables(text):
    boards = {}
    for values, risk, n in BOARD.findall(text):
        key = (risk.strip('"').split(".")[-1], int(n))
        require(key not in boards, "Duplicate configuration")
        boards[key] = list(map(F, values.split(",")))
    wheel = [(int(k), F(v)) for k, v in WHEEL.findall(text)]
    require(len(boards) == 36 and len(wheel) == 30, "Incomplete game constants")
    require(len(set(k for k, _ in wheel)) == 30 and sum(w for _, w in wheel) == 100,
            "Invalid wheel segments")
    return boards, wheel


def decimal_literal(x):
    # Convert only for JSON serialization. The consumer parses decimals as fractions.
    value = int(x) if x.denominator == 1 else float(x)
    require(F(str(value)) == x, "Decimal representation would change game input")
    return value


def check_advertisement(text, rules):
    match = re.search(r'Z=\[(\{labelKey:"low_risk".*?)\];', text)
    require(match and re.search(r'plinko:\(\)=>.{0,250}entries:Z,.{0,300}plinko_instructions', text),
            "Cannot link Plinko Rules to the captured declarations")
    pairs = re.findall(r'\{labelKey:"([a-z_]+)",rtp:([0-9.]+)\}', match[1])
    rates = {name.split("_")[0]: F(rate) for name, rate in pairs}
    require(len(pairs) == 4 and rates == dict(low=99, medium=99, high=99, rain=96),
            "Unexpected displayed rates")
    for risk, rate in rates.items():
        require(f"{risk.title()} {rate}.00%" in rules.splitlines(), "Rules disagree with bundle")


def check_browser_jpeg(data, row):
    """Check the two original single-scan Brave JPEGs without decoding them."""
    require(data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
            and row["original_sha256"] == row["public_sha256"]
            and row["removed_segments"] == [], "Browser JPEG differs from the capture")
    pos, dimensions = 2, None
    while pos + 4 <= len(data) - 2:
        marker, size = struct.unpack_from(">HH", data, pos)
        end = pos + 2 + size
        require(size >= 2 and end <= len(data) - 2, "Invalid JPEG segment")
        payload = data[pos + 4:end]
        pos = end
        if marker == 0xFFC0:
            require(len(payload) >= 6, "Missing JPEG dimensions")
            height, width = struct.unpack_from(">HH", payload, 1)
            dimensions = (width, height)
        elif marker == 0xFFDA:
            scan = data[end:-2]
            require(dimensions == (row["width"], row["height"]) and scan
                    and not re.search(rb"\xff[^\x00]", scan)
                    and digest(scan) == row["scan_sha256"], "JPEG scan differs")
            return
        else:
            require(marker in (0xFFDB, 0xFFC4)
                    or (marker == 0xFFE0 and payload.startswith(b"JFIF\x00"))
                    or (marker == 0xFFE2 and payload.startswith(b"ICC_PROFILE\x00")),
                    "Unexpected JPEG metadata")
    raise ValueError("Missing JPEG scan")


def check_screenshots(root):
    evidence = json.loads((root / "evidence/screenshots/metadata.json").read_bytes())
    expected = [path for path in inventory.SOURCES if path.startswith("evidence/screenshots/")
                and path.endswith((".png", ".jpg"))]
    require([e["path"] for e in evidence] == expected,
            "Wrong screenshot inventory")
    for row in evidence:
        require(row["captured"] == inventory.SOURCES[row["path"]][0],
                "Screenshot capture date differs")
        data = (root / row["path"]).read_bytes()
        require(digest(data) == row["public_sha256"], "Screenshot digest differs")
        if row["path"].endswith(".jpg"):
            check_browser_jpeg(data, row)
            continue
        require(data[:8] == b"\x89PNG\r\n\x1a\n", "PNG header differs")
        pos, body = 8, bytearray()
        while pos < len(data):
            size, tag = struct.unpack_from(">I4s", data, pos)
            require(tag in (b"IHDR", b"iCCP", b"pHYs", b"iDOT", b"IDAT", b"IEND",
                            b"gAMA", b"cHRM", b"sRGB", b"PLTE", b"tRNS"),
                    "Unexpected screenshot metadata")
            payload = data[pos + 8:pos + 8 + size]
            crc, = struct.unpack_from(">I", data, pos + 8 + size)
            require(crc == zlib.crc32(tag + payload), "Bad PNG checksum")
            if tag == b"IDAT":
                body.extend(payload)
            pos += 12 + size
        require(tag == b"IEND" and digest(body) == row["idat_sha256"], "PNG data differs")


def configurations(root):
    archived = json.loads((root / "raw/game-code/captures.json").read_bytes())
    recorded = json.loads((root / "sessions/archive.json").read_bytes())
    zip_hashes = {entry["path"]: entry["sha256"] for entry in recorded["inputs"]}
    require(len(archived) == len(ASSETS), "Asset count differs")
    sources = []
    for name, entry in zip(ASSETS, archived):
        path = "raw/game-code/" + name
        require(entry["path"] == path + ".txt" and entry["url"] == HOST + name
                and entry["status"] == 200, "Unexpected asset origin")
        blob = (root / entry["path"]).read_bytes()
        require(len(blob) == entry["bytes"] and digest(blob) == entry["sha256"],
                "Source asset differs from the capture inventory")
        if name in ASSETS[:2]:
            require(zip_hashes[path] == digest(blob), "Private archive and source hashes differ")
        sources.append(blob.decode("utf-8"))

    rules = (root / "raw/rules.txt").read_text(encoding="utf-8")
    check_advertisement(sources[2], rules)
    require("10,000x maximum payout" in (root / "raw/game-description.txt").read_text(encoding="utf-8")
            and "Multipliers stack 10,000 max." in rules, "Maximum evidence missing")
    boards, wheel = decode_tables(sources[0])
    require((boards, wheel) == decode_tables(sources[1]), "Game files disagree")
    ui = json.loads((root / "raw/ui-tables.json").read_bytes(), parse_float=F)
    seen = {(b["risk"].lower(), b["rows"]): [-1 if x is None else x for x in b["payouts"]]
            for b in ui["tables"]}
    require(len(ui["tables"]) == 36 and boards == seen, "UI bucket mismatch")
    check_screenshots(root)
    result = {
        "source_url": archived[0]["url"],
        "sha256": archived[0]["sha256"],
        "method": "Static extraction of numeric literals from two game assets.",
        "ui_crosscheck": "All 36 boards match the recorded interface.",
        "boards": [{"risk": mode, "rows": n, "multipliers": list(map(decimal_literal, values))}
                   for (mode, n), values in boards.items()],
        "wheel": [{"multiplier": k, "percent": decimal_literal(weight)} for k, weight in wheel],
    }
    return (json.dumps(result, indent=2) + "\n").encode("utf-8")
