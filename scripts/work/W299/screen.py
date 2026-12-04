"""W299's fixed source oracle, paired-crib menu and supplied-chart controls."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter
from unicodedata import normalize

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W134"))
import framing

ROOT = framing.ROOT
OUT = ROOT / "results/work/W299"
SOURCE = "data/reference_texts/kalevala_finnish_pg7000.txt"
GATHER = "notes/gather/GATHER_2253.md"
CHECK = "notes/check/CHECK_2253.md"
WORDS = {
    "A": ("SIELLÄ SILMA LAULETAHAN", "LAULETAHAN LAUSITAHAN"),
    "B": ("SIELLÄ SILMA TARVITAHAN", "VÄKEÄSI VUOTETAHAN"),
}
LINES = {"A": (831, 878, 879), "B": (20375, 20472, 20473)}
SPELLINGS = ("SILMA", "SILMÄ")
ARMS = (0, 1)
OFFSETS = (0, 4)
ORDERS = ("AB", "BA", "AA", "BB")
MIXED = ORDERS[:2]
OTHER = {"A": "B", "B": "A"}
MOD = 83
NULLS = 199
NULL_SEED = 2992263
PLANT_SEED = 2992253
CARRIER_LENGTH = 140


def write(name, payload):
    (OUT / name).write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def letters(text):
    return "".join(c for c in normalize("NFC", text.upper()) if c.isalpha())


HEADS = {spelling: {v: letters(head.replace("SILMA", spelling)) for v, (head, _) in WORDS.items()}
         for spelling in SPELLINGS}
HOLDS = {v: letters(held) for v, (_, held) in WORDS.items()}
REPEATED = letters(WORDS["A"][0].split()[-1])


def bind(text, corrected, forward=None, reverse=None, first=None, base=0):
    forward = {} if forward is None else forward.copy()
    reverse = {} if reverse is None else reverse.copy()
    first = {} if first is None else first.copy()
    for i, (letter, glyph) in enumerate(zip(text, corrected), start=base):
        if letter in forward and forward[letter] != glyph:
            return None, None, None, (first[letter], i, "repeated_letter")
        if glyph in reverse and reverse[glyph] != letter:
            return None, None, None, (first[reverse[glyph]], i, "different_letters")
        forward[letter], reverse[glyph] = glyph, letter
        first.setdefault(letter, i)
    return forward, reverse, first, None


def source_oracle(hashes):
    book = framing.load_text(SOURCE, hashes).splitlines()
    assert "F2253-15" in framing.load_text(GATHER, hashes)
    assert "`sinua`" in framing.load_text(CHECK, hashes)
    citations = {}
    for v, (heading, first, second) in LINES.items():
        exact = [book[i - 1].strip() for i in (first, second)]
        assert list(map(letters, exact)) == [HEADS["SILMA"][v], HOLDS[v]]
        expected = "Kolmas runo" if v == "A" else "Viidesviidettä runo"
        assert book[heading - 1].strip() == expected
        citations[v] = {"heading": expected, "lines": [first, second], "text": exact}
    assert HOLDS["A"].startswith(REPEATED)
    oracle = {}
    for spelling, heads in HEADS.items():
        a, b = heads["A"], heads["B"]
        same = all((a[i] == a[j]) == (b[i] == b[j]) for i in range(len(a)) for j in range(i))
        oracle[spelling] = {"both_full_heads_trainable_on_same_leg": same}
        for v, head in heads.items():
            held, other = HOLDS[v], HOLDS[OTHER[v]]
            trained = set(head)
            forecasts = [(i, c) for i, c in enumerate(held) if c in trained]
            differences = [(i, c, d) for i, (c, d) in enumerate(zip(held, other))
                           if c in trained and d in trained and c != d]
            oracle[spelling][v] = {
                "head_length": len(head), "held_length": len(held), "forecasts": forecasts,
                "distinct_forecast_letters": sorted({c for _, c in forecasts}),
                "same_chart_differences": differences,
            }
    return {"citations": citations, "source_spellings": HEADS, "held_lines": HOLDS, "oracle": oracle}


def train(body, start, arm, head):
    segment = body[start:start + len(head) + max(map(len, HOLDS.values()))]
    corrected = tuple((glyph - arm * (start + i)) % MOD for i, glyph in enumerate(segment))
    if len(segment) < len(head):
        return segment, corrected, None, None, None, None
    return segment, corrected, *bind(head, corrected[:len(head)])


def examine(training, start, arm, length, held, other):
    observed, corrected, forward, reverse, first, head_conflict = training
    bounds = length + len(held) <= len(observed)
    if not bounds or head_conflict:
        return bounds, False, False, (), (), head_conflict, None
    forecasts = tuple((i, c, (forward[c] + arm * (start + length + i)) % MOD, observed[length + i])
                      for i, c in enumerate(held) if c in forward)
    differences = tuple(i for i, (c, d) in enumerate(zip(held, other))
                        if length + i < len(observed) and c in forward and d in forward and c != d)
    full_chart, _, _, conflict = bind(held, corrected[length:], forward, reverse, first, length)
    return bounds, True, conflict is None, forecasts, differences, conflict, full_chart


def pack_probe(record):
    bounds, training, exact, forecasts, differences, conflict, chart = record
    return {"bounds": bounds, "training": training, "exact": exact,
            "forecasts": forecasts, "different_held_cells": differences, "conflict": conflict, "chart": chart}


def prepared_menu(atlas, bodies):
    training = {}
    rows = []
    for row, offset, spelling, arm in product(atlas, OFFSETS, SPELLINGS, ARMS):
        legs = tuple((panel, base + offset) for panel, base in row.legs)
        compiled = []
        for panel, start in legs:
            for version in "AB":
                key = (panel, start, spelling, arm, version)
                if key not in training:
                    training[key] = train(bodies[panel], start, arm, HEADS[spelling][version])
                compiled.append(key)
        rows.append((row.identifier, offset, spelling, arm, legs, compiled))
    return rows, training


@lru_cache(maxsize=None)
def matching(edges):
    if not edges:
        return 0
    first, *rest = edges
    without = matching(tuple(rest))
    with_first = matching(tuple(edge for edge in rest if set(edge).isdisjoint(first))) + 1
    return max(without, with_first)


def grade(prepared, held, detail=False):
    rows, training = prepared
    probes = {}
    for key, observed in training.items():
        _, start, spelling, arm, v = key
        probes[key] = examine(observed, start, arm, len(HEADS[spelling][v]), held[v], held[OTHER[v]])
    counts = {}
    hits = []
    exact_hits = []
    records = []
    for identifier, offset, spelling, arm, legs, keys in rows:
        a, b, c, d = (probes[key] for key in keys)
        outcomes = {}
        for order, pair in zip(ORDERS, ((a, d), (b, c), (a, c), (b, d))):
            pair_bounds = all(p[0] for p in pair)
            pair_train = all(p[1] for p in pair)
            pair_exact = all(p[2] for p in pair)
            pair_power = pair_train and all(len(p[3]) >= 4 and len({f[1] for f in p[3]}) >= 3 for p in pair)
            different = pair_train and any(p[4] for p in pair)
            if detail:
                group = counts.setdefault(f"{spelling}/{arm}/{order}", Counter())
                group.update(dict(nominal=1, bounds=pair_bounds, training=pair_train, exact=pair_exact,
                                  forecast_exposure=pair_power, different=different))
            if pair_exact:
                exact_hits.append((identifier, offset, spelling, arm, order))
            qualified = order in MIXED and pair_exact and pair_power and different
            if qualified:
                assert all(expected == actual for p in pair for _, _, expected, actual in p[3])
                hits.append((identifier, offset, spelling, arm, order, tuple(p for p, _ in legs)))
            if detail:
                outcomes[order] = (pair_bounds, pair_train, pair_exact, pair_power, different, qualified)
        if detail:
            records.append({"row": identifier, "offset": offset, "spelling": spelling, "arm": arm, "legs": legs,
                            "probes": [pack_probe(probes[key]) for key in keys], "outcomes": outcomes})
    edges = tuple(sorted({tuple(sorted(hit[-1])) for hit in hits}))
    result = {"score": matching(edges), "mixed_exact_count": sum(hit[-1] in MIXED for hit in exact_hits),
              "same_exact_count": sum(hit[-1] not in MIXED for hit in exact_hits)}
    if detail:
        result.update(counts=counts, exact_hits=exact_hits, hits=hits, rows=records)
    return result


def null_holds():
    rng = Random(NULL_SEED)
    for _ in range(NULLS):
        a, b = list(HOLDS["A"][len(REPEATED):]), list(HOLDS["B"])
        rng.shuffle(a)
        rng.shuffle(b)
        yield {"A": REPEATED + "".join(a), "B": "".join(b)}


def score_nulls(prepared, draws):
    return [grade(prepared, draw) for draw in draws]


def encode(word, key, start, arm):
    return tuple((key[c] + arm * (start + i)) % MOD for i, c in enumerate(word))


def wrong_hold(v, head):
    text = HOLDS[v]
    first = len(REPEATED) if v == "A" else 0
    i, j = next((i, j) for i, j in combinations(range(first, len(text)), 2)
                if text[i] != text[j] and text[i] in head and text[j] in head)
    swapped = list(text)
    swapped[i], swapped[j] = swapped[j], swapped[i]
    return "".join(swapped), (i, j)


def exact_id(row, offset, spelling, arm, order):
    return (row.identifier, offset, spelling, arm, order)


def make_controls(atlas, draws):
    rng = Random(PLANT_SEED)
    disjoint = [(a, b) for a, b in combinations(atlas, 2) if set(a.body_pair).isdisjoint(b.body_pair)]
    packets = []
    for index, (spelling, arm, _) in enumerate(product(SPELLINGS, ARMS, range(3))):
        selected = rng.choice(disjoint)
        carriers = {panel: [rng.randrange(MOD) for _ in range(CARRIER_LENGTH)] for panel in framing.ORDER}
        cases = []
        edits = []
        for pair_index, (row, order) in enumerate(zip(selected, MIXED)):
            offset = OFFSETS[(pair_index + index) % len(OFFSETS)]
            legs = []
            for leg_index, ((panel, base), v) in enumerate(zip(row.legs, order)):
                start = base + offset
                head = HEADS[spelling][v]
                word = head + HOLDS[v]
                alphabet = sorted(set(word))
                key = dict(zip(alphabet, rng.sample(range(MOD), len(alphabet))))
                series = encode(word, key, start, arm)
                carriers[panel][start:start + len(series)] = series
                chosen = leg_index == (index + pair_index) % 2
                if chosen:
                    wrong, swap = wrong_hold(v, head)
                    wrong_series = encode(head + wrong, key, start, arm)
                    edits.append((panel, start, wrong_series))
                else:
                    swap = None
                legs.append({"panel": panel, "start": start, "version": v, "key": key,
                             "no_double_span": all(a != b for a, b in zip(series, series[1:])), "wrong_swap": swap})
            cases.append({"id": exact_id(row, offset, spelling, arm, order), "legs": legs})
        positive_prepared = prepared_menu(atlas, carriers)
        positive_grade = grade(positive_prepared, HOLDS, detail=True)
        positive_nulls = score_nulls(positive_prepared, draws)
        for panel, start, wrong_series in edits:
            carriers[panel][start:start + len(wrong_series)] = wrong_series
        wrong_grade = grade(prepared_menu(atlas, carriers), HOLDS, detail=True)
        for case in cases:
            ident = case["id"]
            case["qualified"] = any(hit[:5] == ident for hit in positive_grade["hits"])
            case["exact"] = ident in positive_grade["exact_hits"]
            case["wrong_exact"] = ident in wrong_grade["exact_hits"]
            case["wrong_qualified"] = any(hit[:5] == ident for hit in wrong_grade["hits"])
            leg = next(leg for leg in case["legs"] if leg["wrong_swap"] is not None)
            v, key, start = leg["version"], leg["key"], leg["start"]
            alternate = HOLDS[OTHER[v]]
            # Untrained symbols in the other runo require legal fresh bindings.
            unused = iter(rank for rank in range(MOD) if rank not in key.values())
            cross_key = dict(key)
            for c in sorted(set(alternate) - key.keys()):
                cross_key[c] = next(unused)
            cross = encode(HEADS[spelling][v] + alternate, cross_key, start, arm)
            span = (0,) * start + cross + (0,) * (max(map(len, HOLDS.values())) - len(alternate))
            p = train(span, start, arm, HEADS[spelling][v])
            case["cross_source_correct_exact"] = examine(p, start, arm, len(HEADS[spelling][v]),
                                                         HOLDS[v], alternate)[2]
            case["cross_source_wrong_exact"] = examine(p, start, arm, len(HEADS[spelling][v]),
                                                       alternate, HOLDS[v])[2]
        observed_score = positive_grade["score"]
        tail = 1 + sum(draw["score"] >= observed_score for draw in positive_nulls)
        packets.append({"index": index, "cases": cases, "positive_score": observed_score,
                        "positive_exact_hits": positive_grade["exact_hits"],
                        "wrong_score": wrong_grade["score"], "wrong_exact_hits": wrong_grade["exact_hits"],
                        "positive_nulls": positive_nulls, "tail_numerator": tail})
    return packets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("oracle", "run"))
    args = parser.parse_args()
    start = perf_counter()
    hashes = {}
    oracle = source_oracle(hashes)
    if args.stage == "oracle":
        write("oracle.json", dict(oracle, input_sha256=hashes, wall_seconds=perf_counter() - start))
        print(json.dumps(oracle, ensure_ascii=False))
        return
    stored = json.loads((OUT / "oracle.json").read_text(encoding="utf-8"))
    assert all(stored[k] == json.loads(json.dumps(v)) for k, v in oracle.items())
    atlas = framing.passages(hashes)
    draws = list(null_holds())
    controls_start = perf_counter()
    packets = make_controls(atlas, draws)
    write("controls.json", {"seed": PLANT_SEED, "carrier_length": CARRIER_LENGTH, "packets": packets,
                           "wall_seconds": perf_counter() - controls_start})
    assert all(case["exact"] and not case["wrong_exact"]
               for packet in packets for case in packet["cases"]), "supplied control failed"
    eyes_start = perf_counter()
    bodies = framing.eye_bodies(hashes)
    assert set().union(*map(set, bodies.values())) == set(range(MOD))
    framing.atlas_windows(bodies, atlas)
    prepared = prepared_menu(atlas, bodies)
    grade_eyes = grade(prepared, HOLDS, detail=True)
    nulls = score_nulls(prepared, draws)
    tail = 1 + sum(r["score"] >= grade_eyes["score"] for r in nulls)
    primary = {"eyes": grade_eyes, "nulls": nulls, "null_seed": NULL_SEED, "tail_numerator": tail,
               "tail_denominator": 1 + NULLS, "input_sha256": hashes, "wall_seconds": perf_counter() - eyes_start}
    write("primary.json", primary)
    print({"score": grade_eyes["score"], "mixed_exact": grade_eyes["mixed_exact_count"],
           "same_exact": grade_eyes["same_exact_count"], "tail": (tail, 1 + NULLS),
           "positive_scores": [packet["positive_score"] for packet in packets],
           "mutant_scores": [packet["wrong_score"] for packet in packets], "seconds": perf_counter() - start})


if __name__ == "__main__":
    main()
