"""Count joint messenger-formula placements in W036's fixed opening window."""

import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from string import ascii_uppercase
from time import perf_counter

from scripts.corpus import NAMES, load as load_derived_json
from scripts.tier1_numeric_isomorphs import pattern_and_order


ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W036.md"
OUT = ROOT / "results/work/W036/screen.json"
INVOCATION = "ANA"
CLAUSE = "QIBIMAUMMA"
FIXED = INVOCATION + CLAUSE
WIDTH = 25
LENGTHS = range(3, 13)
PLANT_SEED = 20261203036
NULL_SEED = 20261203136
NULLS = 199
PROPOSAL_CAP = 10_000
RECIPIENTS = ("KEL", "DORU", "SEKUL", "TALUKE", "BELUTAR", "KADUSELO", "TULASEKOR",
              "KETALURESO", "SELKADORUTEB")
SENDERS = ("TEKOR", "DELI", "UKARO", "SENUL", "KERU", "TUROL", "DERAS", "NULERO", "VERUL")
CONTINUATION = "PILESUKOTORANED"
FIXED_PATTERN = pattern_and_order(FIXED)[0]


def scan(raw_rows):
    """Use canonical equality patterns, then count same-glyph signatures."""
    by_body = []
    for raw in raw_rows:
        body = raw[1:WIDTH + 1]
        signatures = defaultdict(list)
        for length in LENGTHS:
            start = len(INVOCATION) + length
            signature = body[:len(INVOCATION)] + body[start:start + len(CLAUSE)]
            if pattern_and_order(signature)[0] == FIXED_PATTERN:
                signatures[signature].append(length)
        by_body.append(signatures)

    shared = set.intersection(*(set(signatures) for signatures in by_body))
    count = 0
    for signature in shared:
        choices = [signatures[signature] for signatures in by_body]
        count += math.prod(map(len, choices)) - len(set.intersection(*(set(ls) for ls in choices)))
    return count, by_body


def first_conflict(letters, raw, indices):
    """Replay literal equivalence and inequivalence from full CSV coordinates."""
    for (left_letter, left), (right_letter, right) in combinations(zip(letters, indices), 2):
        if (left_letter == right_letter) != (raw[left] == raw[right]):
            return {"csv_indices": (left, right), "letters": left_letter + right_letter,
                    "glyphs": (raw[left], raw[right])}
    return None


def replay(raw_rows, expected):
    """Check every local candidate and recount all cross-body length vectors."""
    score, signatures = expected
    assert len(raw_rows) == len(signatures) == len(NAMES)
    valid = []
    diagnostics = {}
    for name, raw, checked in zip(NAMES, raw_rows, signatures):
        invocation_indices = (1, 2, 3)
        invocation_conflict = first_conflict(INVOCATION, raw, invocation_indices)
        clause_lengths = []
        placements = {}
        for length in LENGTHS:
            clause_indices = tuple(range(length + 4, length + 14))
            assert clause_indices[-1] <= WIDTH
            if not first_conflict(CLAUSE, raw, clause_indices):
                clause_lengths.append(length)
            indices = invocation_indices + clause_indices
            if not first_conflict(FIXED, raw, indices):
                placements[length] = tuple(raw[index] for index in indices)

        assert placements == {length: signature for signature, lengths in checked.items()
                              for length in lengths}
        diagnostics[name] = {"ana_conflict": invocation_conflict, "clause_lengths": clause_lengths,
                             "local_joint_lengths": sorted(placements)}
        valid.append(placements)

    vectors = []
    for signature in sorted(set(valid[0].values())):
        choices = [[length for length, seen in placements.items() if seen == signature]
                   for placements in valid]
        vectors.extend(vector for vector in product(*choices) if len(set(vector)) >= 2)
    assert len(vectors) == len(set(vectors)) == score
    return {"count": score, "vectors": sorted(vectors), "body_diagnostics": diagnostics}


def corpus():
    rows = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            values = rows[row["message"]]
            assert int(row["index"]) == len(values)
            values.append(int(row["value"]))
    csv_rows = tuple(tuple(rows[name]) for name in NAMES)
    derived = load_derived_json()
    json_rows = tuple(tuple(derived[name]["values"]) for name in NAMES)
    assert csv_rows == json_rows
    assert all(len(row) > WIDTH + 1 for row in csv_rows)
    return csv_rows, json_rows


