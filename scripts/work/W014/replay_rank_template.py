#!/usr/bin/env python3
"""Screen the six fixed F2266-54 fields at the W014 placements."""

import csv
import hashlib
import io
import itertools
import json
import random
import string
import sys
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from tier1_numeric_isomorphs import pattern_and_order


INPUT = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W014/replay.json"
BODY_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CSV_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PLACEMENTS = tuple(itertools.product((2, 5, 9, 20, 24), (0, 8)))
ORDERS = tuple(itertools.permutations(range(3)))
SEED = 20261203014
N_SHUFFLES = 199
LITERALS = (
    (
        "Reverendissime in Christo pater et domine",
        "paternitatem vestram humili supplicatione rogamus",
    ),
    (
        "Venerabilis pater, amice karissime",
        "affectuosissime deprecamur",
    ),
    (
        "Vir optime, civis dilecte",
        "prudentiam vestram cordialiter deprecamur",
    ),
)


def normalize(text):
    return "".join(char for char in unicodedata.normalize("NFC", text).upper() if char in string.ascii_uppercase)


SOURCE = tuple((normalize(head), normalize(tail)) for head, tail in LITERALS)


@dataclass(frozen=True)
class Assignment:
    body: str
    rank: int
    petition_rank: int
    head_start: int
    tail_start: int
    head_text: str
    tail_text: str
    head_glyphs: tuple
    tail_glyphs: tuple

    @property
    def text(self):
        return self.head_text + self.tail_text

    @property
    def glyphs(self):
        return self.head_glyphs + self.tail_glyphs


def pattern(sequence):
    return pattern_and_order(sequence)[0]


def scan(bodies, sources, order):
    records = []
    for head_start, tail_gap in PLACEMENTS:
        rows = []
        local = []
        for body_name, body in bodies.items():
            for rank, (head_text, _) in enumerate(sources):
                petition_rank = order[rank]
                tail_text = sources[petition_rank][1]
                tail_end = len(body) - tail_gap
                tail_start = tail_end - len(tail_text)
                head_glyphs = body[head_start:head_start + len(head_text)]
                tail_glyphs = body[tail_start:tail_end]
                assert head_start + len(head_text) <= len(body) and 0 <= tail_start <= tail_end
                row = Assignment(body_name, rank, petition_rank, head_start, tail_start,
                                 head_text, tail_text, head_glyphs, tail_glyphs)
                head_ok = pattern(head_text) == pattern(head_glyphs)
                tail_ok = pattern(tail_text) == pattern(tail_glyphs)
                paired = head_ok and tail_ok and pattern(row.text) == pattern(row.glyphs)
                rows.append((row, head_ok, tail_ok, paired))
                if paired:
                    local.append(row)
        pairs = [
            (a, b)
            for a, b in itertools.combinations(local, 2)
            if a.body != b.body and a.rank != b.rank
            and pattern(a.text + b.text) == pattern(a.glyphs + b.glyphs)
        ]
        records.append(((head_start, tail_gap), rows, pairs))
    return records


def injective(equations):
    """Direct relation check, independent of first-occurrence signatures."""
    return len(equations) == len({letter for letter, _ in equations}) == len({glyph for _, glyph in equations})


def verify(bodies, sources, order, records):
    """Independently slice the packet and recount every local and cross-body decision."""
    local_checks = pair_checks = 0
    for (start, gap), rows, pairs in records:
        oracle = {}
        for name, body in bodies.items():
            retained = body[:-gap] if gap else body
            for rank in range(len(sources)):
                salutation = sources[rank][0]
                petition = sources[order[rank]][1]
                opening = set(zip(salutation, body[start:][:len(salutation)]))
                ending = set(zip(petition, retained[-len(petition):]))
                oracle[name, rank] = opening, ending
        assert {(row.body, row.rank) for row, *_ in rows} == set(oracle)
        for row, head_ok, tail_ok, joint_ok in rows:
            opening, ending = oracle[row.body, row.rank]
            assert (head_ok, tail_ok, joint_ok) == tuple(map(injective, (opening, ending, opening | ending)))
            local_checks += 1
        expected = set()
        for a, b in itertools.combinations(oracle, 2):
            if a[0] == b[0] or a[1] == b[1]:
                continue
            pair_checks += 1
            if injective(set().union(*oracle[a], *oracle[b])):
                expected.add((a, b))
        assert {((a.body, a.rank), (b.body, b.rank)) for a, b in pairs} == expected
    return local_checks, pair_checks


