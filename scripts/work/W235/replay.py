"""Independent equality and physical replay for W235's fixed screen."""

import json
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W221 import audit as physical_audit

OUT = ROOT / "results/work/W235"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
ORDERS = ("AB", "BA", "AA", "BB")
OFFSETS = (4, 8)


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def tag_at(text, index):
    return (text[index], (ALPHABET.index(text[index - 1]) - ALPHABET.index(text[index - 2])) % 3)


def relative_types(words):
    text = "".join(words)
    return {i - len(words[0]): tag_at(text, i) for i in range(2, len(text))}


def equality_pairs(mapping):
    return {(a, b) for a, b in combinations(mapping, 2) if mapping[a] == mapping[b]}


def alignment(words, anchor, observed, full_audit=False, supplied_types=None):
    begin = -len(words[0])
    end = begin + sum(map(len, words))
    if not 0 <= anchor + begin <= anchor + end <= len(observed):
        return False, False, False, {}, {}
    typed = relative_types(words) if supplied_types is None else supplied_types
    glyphs = {relative: observed[anchor + relative] for relative in typed}
    pairs = equality_pairs(typed)
    head = set(range(len(words[1] + words[2])))
    actual = equality_pairs(glyphs if full_audit else {i: glyphs[i] for i in sorted(head)})
    clause = {pair for pair in pairs if set(pair) <= head} == {pair for pair in actual if set(pair) <= head}
    if not clause:
        return True, False, False, {}, typed
    predicted = {i: glyphs[j] for i, j in pairs if i not in head and j in head}
    predicted.update({j: glyphs[i] for i, j in pairs if i in head and j not in head})
    exact = (actual if full_audit else equality_pairs(glyphs)) == pairs
    return True, True, exact, predicted, typed


def evaluate(words, sites, bodies, full_audit=False, supplied_types=None):
    probes = [{version: alignment(words[version], anchor, bodies[panel], full_audit,
                                  None if supplied_types is None else supplied_types[version])
               for version in "AB"} for panel, anchor in sites]
    distinct = [sorted(relative for relative in a[3].keys() & b[3].keys()
                       if a[3][relative] != b[3][relative])
                for a, b in ((leg["A"], leg["B"]) for leg in probes)]
    verdicts = {}
    for order in ORDERS:
        a, b = [leg[version] for leg, version in zip(probes, order)]
        exact = a[2] and b[2]
        verdicts[order] = dict(bounds=a[0] and b[0], clause=a[1] and b[1], exact=exact,
                               qualified=exact and order in ORDERS[:2] and any(distinct)
                               and min(len(a[3]), len(b[3])) >= 2)
    return probes, distinct, verdicts


def replay_site(words, legs, bodies, expected, totals, physical=None):
    probes, distinct, verdicts = evaluate(words, legs, bodies, full_audit=True)
    assert verdicts == expected["assignments"]
    assert [sorted(d) for d in expected["different"]] == distinct
    totals["assignments"] += len(verdicts)
    for (panel, anchor), probe, original in zip(legs, probes, expected["legs"]):
        for version in "AB":
            bounds, clause, exact, forecast, typed = probe[version]
            save = original[version]
            assert (bounds, clause, exact) == (save["bounds"], save["clause"], save["exact"])
            assert sorted((relative, glyph, bodies[panel][anchor + relative])
                          for relative, glyph in forecast.items()) == sorted(map(tuple, save["predictions"]))
            totals["legs"] += 1
            totals["aligned_equalities"] += len(typed) * (len(typed) - 1) // 2
            cells = set(typed)
            if save["conflict"] is not None:
                i, j, kind = save["conflict"]
                same_tag = typed[i] == typed[j]
                same_raw = bodies[panel][anchor + i] == bodies[panel][anchor + j]
                assert (same_tag and not same_raw) if kind == "letter" else (same_raw and not same_tag)
                totals["conflicts"] += 1
            else:
                assert exact or not bounds
            if physical is not None:
                for relative in cells:
                    digits = physical[panel][anchor + relative + 1][1]
                    observed = bodies[panel][anchor + relative]
                    assert digits == physical_audit.base5(observed)
                    totals["physical_cells"] += 1
                    if exact and relative in forecast:
                        assert digits == physical_audit.base5(forecast[relative])
            if exact:
                chart = {item: bodies[panel][anchor + r] for r, item in typed.items()}
                inverse = {glyph: item for item, glyph in chart.items()}
                for r, item in typed.items():
                    assert chart[item] == bodies[panel][anchor + r]
                    assert inverse[bodies[panel][anchor + r]] == item
                totals["exact_cells"] += len(typed)
            totals["forecasts"] += len(forecast)
    return verdicts


def max_disjoint(edges):
    # Nine bodies bound a matching by four edges.
    for size in range(min(4, len(edges)), 0, -1):
        if any(len({panel for edge in subset for panel in edge}) == 2 * size
               for subset in combinations(edges, size)):
            return size
    return 0


