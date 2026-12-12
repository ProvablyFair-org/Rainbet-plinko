"""Verify the public Rainbet Plinko evidence offline or regenerate derived files."""
import argparse
import json
import re
import sys
from pathlib import Path
from datetime import date

sys.dont_write_bytecode = True
import check_history
import inputs
import inventory
import project_plinko
import replay
import returns

ROOT = Path(__file__).resolve().parents[2]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_tree():
    # A release is limited to the files named in inventory.py, even when rebuilding.
    for path in ROOT.rglob("*"):
        parts = path.relative_to(ROOT).parts
        if parts[0] == ".git":
            continue
        name = "/".join(parts)
        require(not path.is_symlink(), f"Unexpected symbolic link at {name}")
        if path.is_dir() or path.name == ".DS_Store" or "__pycache__" in parts:
            continue
        require(name in inventory.FILES, f"Unlisted file in release directory at {name}")
    archive = json.loads((ROOT / "sessions/archive.json").read_bytes())
    require(archive["sha256"] == project_plinko.EXPECTED and
            archive["validated_checksum_entries"] == 39 and
            archive["validated_manifest_entries"] == 38, "Original archive reference changed")


def check_links():
    for name in sorted(inventory.FILES):
        path = ROOT / name
        if path.suffix != ".md":
            continue
        for url in re.findall(r"\]\(([^()]+)\)", path.read_text(encoding="utf-8")):
            if url.startswith(("https://", "mailto:", "#")):
                continue
            local = (path.parent / url.split("#")[0]).resolve()
            require(local.is_file() and local.relative_to(ROOT).as_posix() in inventory.FILES,
                    f"Missing local link {url} in {name}")


def check_report(derived):
    data = json.loads(derived["analysis/returns.json"])
    rain = [r for r in data["results"] if r["risk"] == "rain"]
    require(len(data["results"]) == 36 and len(rain) == 9, "Wrong board count")
    require(data["gross_multiplier_cap"] == 10_000 and data["rain_below_advertised"] == 8
            and data["uncapped_rain_below_advertised"] == 7, "Headline numbers differ")
    require({r["rows"] for r in rain if not r["below_advertised"]} == {10}
            and {r["rows"] for r in rain if not r["uncapped_below_advertised"]} == {10, 14},
            "Exceptions differ")
    article = (ROOT / "REPORT.md").read_text(encoding="utf-8")
    launch = json.loads((ROOT / "evidence/history/launch.json").read_bytes())
    post = launch["announcement"]
    start = date.fromisoformat(post["published_utc"][:10])
    capture = date.fromisoformat(launch["current_configuration_captured"])
    require(start.isoformat() == "2025-07-22" and capture.isoformat() == inventory.CAPTURE
            and (capture - start).days == launch["calendar_days_between_announcement_and_capture"] == 507
            and "Rain mode is live" in post["text"] and post["url"] in article,
            "Announcement or review date mismatch")
    september = launch["captures"][1]
    old = september["archived_bet"]
    july = launch["public_bet"]
    require(old["id"] == july["bet_id"] and old["timestamp"][:10] == july["date_shown"]
            and old["multiplier"] == july["displayed_multiplier"] and old["currency"] == "USD"
            and old["currency_amount"] == float(july["amount_usd"])
            and old["currency_payout"] == float(july["payout_usd"])
            and launch["result_page"].endswith(july["bet_id"]) and launch["result_page"] in article
            and september["archive"] in article and "10,000x" in september["plinko_instructions_excerpt"],
            "Archived and transcribed July fields differ")
    expected = []
    for row in sorted(rain, key=lambda r: r["rows"]):
        extra = row["minimum_extra_loss_per_1000"]
        last = "$" + extra if extra is not None else "No shortfall established"
        expected.append(f"| {row['rows']} | ≤{row['comparison_rtp_percent']}% | "
                        f"{row['uncapped_rtp_percent']}% | "
                        f"${row['minimum_expected_loss_per_1000']} | {last} |")
    require(re.findall(r"^\| \d+ \|.*$", article, re.M) == expected,
            "REPORT.md table differs from the exact calculations")
    result = json.loads(derived["analysis/replay.json"])
    bonus = result["rain"]
    require(result["rounds"] == result["matched"] == 2227 and result["excluded"] == 23
            and result["commitment_matches"] and bonus["rounds"] == 900
            and bonus["bonus_rounds"] == 49 and bonus["bonus_spins"] == 54
            and bonus["max_running_multiplier"] == "150" and bonus["max_final_multiplier"] == "45"
            and bonus["at_or_above_10000"] == 0, "Replay coverage differs from the report")
    example = json.loads(derived["normalized/rounds.ndjson"].splitlines()[1878])
    require(example["event_line"] == 1879 and example["rows"] == 13
            and example["buckets"] == [3, 10, 8] and example["wheel_multipliers"] == ["3", "50"]
            and example["stake"] == "0.1" and example["multiplier"] == "45"
            and example["payout"] == "4.5", "Worked round differs from the report")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="Regenerate derived tables, results, inventory and checksums")
    args = parser.parse_args()

    def output(name, data):
        require(name in inventory.FILES, f"Unlisted derived file {name}")
        path = ROOT / name
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        else:
            require(path.read_bytes() == data, f"Reproduction mismatch in {name}")

    check_tree()
    config = "normalized/configurations.json"
    output(config, inputs.configurations(ROOT))
    screenshots = sum(name.endswith((".png", ".jpg")) for name in inventory.SOURCES)
    print(f"Input checks passed for 36 boards, 30 wheel weights and {screenshots} screenshots.")
    derived = {**returns.build(ROOT), **replay.build(ROOT), **check_history.build(ROOT)}
    require(set(derived) | {config} == inventory.CALCULATED, "Derived file list differs")
    check_report(derived)
    for name, data in derived.items():
        output(name, data)
    print("Rain below 96% on 8 of 9 boards under the maximum and 7 of 9 without limits.")
    print("All 2,227 retained rounds matched, including 900 Rain rounds. 23 excluded.")
    print("Six historical records checked. July and September examples reconstructed.")
    output("evidence/sources.json", inventory.sources(ROOT))
    output("manifest.json", inventory.manifest(ROOT))
    output("SHA256SUMS.txt", inventory.checksum_list(ROOT))
    check_links()
    verb = "Wrote" if args.write else "Verified"
    print(f"{verb} SHA-256 inventory of {len(inventory.FILES) - 1} files. Local links passed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Check failed. {error}") from error