def make_plant(start, gap, rng, mode):
    pools = {
        "shared": (range(83),),
        "split_fields": (range(26), range(26, 52)),
        "split_ranks": (range(26), range(26, 52), range(52, 78)),
    }[mode]
    maps = [dict(zip(string.ascii_uppercase, rng.sample(pool, 26))) for pool in pools]
    used = set().union(*(set(mapping.values()) for mapping in maps))
    filler = sorted(set(range(83)) - used)
    bodies = {}
    replay_cells = 0
    for i, body_name in enumerate(BODY_NAMES):
        rank = i % 3
        head_text, tail_text = SOURCE[rank]
        head_map = maps[rank] if mode == "split_ranks" else maps[0]
        tail_map = maps[1] if mode == "split_fields" else head_map
        cells = [rng.choice(filler) for _ in range(128)]
        end = len(cells) - gap
        cells[start:start + len(head_text)] = [head_map[char] for char in head_text]
        cells[end - len(tail_text):end] = [tail_map[char] for char in tail_text]
        body = tuple(cells)
        for text, mapping, left in ((head_text, head_map, start), (tail_text, tail_map, end - len(tail_text))):
            assert bytes(map(mapping.__getitem__, text)) == bytes(body[left:left + len(text)])
            replay_cells += len(text)
        bodies[body_name] = body
    return bodies, replay_cells


def max_pairs(records):
    return max(len(pairs) for _, _, pairs in records)


def planted_controls(rng):
    summary = []
    verified = [0, 0]
    for mode, placement in itertools.chain(
        (("shared", placement) for placement in PLACEMENTS),
        (("split_fields", PLACEMENTS[0]), ("split_ranks", PLACEMENTS[0])),
    ):
        bodies, replay_cells = make_plant(*placement, rng, mode)
        records = scan(bodies, SOURCE, ORDERS[0])
        for i, count in enumerate(verify(bodies, SOURCE, ORDERS[0], records)):
            verified[i] += count
        _, rows, pairs = next(record for record in records if record[0] == placement)
        assigned_ranks = {name: i % 3 for i, name in enumerate(BODY_NAMES)}
        true_rows = [entry for entry in rows if entry[0].rank == assigned_ranks[entry[0].body]]
        assert len(true_rows) == 9 and all(head and tail for _, head, tail, _ in true_rows)
        joint = sum(paired for _, _, _, paired in true_rows)
        wrong_order_scores = []
        if mode == "shared":
            expected_pairs = {
                (a, b) for a, b in itertools.combinations(assigned_ranks, 2)
                if assigned_ranks[a] != assigned_ranks[b]
            }
            true_pairs = {(a.body, b.body) for a, b in pairs
                          if a.rank == assigned_ranks[a.body] and b.rank == assigned_ranks[b.body]}
            assert joint == 9 and len(expected_pairs) == 27 and true_pairs == expected_pairs
            for order in ORDERS[1:]:
                wrong = scan(bodies, SOURCE, order)
                wrong_order_scores.append(max_pairs(wrong))
                for i, count in enumerate(verify(bodies, SOURCE, order, wrong)):
                    verified[i] += count
            assert not any(wrong_order_scores)
        else:
            assert joint == (9 if mode == "split_ranks" else 0)
            assert max_pairs(records) == 0
        summary.append({
            "mode": mode,
            "planted_placement": placement,
            "injected_rank_assignments": {name: rank + 1 for name, rank in assigned_ranks.items()},
            "passed_injected_head_fields": 9,
            "passed_injected_tail_fields": 9,
            "passed_injected_joint_fields": joint,
            "pairs_at_planted_placement": len(pairs),
            "max_pairs": max_pairs(records),
            "wrong_order_max_pairs": wrong_order_scores,
            "exact_forward_replay_cells": replay_cells,
        })
    return summary, verified