def plant_controls():
    labels = list(range(83))
    random.Random(PLANT_SEED).shuffle(labels)
    key = dict(zip(ascii_uppercase, labels))
    inverse = {glyph: letter for letter, glyph in key.items()}
    assert len(RECIPIENTS) == len(SENDERS) == len(NAMES)
    texts = [INVOCATION + recipient + CLAUSE + sender + CONTINUATION
             for recipient, sender in zip(RECIPIENTS, SENDERS)]
    planted = tuple((labels[len(key)],) + tuple(key[letter] for letter in text) for text in texts)
    for text, raw in zip(texts, planted):
        decoded = "".join(inverse[glyph] for glyph in raw[1:])
        assert decoded == text and tuple(key[letter] for letter in decoded) == raw[1:]
    positive = replay(planted, scan(planted))
    lengths = tuple(map(len, RECIPIENTS))
    assert lengths in positive["vectors"]

    corrupted = list(planted[-1])
    edit_index = 1 + len(INVOCATION) + lengths[-1] + CLAUSE.index("MM") + 1
    assert corrupted[edit_index] == key["M"]
    corrupted[edit_index] = key["Z"]
    broken = planted[:-1] + (tuple(corrupted),)
    negative = replay(broken, scan(broken))
    assert negative["count"] == 0
    return {"planted": positive, "planted_lengths": lengths, "round_trips": len(texts),
            "corrupted": negative, "corrupted_body_clock": edit_index - 1,
            "corrupted_csv_index": edit_index}


def equality_partitions(rows):
    return tuple(pattern_and_order(column)[0] for column in zip(*(row[1:WIDTH + 1] for row in rows)))


def opening_depths(rows):
    return tuple(next((i for i, (a, b) in enumerate(zip(left[1:], right[1:])) if a != b),
                      min(len(left), len(right)) - 1)
                 for left, right in combinations(rows, 2))


def has_double(row):
    return any(left == right for left, right in zip(row, row[1:]))


def shuffle_packet(rows, labels, rng):
    maps = []
    for _ in range(WIDTH):
        shuffled = list(labels)
        rng.shuffle(shuffled)
        maps.append(dict(zip(labels, shuffled)))
    return tuple(row[:1] + tuple(mapping[glyph] for mapping, glyph in zip(maps, row[1:WIDTH + 1]))
                 + row[WIDTH + 1:] for row in rows)


def null_scores(rows, labels, eye_count):
    rng = random.Random(NULL_SEED)
    partitions = equality_partitions(rows)
    depths = opening_depths(rows)
    scores = []
    for proposal in range(1, PROPOSAL_CAP + 1):
        shuffled = shuffle_packet(rows, labels, rng)
        if any(has_double(row) for row in shuffled):
            continue
        assert equality_partitions(shuffled) == partitions and opening_depths(shuffled) == depths
        result = replay(shuffled, scan(shuffled))
        scores.append(result["count"])
        if len(scores) == NULLS:
            break
    extreme = sum(count >= eye_count for count in scores)
    return {"accepted": len(scores), "proposals": proposal, "rejected": proposal - len(scores),
            "scores": scores, "histogram": dict(Counter(scores)), "at_least_eye": extreme,
            "inclusive_tail": (1 + extreme) / (NULLS + 1) if len(scores) == NULLS else None}


def main():
    start = perf_counter()
    contract = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n")[1]
    contract = contract.split("\n## ")[0].strip()
    control = plant_controls()
    csv_rows, json_rows = corpus()
    labels = sorted(set().union(*csv_rows))
    assert len(labels) == 83 and all(not has_double(row) for row in csv_rows)
    eye = replay(json_rows, scan(csv_rows))
    depths = opening_depths(csv_rows)
    eye["opening_depth_histogram"] = dict(Counter(depths))
    eye["adjacent_doubles_in_window"] = sum(has_double(row[1:WIDTH + 1]) for row in csv_rows)
    null = null_scores(csv_rows, labels, eye["count"])

    receipt = {"contract_sha256": hashlib.sha256(contract.encode()).hexdigest(),
               "settings": {"fixed": [INVOCATION, CLAUSE], "window": [0, WIDTH],
                            "lengths": list(LENGTHS), "plant_seed": PLANT_SEED, "null_seed": NULL_SEED,
                            "null_draws": NULLS, "proposal_cap": PROPOSAL_CAP,
                            "local_candidates": len(LENGTHS) * len(NAMES),
                            "joint_menu_after_distinct_length_rule": len(LENGTHS) ** len(NAMES) - len(LENGTHS)},
               "control": control, "eye": eye, "null": null, "runtime_seconds": perf_counter() - start}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"eye_count": eye["count"], "plant_count": control["planted"]["count"],
                      "corrupted_count": control["corrupted"]["count"],
                      "null_draws": null["accepted"], "inclusive_tail": null["inclusive_tail"],
                      "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
