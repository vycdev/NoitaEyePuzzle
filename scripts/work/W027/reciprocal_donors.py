"""W027: compare three source arrangements using matched known keys."""

import ast
from collections import Counter
import csv
import hashlib
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
import time


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BOOK_SHA256 = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
ENCODER = ROOT / "scripts/near_class_recovery_gate_20261025.py"
NOTE = ROOT / "notes/work/WORK_W027.md"
OUT = ROOT / "results/work/W027"
CASES = 2048
SIZES = (24, 4, 13, 4, 4)
SEEDS = {"source": 270271, "reassignment": 270272, "keys": 270273}
ARMS = ("reciprocal", "same_order", "reassigned")
TARGET = (True,) * 24 + (False,) * 4 + (True,) * 4 + (False,) * 4 + (True,) * 13
CHECKPOINTS = (28, 32, 36, 49)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_encoder(source):
    # Import the pure definitions only. The old controller has run-specific setup.
    names = {"key", "legal", "physical"}
    functions = [node for node in ast.parse(source).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in functions} == names
    scope = {}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(ENCODER), "exec"), scope)
    return scope["key"], scope["legal"], scope["physical"]


def draw_case(text, case, stride, rng):
    band = stride // 4
    origin = case * stride
    common = tuple(origin + index * band + rng.randrange(band - size + 1)
                   for index, size in enumerate(SIZES[:3]))
    donors = range(origin + 3 * band, origin + 4 * band - 3, 4)
    eligible = [(a, b) for a, b in combinations(donors, 2)
                if all(x != y for x, y in zip(text[a:a+4], text[b:b+4]))]
    assert eligible, f"No eligible donor pair in case {case}"
    a, b = rng.choice(eligible)
    if rng.randrange(2):
        a, b = b, a
    return (*common, a, b), len(eligible)


def replay(key, plaintext):
    """Follow each card's position through the inverse pull permutation."""
    size = len(key["S"])
    forward = [0] * size
    for destination, source in enumerate(key["S"]):
        forward[source] = destination
    positions = tuple(range(size))
    emissions, states = [], [positions]
    for letter in plaintext:
        emissions.append(positions.index(key["read"][letter]))
        x, y = key["transpositions"][letter]
        positions = tuple(forward[site] for site in positions)
        positions = tuple(y if site == x else x if site == y else site for site in positions)
        states.append(positions)
    return emissions, states


def equalities(left, right):
    assert len(left) == len(right)
    return tuple(a == b for a, b in zip(left, right))


def bit_string(flags):
    return format(sum(int(flag) << index for index, flag in enumerate(flags)), "013x")


def holm(p_values):
    adjusted = {}
    floor = 0.0
    for rank, (name, p_value) in enumerate(sorted(p_values.items(), key=lambda item: item[1])):
        floor = max(floor, min(1.0, (len(p_values) - rank) * p_value))
        adjusted[name] = floor
    return adjusted


def sign_tail(differences):
    counts = Counter(abs(value) for value in differences if value)
    distribution = {0: 1}
    for magnitude, count in sorted(counts.items()):
        shifts = [(magnitude * (2 * positive - count), comb(count, positive))
                  for positive in range(count + 1)]
        updated = Counter()
        for subtotal, ways in distribution.items():
            for shift, multiplicity in shifts:
                updated[subtotal + shift] += ways * multiplicity
        distribution = updated
    observed = sum(differences)
    numerator = sum(ways for total, ways in distribution.items() if total >= observed)
    return numerator / (1 << sum(counts.values()))


def check_components(legal, encode):
    key = {"S": [1, 2, 3, 4, 5, 0], "read": [0, 2, 4],
           "transpositions": [(-1, -1), (0, 2), (2, 4)]}
    expected_decks = [(0, 1, 2, 3, 4, 5), (3, 2, 1, 4, 5, 0),
                      (2, 1, 0, 5, 4, 3), (1, 0, 5, 4, 3, 2)]
    plaintext = [1, 2, 0]
    emissions, states = replay(key, plaintext)
    assert legal(key, 6) and emissions == encode(key, [plaintext], 6)[0] == [2, 5, 2]
    decks = [tuple(state.index(site) for site in range(6)) for state in states]
    assert decks == expected_decks
    left = [0] * len(TARGET)
    right = [int(not equal) for equal in TARGET]
    assert equalities(left, right) == TARGET
    for index in range(len(TARGET)):
        right[index] ^= 1
        assert equalities(left, right) != TARGET
        right[index] ^= 1
    assert sign_tail([0, 0]) == 1 and sign_tail([1, 1, -1, 0]) == 0.5
    assert sign_tail([2, -1]) == 0.5 and sign_tail([2, 1]) == 0.25
    assert holm({"a": 0.03, "b": 0.02}) == {"b": 0.04, "a": 0.04}


