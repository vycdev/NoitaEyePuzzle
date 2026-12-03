"""Prepare the fixed source comparison and run the canonical endpoint screen."""

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from bookends import (
    BOOK, CONTROL_COUNT, CONTROL_SEED, EYES_JSON, LENGTHS, NAMES, OUT, PLANT_SEED,
    ROOT, WIDTH, endpoints, flatten, pattern, plant_packets, reusable, score, sha,
    source_menu, utc, write_json,
)
from replay import check_practice_pairwise


SCRIPT_DIR = Path(__file__).resolve().parent
MENU = OUT / "frozen_menu.json"
FROZEN_SCRIPTS = ("bookends.py", "screen.py", "replay.py")


def script_hashes():
    return {name: sha(SCRIPT_DIR / name) for name in FROZEN_SCRIPTS}


def target_units(menu):
    return tuple(unit for span in menu["target"] for unit in flatten(span["syllables"]))


def grade_practice(tokens):
    records = []
    for trial, displacement, chart, intact, displaced in plant_packets(tokens):
        expected = tuple(chart[token] for token in tokens)
        passed, exact = score(tokens, intact)
        negative, false_fits = score(tokens, displaced)
        supplied_intact = sum(endpoints(body) == expected for body in intact)
        supplied_at_anchor = sum(endpoints(body) == expected for body in displaced)
        supplied_shifted = sum(body[:WIDTH] + body[-WIDTH - displacement:-displacement] == expected
                               for body in displaced)
        no_adjacent_repeats = all(left != right for body in intact + displaced
                                  for left, right in zip(body, body[1:]))
        check_practice_pairwise(tokens, intact, passed, exact)
        check_practice_pairwise(tokens, displaced, negative, false_fits)
        if (passed != 9 or supplied_intact != 9 or supplied_shifted != 9
                or not no_adjacent_repeats or negative >= 2):
            raise ValueError(f"practice control failed: trial {trial}")
        records.append({"trial": trial + 1, "displacement": displacement,
                        "intact_exact_by_supplied_chart": supplied_intact,
                        "intact_joint_score": passed,
                        "displaced_exact_by_supplied_chart_at_endpoint": supplied_at_anchor,
                        "displaced_exact_by_supplied_chart_at_shifted_position": supplied_shifted,
                        "displaced_joint_score": negative,
                        "displaced_individual_fit_count": len(false_fits),
                        "no_adjacent_repeats": no_adjacent_repeats})
    return records


def prepare():
    start = time.perf_counter()
    menu = source_menu()
    tokens = target_units(menu)
    practice = grade_practice(tokens)
    menu.update({"utc": utc(), "elapsed_seconds": time.perf_counter() - start,
                 "source_sha256": sha(BOOK), "scripts_sha256": script_hashes(),
                 "control_seed": CONTROL_SEED, "plant_seed": PLANT_SEED,
                 "target_reusable_occurrences": reusable(tokens[:WIDTH], tokens[WIDTH:]),
                 "practice": practice})
    path = write_json(MENU.name, menu)
    print(json.dumps({"utc": menu["utc"], "menu_sha256": sha(path),
                      "census": menu["source_census"], "controls": len(menu["controls"]),
                      "practice_sheets_per_arm": len(practice),
                      "target_reusable_occurrences": menu["target_reusable_occurrences"],
                      "elapsed_seconds": menu["elapsed_seconds"]}))


def evaluate(expected_hash):
    start = time.perf_counter()
    if sha(MENU) != expected_hash:
        raise ValueError("frozen menu digest differs")
    menu = json.loads(MENU.read_text(encoding="utf-8"))
    if (menu["scripts_sha256"] != script_hashes() or menu["source_sha256"] != sha(BOOK)
            or len(menu["controls"]) != CONTROL_COUNT or len(menu["practice"]) != 16):
        raise ValueError("source, scripts or control counts changed since practice")

    # Import the repository's read-only loader. The normalization entry point writes files.
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import load

    source = load()
    records = sorted(source.values(), key=lambda message: message["engine_id"])
    names = tuple(message["side"][0].upper() + str(message["ordinal"]) for message in records)
    if names != NAMES or any(record["values"][1] != 66 for record in records):
        raise ValueError("canonical message order or first body glyph differs")
    bodies = tuple(tuple(record["values"][1:]) for record in records)
    if tuple(map(len, bodies)) != LENGTHS:
        raise ValueError("canonical lengths differ")
    glyphs = [endpoints(body) for body in bodies]
    pattern_cache = [pattern(row) for row in glyphs]
    target_score, target_hits = score(target_units(menu), bodies, pattern_cache)
    controls = []
    for pair in menu["controls"]:
        tokens = flatten(pair["opening"]) + flatten(pair["closing"])
        joint, fits = score(tokens, bodies, pattern_cache)
        controls.append({"lines": pair["lines"], "joint_score": joint, "fits": fits})
    upper_count = sum(row["joint_score"] >= target_score for row in controls)
    tail = (1 + upper_count) / (1 + CONTROL_COUNT)
    verdict = "UNCLEAR"
    if target_score >= 2 and tail <= .05:
        verdict = "SIGNAL"
    elif not target_hits:
        verdict = "NOTHING"
    result = {"utc": utc(), "frozen_menu_sha256": expected_hash, "eye_json_sha256": sha(EYES_JSON),
              "bodies": names, "lengths": LENGTHS, "target_joint_score": target_score,
              "target_fits": [names[index] for index in target_hits], "upper_count": upper_count,
              "inclusive_joint_tail": tail, "provisional_verdict": verdict,
              "control_joint_histogram": dict(Counter(row["joint_score"] for row in controls)),
              "control_individual_fit_histogram": dict(Counter(len(row["fits"]) for row in controls)),
              "target_glyphs": dict(zip(names, glyphs)), "controls": controls}
    result["elapsed_seconds"] = time.perf_counter() - start
    write_json("eye_screen.json", result)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("target_glyphs", "controls")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="action", required=True)
    subcommands.add_parser("prepare")
    eye = subcommands.add_parser("evaluate")
    eye.add_argument("--menu-sha256", required=True)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare()
    else:
        evaluate(args.menu_sha256)
