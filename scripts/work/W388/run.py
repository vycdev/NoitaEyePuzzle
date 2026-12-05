"""Qualify and run the fixed W388 screen with a complete second-route replay."""

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase
from time import perf_counter

from replay import evidence, first_conflict, geometry, glyph_windows, load_physical
from replay import matrix_assess, reconstitute, reemit
from screen import ARMS, DATA, GLYPHS, MAXIM, PANEL_NAMES, RANK, RESULTS, WIDTHS
from screen import assess, branch_labels, credited_pairs, digest, freeze_digest, load_csv, placements


CONTROL_SEED = 2026120538801
NULL_SEED = 2026120538802
NULL_DRAWS = 999


def revalue(cell, glyph):
    high, remainder = divmod(glyph, 25)
    middle, low = divmod(remainder, 5)
    return cell._replace(digits=f"{high}{middle}{low}", glyph=glyph)


def plant_pair(template, rng, repetition, arm, width_index):
    cohort = 7 * ARMS.index(arm) + width_index
    training = (cohort + repetition) % len(template)
    test = (training + 1 + repetition) % len(template)
    widths = (WIDTHS[width_index], WIDTHS[(width_index + 1) % len(WIDTHS)])
    codes = rng.sample(GLYPHS, len(ascii_uppercase))
    chart = dict(zip(ascii_uppercase, codes))
    common = ascii_uppercase[codes.index(66)] if 66 in codes else None
    if common is None:
        common = ascii_uppercase[-1]
        chart[common] = 66
    unused = sorted(set(GLYPHS) - set(chart.values()))
    starters = rng.sample(ascii_uppercase, 2)
    truth, positive = [], []
    for panel_index, panel in enumerate(template):
        glyphs = [panel[0].glyph, 66] + rng.choices(GLYPHS, k=len(panel) - 2)
        if panel_index in (training, test):
            side = (training, test).index(panel_index)
            width = widths[side]
            row = next(x for x in placements((panel,)) if x.arm == arm and x.rank_start == width)
            issuer = common + starters[side] + "".join(rng.choices(ascii_uppercase, k=width - 2))
            for text, body in ((issuer, 0), (RANK, width), (MAXIM, row.maxim_start)):
                raw = body + 1
                glyphs[raw:raw + len(text)] = [chart[letter] for letter in text]
            truth.append((panel_index, issuer, (arm, panel_index, width, row.maxim_start)))
        positive.append(tuple(revalue(cell, glyph) for cell, glyph in zip(panel, glyphs)))
    adverse = list(positive)
    for panel_index, _, key in truth:
        rank_raw = 1 + key[2]
        panel = list(adverse[panel_index])
        for raw, glyph in enumerate(rng.sample(unused, len(RANK)), rank_raw):
            panel[raw] = revalue(panel[raw], glyph)
        adverse[panel_index] = tuple(panel)
    return tuple(positive), tuple(adverse), chart, truth


def check_menu(indexed, physical, rank=RANK, maxim=MAXIM):
    direct = placements(indexed, len(rank), len(maxim))
    locations = geometry(physical, len(rank), len(maxim))
    windows = glyph_windows(physical, locations)
    assert {row.key: (row.rank_glyphs, row.maxim_glyphs) for row in direct} == windows
    fork, branches = branch_labels(indexed)
    return direct, locations, windows, fork, branches


def qualify(template, coordinates, shapes):
    rng = Random(CONTROL_SEED)
    controls = []
    for arm in ARMS:
        for index in range(len(WIDTHS)):
            for repetition in range(3):
                positive, adverse, chart, truth = plant_pair(template, rng, repetition, arm, index)
                record = {"arm": arm, "truth": truth}
                keys = [key for _, _, key in truth]
                for label, packet in (("positive", positive), ("no_rank", adverse)):
                    physical = tuple(reconstitute(panel, pos, shape)
                                     for panel, pos, shape in zip(packet, coordinates, shapes))
                    rows, locations, windows, _, branches = check_menu(packet, physical)
                    local, transfers = assess(rows, branches, RANK, MAXIM)
                    assert (local, transfers) == matrix_assess(windows, physical, RANK, MAXIM)
                    reports = [evidence(physical, coordinates, locations, key, RANK, MAXIM)
                               for key in keys]
                    if label == "positive":
                        assert (keys[0], keys[1]) in transfers
                        assert (keys[1], keys[0]) in transfers
                        reemit(*reports)
                        for (panel_index, issuer, _), cells in zip(truth, reports):
                            assert all(physical[panel_index][raw].glyph == chart[letter]
                                       for raw, letter in enumerate(issuer, 1))
                            assert all(chart[cell["letter"]] == cell["glyph"] for cell in cells)
                    else:
                        assert all(local[key] == (False, True, False) for key in keys)
                        assert not transfers
                        assert all(first_conflict(cells[:len(RANK)]) is not None for cells in reports)
                    record[label] = {"rank_local": sum(item[0] for item in local.values()),
                                     "maxim_local": sum(item[1] for item in local.values()),
                                     "full_local": sum(item[2] for item in local.values()),
                                     "credited_pairs": len(credited_pairs(transfers))}
                controls.append(record)
    return controls