def load_eyes(raw):
    panels = {name: [] for name in CSV_NAMES}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        panel = panels[row["message"]]
        assert int(row["index"]) == len(panel)
        digits = row["digits_base5"]
        glyph = int(row["value"])
        assert len(digits) == 3 and all(digit in "01234" for digit in digits) and int(digits, 5) == glyph
        panel.append(glyph)
    bodies = {name: tuple(panels[csv_name][1:]) for name, csv_name in zip(BODY_NAMES, CSV_NAMES)}
    assert sum(map(len, bodies.values())) == 1027 and all(body[0] == 66 for body in bodies.values())
    return bodies


def witness(a, b):
    pairs = list(zip(a.text + b.text, a.glyphs + b.glyphs))
    forward = dict(pairs)
    assert injective(set(pairs))
    assert tuple(map(forward.__getitem__, a.text + b.text)) == a.glyphs + b.glyphs
    return {"body_ranks": [[a.body, a.rank + 1], [b.body, b.rank + 1]], "letter_to_glyph": forward}


def placement_result(record):
    (start, gap), rows, pairs = record
    return {
        "head_start": start,
        "tail_gap": gap,
        "assignments": [
            [
                row.body, row.rank + 1, row.petition_rank + 1, row.head_start,
                row.head_start + len(row.head_text), row.tail_start, row.tail_start + len(row.tail_text),
                head, tail, joint,
            ]
            for row, head, tail, joint in rows
        ],
        "compatible_pairs": [witness(a, b) for a, b in pairs],
    }


def field_shuffle(text, rng):
    chars = list(text)
    rng.shuffle(chars)
    assert Counter(chars) == Counter(text)
    return "".join(chars)


def main():
    start = time.perf_counter()
    rng = random.Random(SEED)
    plants, plant_checks = planted_controls(rng)
    after_controls = time.perf_counter()

    raw = INPUT.read_bytes()
    bodies = load_eyes(raw)
    eye = []
    eye_checks = [0, 0]
    for order in ORDERS:
        records = scan(bodies, SOURCE, order)
        for i, count in enumerate(verify(bodies, SOURCE, order, records)):
            eye_checks[i] += count
        eye.append({
            "petition_order": [rank + 1 for rank in order],
            "max_pairs": max_pairs(records),
            "placements": [placement_result(record) for record in records],
        })

    null = []
    for _ in range(N_SHUFFLES):
        sources = tuple((field_shuffle(head, rng), field_shuffle(tail, rng)) for head, tail in SOURCE)
        records = scan(bodies, sources, ORDERS[0])
        null.append([len(pairs) for _, _, pairs in records])
    target = eye[0]["max_pairs"]
    upper_count = sum(max(counts) >= target for counts in null)
    upper_p = (1 + upper_count) / (1 + N_SHUFFLES)
    if target == 0:
        verdict = "NOTHING"
    elif upper_p <= 0.05 and target > max(order["max_pairs"] for order in eye[1:]):
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR"

    result = {
        "source": "notes/gather/GATHER_2266.md F2266-54",
        "normalized_pairs": SOURCE,
        "eye_csv_sha256": hashlib.sha256(raw).hexdigest(),
        "body_lengths": {name: len(body) for name, body in bodies.items()},
        "raw_index_dropped": 0,
        "placements_head_start_and_tail_gap": PLACEMENTS,
        "assignment_columns": [
            "body", "salutation_rank", "petition_rank", "salutation_start", "salutation_end",
            "petition_start", "petition_end", "salutation_compatible", "petition_compatible", "joint_compatible",
        ],
        "menu_per_order": {"placements": 10, "body_rank_assignments": 270, "distinct_body_rank_pairs": 2160},
        "synthetic_controls": plants,
        "oracle_checks_local_and_cross_body": {"synthetic": plant_checks, "eye": eye_checks},
        "eye_petition_orders": eye,
        "field_shuffle_seed": SEED,
        "field_shuffle_pair_counts_by_placement": null,
        "field_shuffle_upper_count": upper_count,
        "field_shuffle_upper_plus_one_fraction": upper_p,
        "verdict": verdict,
        "seconds": {"controls": after_controls - start, "total_scan": time.perf_counter() - start},
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "result": str(OUTPUT.relative_to(ROOT)),
        "verdict": verdict,
        "eye_max_pairs_by_order": [order["max_pairs"] for order in eye],
        "null_max_pairs_histogram": dict(Counter(map(max, null))),
        "seconds": result["seconds"],
    }))


if __name__ == "__main__":
    main()