def all_sites(rows):
    return [(row, offset, [(panel, begin + offset) for panel, begin, _ in legs])
            for row, legs in rows.items() for offset in OFFSETS]


def score_controls(words, sites, bodies, expected, observed_score):
    rng = Random(2352263)
    distinct = set()
    scores, exact_counts = [], []
    for _ in range(399):
        shuffled = {}
        for version in "AB":
            reading = list(words[version])
            for i in (0, 4):
                order = list(range(len(reading[i])))
                rng.shuffle(order)
                reading[i] = "".join(reading[i][j] for j in order)
            shuffled[version] = reading
        distinct.add(tuple("".join(shuffled[version]) for version in "AB"))
        qualified_pairs = set()
        exact = 0
        for _, _, legs in sites:
            _, _, grades = evaluate(shuffled, legs, bodies)
            exact += sum(g["exact"] for g in grades.values())
            if any(g["qualified"] for g in grades.values()):
                qualified_pairs.add(tuple(sorted(panel for panel, _ in legs)))
        scores.append(max_disjoint(qualified_pairs))
        exact_counts.append(exact)
    assert scores == expected["scores"] and exact_counts == expected["exact_totals"]
    assert len(distinct) == expected["unique_source_pairs"]
    assert expected["tail"] == [1 + sum(score >= observed_score for score in scores), 400]


def replay_plants(words, qualification, rows):
    totals = Counter()
    repeats = {}
    for version, reading in words.items():
        typed = relative_types(reading)
        repeats[version] = [j for i, j in equality_pairs(typed) if j == i + 1]
        for incoming in map("".join, product("ABC", repeat=2)):
            full = incoming + "".join(reading)
            assert all(tag_at(full, anchor + 2 + len(reading[0])) == item for anchor, item in typed.items())
            totals["incoming_histories"] += 1
    assert {v: sorted(r) for v, r in repeats.items()} == qualification["repeats"]
    clean_hits = 0
    for arm in ("clean", "diagnostic", "same", "shifted"):
        for case in qualification[arm]:
            offset, assignment = case["offset"], case["order"]
            legs = (("L", 8 + offset), ("R", 8 + offset))
            assert all(end - start == case["width"] for _, start, end in rows[case["row"]])
            bodies = {}
            for (panel, anchor), version, (body, history, chart_entries) in zip(legs, assignment, case["inputs"]):
                chart = {(letter, tag): glyph for letter, tag, glyph in chart_entries}
                inverse = {glyph: key for key, glyph in chart.items()}
                assert len(chart) == len(inverse) == len(chart_entries)
                source = "".join(words[version])
                first = anchor - len(words[version][0]) + (case["shifted"] and panel == "R")
                for i, letter in enumerate(source):
                    code = tag_at(history + source, 2 + i)
                    assert chart[code] == body[first + i]
                    assert inverse[body[first + i]] == code and code[0] == letter
                    totals["planted_key_cells"] += 1
                bodies[panel] = body
            assert case["clean"] == all(all(a != b for a, b in zip(body, body[1:])) for body in bodies.values())
            kernels = [equality_pairs(dict(enumerate(body[8:8 + case["width"]]))) for body in bodies.values()]
            assert case["isomorphic"] == (kernels[0] == kernels[1])
            verdicts = replay_site(words, legs, bodies, case["grade"], totals)
            if arm == "clean":
                clean_hits += verdicts[assignment]["qualified"]
    assert clean_hits == qualification["correct_clean"] and (clean_hits >= 18) == qualification["qualified"]
    return totals


def main():
    started = perf_counter()
    primary = load("primary.json")
    qualification = load("qualification.json")
    rows, bodies, physical = physical_audit.load_frames()
    words = physical_audit.source_words(primary)
    sites = all_sites(rows)
    observed = primary["observed"]
    totals = Counter()
    edges = set()
    true_exact = []
    true_hits = []
    for (row, offset, legs), expected in zip(sites, observed["detail"]):
        assert expected["site"] == dict(identifier=row, offset=offset, legs=list(map(list, legs)))
        grades = replay_site(words, legs, bodies, expected, totals, physical)
        for order, outcome in grades.items():
            if outcome["exact"]:
                true_exact.append([row, offset, order])
            if outcome["qualified"]:
                true_hits.append([row, offset, order])
                edges.add(tuple(sorted(panel for panel, _ in legs)))
    assert observed["exact"] == true_exact and observed["hits"] == true_hits
    assert observed["score"] == max_disjoint(edges)
    score_controls(words, sites, bodies, primary["controls"], observed["score"])
    plants = replay_plants(words, qualification, rows)
    summary = dict(eye=totals, plants=plants, atlas_rows=len(rows),
                   raw_trigrams=sum(map(len, physical.values())),
                   source_control_assignments=len(sites) * len(ORDERS) * 399,
                   wall_seconds=perf_counter() - started)
    (OUT / "replay.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
