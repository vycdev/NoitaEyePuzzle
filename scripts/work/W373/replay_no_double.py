"""Replay W373 run treatments by equality partitions and literal windows."""

import json
from collections import Counter
from itertools import combinations
import random
from time import perf_counter

from framing import ROOT
from replay import check_detailed, first_conflict, literal_screen, physical, read_source


OUT = ROOT / "results/work/W373/no_double_replay.json"


def alternate(line, collapse):
    previous, tagged = None, False
    output = []
    for letter in line:
        tagged = letter == previous and not tagged
        if not collapse or letter != previous:
            output.append(letter + "~" if tagged else letter)
        previous = letter
    return tuple(output)


def distinct_neighbors(first, second):
    merged = first + second
    return all(merged[index] != merged[index - 1] for index in range(1, len(merged)))


def verify_geometry(saved, bodies, cuts, vectors, only_primary):
    coords = [(panel, cut) for panel in bodies for cut in ([24, 25] if only_primary else cuts[panel])]
    pairs = [(p, ap, q, aq) for (p, ap), (q, aq) in combinations(coords, 2) if p != q]
    by_vector = Counter()
    identical = Counter()
    extents = Counter()
    for p, ap, q, aq in pairs:
        a, b = bodies[p], bodies[q]
        left = next((i for i in range(0, min(ap, aq)) if a[ap - i - 1] != b[aq - i - 1]), min(ap, aq))
        right = next((i for i, (x, y) in enumerate(zip(a[ap:], b[aq:])) if x != y), min(len(a) - ap, len(b) - aq))
        extents[(left, right)] += 1
        for label, (width, tail) in vectors.items():
            if ap >= width and aq >= width and ap + tail <= len(a) and aq + tail <= len(b):
                by_vector[label] += 1
                identical[label] += a[ap - width:ap + tail] == b[aq - width:aq + tail]
    frontier = []
    best_right = -1
    for left, right in sorted(extents, reverse=True):
        if right > best_right:
            frontier.append([left, right])
            best_right = right
    assert sorted(frontier) == saved["frontier"]
    assert len(pairs) == saved["cross_panel_pairs"]
    assert [[*pair, n] for pair, n in sorted(extents.items())] == saved["extent_histogram"]
    assert {label: dict(eligible=by_vector[label], identical=identical[label]) for label in vectors} == saved["by_vector"]
    return len(pairs)


def verify_plants(saved, units, wrong):
    checked = 0
    for law, pairs in saved.items():
        for pair, trials in pairs.items():
            plain = units[law][pair][0] + units[law][pair][1]
            wrong_plain = wrong[law][pair][0] + wrong[law][pair][1]
            forecasts = sum(letter in units[law][pair][0] for letter in units[law][pair][1])
            for trial in trials:
                for name, packet in trial.items():
                    for index, row in enumerate(packet["placements"]):
                        chart = packet["charts"][index if name == "disjoint" else 0]
                        assert tuple(row["tape"]) == tuple(chart[letter] for letter in plain)
                        assert distinct_neighbors(row["tape"], [])
                        assert row["forecasts"] == forecasts
                        expected_wrong = first_conflict(wrong_plain, row["wrong_tape"])
                        assert row["wrong_conflict"] == (list(expected_wrong) if expected_wrong else None)
                    origin, target = packet["placements"]
                    assert packet["transfer"] == (forecasts >= 5 and origin["tape"] == target["tape"])
                    checked += 1
    return checked


def run():
    start = perf_counter()
    saved = json.loads((ROOT / "results/work/W373/no_double.json").read_text(encoding="utf-8"))
    literal = read_source()["letter"]
    units = {law: {pair: tuple(alternate(line, law == "collapse") for line in lines)
                   for pair, lines in literal.items()} for law in ("collapse", "tagged")}
    assert json.loads(json.dumps(units)) == saved["units"]
    wrong = {law: {pair: (pairs[pair][0], pairs[other][1]) for pair, other in ("AB", "BA")}
             for law, pairs in units.items()}
    bodies, seams = physical()
    minimum = {law: 5 for law in units}
    placements = check_detailed(saved["observed"], bodies, seams, units, minimum)
    placements += check_detailed(saved["wrong"], bodies, seams, wrong, minimum)
    compared = sum(verify_geometry(saved["geometry"][arm], bodies, seams, saved["geometry"]["vectors"], primary)
                   for arm, primary in (("primary_cuts", True), ("all_native_cuts", False)))
    plants = verify_plants(saved["plants"], units, wrong)
    rng = random.Random(saved["null"]["seed"])
    attempts = Counter()
    for expected in saved["null"]["draw_counts"]:
        outcome = []
        for law, pairs in units.items():
            for pair, (first, second) in pairs.items():
                while True:
                    left = list(first)
                    right = list(second)
                    rng.shuffle(left)
                    rng.shuffle(right)
                    attempts[f"{law}_{pair}"] += 1
                    if distinct_neighbors(left, right):
                        break
                stats, _ = literal_screen(bodies, seams, (tuple(left), tuple(right)), 5)
                outcome.append(list(stats))
        assert outcome == expected
    assert attempts == saved["null"]["attempts"]
    result = {"placements_including_wrong": placements, "geometry_pairs": compared, "plants": plants,
              "null_draws": len(saved["null"]["draw_counts"]), "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    run()