def eye_report(indexed, physical, coordinates):
    rows, locations, windows, fork, branches = check_menu(indexed, physical)
    local, transfers = assess(rows, branches, RANK, MAXIM)
    assert (local, transfers) == matrix_assess(windows, physical, RANK, MAXIM)

    pairs = credited_pairs(transfers)
    branch_pairs = {tuple(sorted((branches[a], branches[b]))) for a, b in pairs}
    effective = Counter(
        left.arm for left in rows for right in rows
        if left.arm == right.arm and branches[left.panel] != branches[right.panel]
    )
    cases = []
    for key, flags in sorted(local.items()):
        cells = evidence(physical, coordinates, locations, key, RANK, MAXIM)
        conflicts = [first_conflict(span) for span in (cells[:len(RANK)], cells[len(RANK):], cells)]
        assert flags == tuple(conflict is None for conflict in conflicts)
        cases.append({
            "placement": key, "local": flags, "witnesses": conflicts,
            "full_bindings": cells if flags[2] else None,
        })
    for train, test in transfers:
        reemit(evidence(physical, coordinates, locations, train, RANK, MAXIM),
               evidence(physical, coordinates, locations, test, RANK, MAXIM))
    rng = Random(NULL_SEED)
    score_histogram = Counter()
    local_histograms = {field: Counter() for field in ("rank", "maxim", "full")}
    exceedances = 0
    for _ in range(NULL_DRAWS):
        shuffled = list(MAXIM)
        rng.shuffle(shuffled)
        maxim = "".join(shuffled)
        flags, null_transfers = assess(rows, branches, RANK, maxim)
        assert (flags, null_transfers) == matrix_assess(windows, physical, RANK, maxim)
        score = len(credited_pairs(null_transfers))
        score_histogram[score] += 1
        exceedances += score >= len(pairs)
        for i, histogram in enumerate(local_histograms.values()):
            histogram[sum(case[i] for case in flags.values())] += 1
    return {
        "symbols": {"rank": RANK, "maxim": MAXIM, "distinct_maxim": len(set(MAXIM)),
                    "repeat_maxim_cells": len(MAXIM) - len(set(MAXIM))},
        "fork_body_cell": fork, "branch_glyph_by_panel": dict(zip(PANEL_NAMES, branches)),
        "joint_effective_by_arm": effective,
        "placement_reports": cases, "transfers": sorted(transfers),
        "panel_pairs": sorted(pairs), "branch_pairs": sorted(branch_pairs), "score": len(pairs),
        "null": {"seed": NULL_SEED, "draws": NULL_DRAWS, "score_histogram": score_histogram,
                 "local_histograms": local_histograms, "tail_count": exceedances + 1,
                 "tail_total": NULL_DRAWS + 1},
    }


def main():
    span = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    controls = qualify(indexed, coordinates, shapes)
    qualification_time = perf_counter() - span
    actual = eye_report(indexed, physical, coordinates)
    receipt = {
        "started_utc": args.started_utc,
        "files_sha256": {path.name: digest(path) for path in
                         (DATA / "trigrams.csv", DATA / "messages.json",
                          Path(__file__), Path(__file__).with_name("screen.py"),
                          Path(__file__).with_name("replay.py"))},
        "freeze_sha256": {name: freeze_digest(name) for name in ("main_freeze.md", "main_verified_freeze.md")},
        "physical_checked": sum(map(len, indexed)),
        "body_checked": sum(len(panel) - 1 for panel in indexed),
        "qualification_time_seconds": qualification_time,
        "elapsed_seconds": perf_counter() - span,
        "controls": {"seed": CONTROL_SEED, "packets": controls},
        "eyes": actual,
    }
    (RESULTS / "main.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Physical cells", receipt["physical_checked"], "controls", len(controls))
    for arm in ARMS:
        flags = [case["local"] for case in actual["placement_reports"] if case["placement"][0] == arm]
        print(arm, "placements", len(flags), "rank/maxim/full", [sum(field) for field in zip(*flags)],
              "ordered cross-branch pairs", actual["joint_effective_by_arm"][arm])
    print("Transfers", len(actual["transfers"]), "null", actual["null"], "seconds",
          receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
