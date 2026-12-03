"""Reveal W163 answers after the shortlist, forecasts and audits are sealed."""

import argparse
from collections import Counter

from common import (
    BULK, DEPTHS, HOLD, LENGTHS, RESULTS, SIZE, WIDTH, Budget, checked_load, codes,
    file_pin, load, oracle, save, verified_menu,
)


def check_plant(packet, answer, menu):
    deck = answer["deck"]
    assert sorted(deck) == list(range(SIZE))
    assert tuple(map(len, answer["bodies"])) == LENGTHS
    ciphertext = [oracle.trace(codes(text), deck, menu[answer["schedule"]])[0] for text in answer["bodies"]]
    assert ciphertext == answer["glyphs"]
    for crib, glyphs, text, wire in zip(packet["cribs"], packet["calibration"], answer["bodies"], ciphertext):
        assert text.startswith(crib) and wire[:len(glyphs)] == glyphs
    assert packet["target"] == ciphertext[-1][:WIDTH]
    return len({glyph for row in ciphertext for glyph in row})


def score_packet(report, expected, packet, bank, menu):
    keys = sorted(bank)
    assert report["id"] == expected["id"] == packet["id"]
    counts, witness_counts = {}, {}
    survivors = {}
    for width in map(str, DEPTHS):
        pair_lists = [row["entries"][width] for row in report["schedules"]]
        union = sorted({entry for entries in pair_lists for entry in entries})
        survivors[width] = [keys[entry] for entry in union]
        counts[width] = len(union)
        witness_counts[width] = sum(map(len, pair_lists))
    assert set(survivors["17"]) <= set(survivors["13"]) <= set(survivors["9"])
    opening = expected["bodies"][-1][:WIDTH]
    membership = expected["membership"]
    assert (opening in bank) == (membership == "in")
    if membership == "in":
        assert opening in survivors["17"]
        true_schedule = next(row for row in report["schedules"] if row["index"] == expected["schedule"])
        assert keys.index(opening) in true_schedule["entries"]["17"]
    actual = expected["glyphs"][-1][WIDTH:WIDTH + HOLD]
    correct = sum(x is not None and x == y for x, y in zip(report["consensus"], actual))
    mistakes = sum(x is not None and x != y for x, y in zip(report["consensus"], actual))
    return {
        "id": report["id"], "membership": membership, "source": expected["source"][:2],
        "true_prefix": opening, "planted_schedule": menu[expected["schedule"]],
        "complete_wire_labels": check_plant(packet, expected, menu),
        "calibration_schedules": len(report["schedules"]), "surviving_entries": counts,
        "schedule_entry_pairs": witness_counts, "depth17": survivors["17"],
        "forecast_witnesses": report["forecast_witnesses"], "forecast": report["consensus"],
        "actual_following_glyphs": actual, "correct_forecasts": correct, "erroneous_forecasts": mistakes,
        "unique": counts["17"] == 1, "correct_unique": survivors["17"] == [opening],
    }


def main(utc):
    replay = load(BULK / "replay.json")
    scan = checked_load(BULK / "scan.json", replay["scan"])
    budget = Budget(used=scan["cpu_seconds"] + replay["cpu_seconds"])
    prepared = checked_load(BULK / "prepare.json", scan["inputs"])
    frozen = checked_load(BULK / "freeze.json", prepared["freeze"])
    assert len(replay["sampled_certificates"]) == 12 or replay["unknown"]
    sealed = checked_load(BULK / "shortlist.sealed.json.gz", scan["seal"])
    packets = checked_load(BULK / "packets.json.gz", prepared["packets"])
    bank = checked_load(BULK / "bank.json.gz", frozen["bank"])
    answers = checked_load(BULK / "answers.json.gz", prepared["answers"])
    menu = verified_menu("FI30")
    audited = {row["id"] for row in replay["audited"]}
    rows = []
    for report in sealed["packets"]:
        packet_id = report["id"]
        if packet_id not in audited:
            continue
        try:
            budget.check()
        except TimeoutError:
            break
        rows.append(score_packet(report, answers[packet_id], packets[packet_id], bank, menu))
    groups = {arm: [row for row in rows if row["membership"] == arm] for arm in ("in", "out")}
    counts = {
        arm: {
            "complete": len(group),
            "unique": sum(row["unique"] for row in group),
            "correct_unique": sum(row["correct_unique"] for row in group),
            "empty": sum(row["surviving_entries"]["17"] == 0 for row in group),
            "nonunique": sum(row["surviving_entries"]["17"] > 1 for row in group),
            "correct_forecasts": sum(row["correct_forecasts"] for row in group),
            "erroneous_forecasts": sum(row["erroneous_forecasts"] for row in group),
            "depth_histograms": {str(width): dict(Counter(row["surviving_entries"][str(width)] for row in group))
                                 for width in DEPTHS},
        } for arm, group in groups.items()
    }
    qualify = (
        all(group["complete"] == 12 for group in counts.values())
        and counts["in"]["correct_unique"] >= 9 and counts["out"]["unique"] <= 1
        and all(group["erroneous_forecasts"] == 0 for group in counts.values())
        and len(replay["sampled_certificates"]) == 12
    )
    RESULTS.mkdir(parents=True, exist_ok=True)
    save(RESULTS / "primary.json", {
        "utc": utc, "qualification": qualify, "scores": counts, "packets": rows,
        "unknown_packets": sorted(set(range(len(packets))) - {row["id"] for row in rows}),
        "full_original_wire_cells_replayed": len(rows) * sum(LENGTHS), "freeze": frozen,
        "prepare": prepared, "scan": scan, "replay": replay,
        "score_cpu_seconds": budget.elapsed, "score_wall_seconds": budget.wall,
    })
    print(qualify, counts, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