def main():
    started = time.perf_counter()
    book = BOOK.read_bytes()
    assert sha256(book) == BOOK_SHA256, "Unexpected source bytes"
    lines = book.decode("utf-8").splitlines()
    text = "".join(lines[lines.index("RUNE I."):lines.index("GLOSSARY")]).upper()
    text = [ord(letter) - ord("A") for letter in text if "A" <= letter <= "Z"]
    stride = len(text) // CASES
    assert stride // 4 >= max(SIZES)
    encoder_source = ENCODER.read_bytes()
    sample_key, legal_key, encode = load_encoder(encoder_source)
    check_components(legal_key, encode)

    source_rng = random.Random(SEEDS["source"])
    key_rng = random.Random(SEEDS["keys"])
    order = list(range(CASES))
    random.Random(SEEDS["reassignment"]).shuffle(order)
    partners = [None] * CASES
    blocks = list(zip(order[::2], order[1::2]))
    for case, partner in blocks:
        partners[case] = partner
        partners[partner] = case
    assert sorted(partners) == list(range(CASES))

    draws = [draw_case(text, case, stride, source_rng) for case in range(CASES)]
    used = sorted((offset, offset + size) for offsets, _ in draws
                  for offset, size in zip(offsets, SIZES))
    assert all(end <= next_start for (_, end), (next_start, _) in zip(used, used[1:]))
    pieces = [[text[offset:offset+size] for offset, size in zip(offsets, SIZES)]
              for offsets, _ in draws]

    hit_flags = {arm: [] for arm in ARMS}
    state_counts = {arm: [0] * (len(TARGET) + 1) for arm in ARMS}
    hit_state_counts = {arm: [0] * (len(TARGET) + 1) for arm in ARMS}
    rows = []
    repeated_reassigned_pairs = 0
    for case, (prefix, bridge, tail, a, b) in enumerate(pieces):
        partner = partners[case]
        a_prime, b_prime = pieces[partner][3:]
        repeated_reassigned_pairs += (a, b) == (a_prime, b_prime)
        key = sample_key(key_rng, 26)
        assert legal_key(key)
        left, right = prefix + a + bridge, prefix + b + bridge
        offsets, eligible_count = draws[case]
        row = [case, partner, *offsets, eligible_count]
        for arm, (donor_left, donor_right) in zip(ARMS, ((b, a), (a, b), (b_prime, a_prime))):
            plaintext = [left + donor_left + tail, right + donor_right + tail]
            assert equalities(*plaintext) == TARGET
            ciphertext = encode(key, plaintext)
            traces = [replay(key, side) for side in plaintext]
            assert [emissions for emissions, _ in traces] == ciphertext
            assert all(x != y for side in ciphertext for x, y in zip(side, side[1:]))

            mask = equalities(*ciphertext)
            hit = mask == TARGET
            states = equalities(traces[0][1], traces[1][1])
            assert all(states[:25]) and len(set(states[36:])) == 1
            hit_flags[arm].append(hit)
            for boundary, coincident in enumerate(states):
                state_counts[arm][boundary] += coincident
                hit_state_counts[arm][boundary] += hit and coincident
            row.extend((bit_string(mask), bit_string(states)))
        rows.append(row)

    reciprocal = hit_flags["reciprocal"]
    results = {}
    for control in ARMS[1:]:
        pairs = Counter(zip(reciprocal, hit_flags[control]))
        differences = [int(r) - int(c) for r, c in zip(reciprocal, hit_flags[control])]
        units = differences if control == "same_order" else [differences[i] + differences[j] for i, j in blocks]
        results[control] = {
            "both_hit": pairs[True, True], "reciprocal_only": pairs[True, False],
            "control_only": pairs[False, True], "neither_hit": pairs[False, False],
            "net_hits_by_test_unit": dict(sorted(Counter(units).items())),
            "p_one_sided_exact": sign_tail(units),
        }
    adjusted = holm({name: row["p_one_sided_exact"] for name, row in results.items()})
    for name in results:
        results[name]["p_holm"] = adjusted[name]
    hits = {arm: sum(hit_flags[arm]) for arm in ARMS}
    lead = (hits["reciprocal"] >= 10 and
            all(hits["reciprocal"] > hits[arm] and adjusted[arm] <= 0.05 for arm in ARMS[1:]))

    protocol = NOTE.read_text().split("## Test as fixed before running\n\n")[1].split("\n## What was run\n")[0]
    fields = ["case", "reassigned_partner", "prefix_offset", "bridge_offset", "tail_offset",
              "a_offset", "b_offset", "eligible_unordered_donor_pairs"]
    fields.extend(f"{arm}_{kind}_lsb_first" for arm in ARMS for kind in ("mask", "states"))
    with (OUT / "cases.csv").open("w", encoding="ascii", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)
    receipt = {
        "verdict": "SIGNAL" if lead else "NOTHING", "eye_data": False, "gate": "none",
        "protocol_sha256": sha256(protocol.encode()), "script_sha256": sha256(Path(__file__).read_bytes()),
        "book_sha256": BOOK_SHA256, "encoder_source_sha256": sha256(encoder_source),
        "case_receipt_sha256": sha256((OUT / "cases.csv").read_bytes()),
        "normalized_book_characters": len(text), "stratum_width": stride, "band_width": stride // 4,
        "cases_per_arm": CASES, "seeds": SEEDS, "block_count": len(blocks),
        "reassigned_identical_ordered_donors": repeated_reassigned_pairs,
        "target_equalities": "".join("1" if equal else "0" for equal in TARGET),
        "hits": hits, "comparisons": results, "highlighted_state_boundaries": CHECKPOINTS,
        "state_coincidences_by_update": state_counts,
        "state_coincidences_among_hits_by_update": hit_state_counts,
        "checked_emissions": CASES * len(ARMS) * 2 * len(TARGET),
        "run_elapsed_seconds": round(time.perf_counter() - started, 6),
    }
    if not hits["reciprocal"]:
        receipt["reciprocal_mean_hit_upper_95"] = 1 - 0.05 ** (1 / CASES)
    (OUT / "summary.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="ascii")
    print(json.dumps({key: receipt[key] for key in ("verdict", "hits", "comparisons", "run_elapsed_seconds")}, indent=2))


if __name__ == "__main__":
    main()
