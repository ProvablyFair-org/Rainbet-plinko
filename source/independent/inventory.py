"""The public release has a fixed file list. Never discover inputs by copying a directory."""
import hashlib
import json
from pathlib import Path

GAME = "https://rainbet.com/casino/originals/plinko"
VERIFIER = "https://rainbet.com/provably-fair/game-verifier/plinko"
LEAD = "https://provably-fair.com/audits/rainbet"
DATE = "2026-12-12"
CAPTURE = "2026-12-11"
SOURCES = {
    "raw/rules.txt": (CAPTURE, GAME, "Rules and a Rain bucket tooltip transcribed in Brave"),
    "raw/game-description.txt": (DATE, GAME, "Public maximum payout excerpt and summary"),
    "raw/ui-tables.json": (CAPTURE, GAME, "Rendered bucket values for all 36 configurations"),
    "raw/game-code/captures.json": (CAPTURE, GAME, "First-party asset retrieval metadata"),
    "evidence/verifier/plinko-published.ts.txt": (CAPTURE, VERIFIER, "Published verifier example"),
    "evidence/history/public-records.json": (CAPTURE, GAME, "Five public bet panel transcriptions with Rainbet’s recorded drops"),
    "evidence/history/launch.json": (DATE, "https://t.me/Rainbetcom/310",
                                     "Launch post, archived pages and July bet panel transcription"),
    "evidence/screenshots/metadata.json": (DATE, GAME, "Image provenance and metadata removal"),
    "evidence/screenshots/rules.png": (DATE, GAME, "Plinko Rules showing 96% for Rain and the cash maximum"),
    "evidence/screenshots/lucky-wins.png": (DATE, GAME, "Plinko Lucky Wins showing five 10,000× results"),
    "evidence/screenshots/description.png": (DATE, GAME, "Plinko Description showing Rain’s 10,000× maximum"),
    "evidence/screenshots/tooltip.jpg": (DATE, GAME, "Rain bucket tooltip on 16 rows showing repeat drops and the stacking limit"),
    "evidence/screenshots/instructions.jpg": (DATE, GAME, "Plinko Rules stating a maximum Rain payout of 10,000×"),
    "sessions/archive.json": (CAPTURE, None, "Private recording digest and input inventory"),
    "sessions/plinko.json": (CAPTURE, None, "Retired fairness inputs and nonce checkpoints"),
    "raw/events.ndjson": (CAPTURE, None, "Retained fields from Plinko requests and responses"),
}
BUNDLES = {
    "raw/game-code/2uiwtfi377v2_.js.txt": "Tables, wheel and game routines",
    "raw/game-code/095qsbg782oet.js.txt": "Second copy of the tables and wheel",
    "raw/game-code/3y82mfbz73fkf.js.txt": "Plinko disclosure values",
}
CALCULATED = {
    "normalized/configurations.json", "normalized/rounds.ndjson", "analysis/replay.json",
    "analysis/history.json", "analysis/report.md", "analysis/returns.csv", "analysis/returns.json",
}
GUIDES = {
    "README.md", "REPORT.md", "claims/claims.md", "evidence/README.md",
    "evidence/history/README.md", "sessions/README.md",
}
CODE = {
    "source/independent/" + s + ".py" for s in
    ("check", "check_history", "inputs", "inventory", "project_plinko", "replay", "returns")
} | {"source/verifier/check.mjs", "package.json"}
CONFIG = {".gitattributes", ".gitignore", "LICENSE"}
GROUPS = {"documentation": GUIDES, "input": set(SOURCES) | set(BUNDLES),
          "derived": CALCULATED, "reproduction": CODE, "repository": CONFIG,
          "source_index": {"evidence/sources.json"}}
ROLES = {p: kind for kind, paths in GROUPS.items() for p in paths}
FILES = set(ROLES) | {"manifest.json", "SHA256SUMS.txt"}


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def describe(root, name):
    data = (root / name).read_bytes()
    return {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def sources(root):
    meta = json.loads((root / "raw/game-code/captures.json").read_bytes())
    archive = json.loads((root / "sessions/archive.json").read_bytes())
    public = json.loads((root / "evidence/history/public-records.json").read_bytes())
    launch = json.loads((root / "evidence/history/launch.json").read_bytes())
    records = [{**describe(root, path), "date": date, "url": url, "description": caption}
               for path, (date, url, caption) in SOURCES.items()]
    records.extend({**item, "description": BUNDLES[item["path"]]} for item in meta)
    return encode({
        "as_of": DATE,
        "original_lead": LEAD,
        "game_url": GAME,
        "verifier_url": VERIFIER,
        "verifier_current_logic_since_utc": public["current_logic_since_utc"],
        "launch_announcement": launch["announcement"]["url"],
        "archive_sources": [c["original_file"] for c in launch["captures"]],
        "historical_bet_urls": [launch["result_page"]] + [
            GAME + "?modal=bet&tab=result&betId=" + r["bet_id"] for r in public["records"]
        ],
        "private_archive_sha256": archive["sha256"],
        "date_note": "Input dates identify when we captured or reviewed each item.",
        "inputs": sorted(records, key=lambda r: r["path"]),
    })


def manifest(root):
    return encode({
        "title": "Rainbet Plinko | ProvablyFair.org",
        "as_of": DATE,
        "version": json.loads((root / "package.json").read_bytes())["version"],
        "algorithm": "SHA-256",
        "excluded": ["manifest.json", "SHA256SUMS.txt"],
        "files": [{**describe(root, path), "role": ROLES[path]} for path in sorted(ROLES)],
    })


def checksum_list(root: Path) -> bytes:
    return "".join(describe(root, p)["sha256"] + "  " + p + "\n"
                   for p in sorted(FILES - {"SHA256SUMS.txt"})).encode("utf-8")
