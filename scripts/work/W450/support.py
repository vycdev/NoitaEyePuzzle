"""Exact support and histogram-relaxation certificates for the frozen W450 menu."""

import argparse
import json
import random
from itertools import permutations, product
from pathlib import Path
from time import perf_counter

from trial import (
    ALPHABET, CSV, GENERATED, JSON, LANGUAGE_HEAD, MENU, PROTECTED, RAW_PAYLOAD, RESULTS,
    SEED, agenda, coeff, pin, protocol_hash, read_eyes, scalar, utc, write_json,
)

from physical import FORWARD, INVERSE


def chart_support():
    chart = range(83)
    sizes = {}
    for reversed_digits in (False, True):
        counts = []
        for a, b in product(range(5), repeat=2):
            key = reversed_digits, a, b
            forward = sum(FORWARD[key][rank] < 83 for rank in chart)
            inverse = sum(INVERSE[key][rank] < 83 for rank in chart)
            assert forward == inverse
            if not reversed_digits:
                # The leading blocks x=0,1,2 always contribute 75.
                # At x=3, y=0 allows five z values and y=1 allows three.
                shift = 3 * a % 5
                partial = {0: 5 + (3, 2, 1, 1, 2)[b], 1: 3, 2: 0, 3: 0, 4: 3}
                assert forward == 75 + partial[shift]
            counts.append(forward)
        sizes["reverse" if reversed_digits else "canonical"] = [
            counts[5 * i:5 * (i + 1)] for i in range(5)
        ]
    periods = []
    for setting in MENU:
        keys = set(coeff(setting, j) for j in range(306))
        safe = [rank for rank in chart if all(FORWARD[key][rank] < 83 for key in keys)]
        always_admitted_wire = [rank for rank in chart if all(INVERSE[key][rank] < 83 for key in keys)]
        never_admitted_wire = [rank for rank in chart if all(INVERSE[key][rank] >= 83 for key in keys)]
        models = [sizes["reverse" if rev else "canonical"][a][b] for rev, a, b in keys]
        periods.append({
            "setting": setting.label,
            "phase_coefficients": [list(key[1:]) for key in sorted(keys)],
            "per_phase_support_min_max": [min(models), max(models)],
            "safe_plaintext_ranks": safe,
            "safe_language_head": [letter for index, letter in enumerate(LANGUAGE_HEAD) if index in safe],
            "safe_wire_rank_count": len(always_admitted_wire),
            "no_phase_wire_ranks": never_admitted_wire,
        })
    return {"chart_overlap_by_a_then_b": sizes, "full_period_settings": periods}


def matching_and_cover(neighbors):
    """Augment a matching; use alternating reachability to get a dual cover."""
    n = len(neighbors)
    match_right = [-1] * n

    def augment(left, seen):
        for right in neighbors[left]:
            if right in seen:
                continue
            seen.add(right)
            if match_right[right] == -1 or augment(match_right[right], seen):
                match_right[right] = left
                return True
        return False

    for left in range(n):
        augment(left, set())
    matched_left = {left for left in match_right if left >= 0}
    frontier = list(i for i in range(n) if i not in matched_left)
    reachable_left, reachable_right = set(frontier), set()
    while frontier:
        left = frontier.pop()
        for right in neighbors[left]:
            if right in reachable_right or match_right[right] == left:
                continue
            reachable_right.add(right)
            mate = match_right[right]
            assert mate >= 0, "Maximum matching has an augmenting path"
            if mate not in reachable_left:
                reachable_left.add(mate)
                frontier.append(mate)
    return match_right, set(range(n)) - reachable_left, reachable_right


def certify(wire, keys):
    assert len(wire) == len(keys)
    neighbors = [[right for right, key in enumerate(keys) if scalar(rank, *key, inverse=True) < 83]
                 for rank in wire]
    match_right, left_cover, right_cover = matching_and_cover(neighbors)
    matched_left = [left for left in match_right if left >= 0]
    assert len(matched_left) == len(set(matched_left)) == len(left_cover) + len(right_cover)
    for right, left in enumerate(match_right):
        if left >= 0:
            assert INVERSE[keys[right]][wire[left]] < 83
    for left, rank in enumerate(wire):
        for right, key in enumerate(keys):
            if INVERSE[key][rank] < 83:
                assert left in left_cover or right in right_cover
    return len(matched_left), {
        "right_to_left": match_right,
        "left_cover": sorted(left_cover),
        "right_cover": sorted(right_cover),
    }


def tiny_matching_controls():
    rng = random.Random(SEED)
    oracle_keys = tuple(INVERSE)
    strata = {"deficient": 0, "full": 0, "nontrivial_repair": 0}
    for i in range(64):
        n = 2 + i % 5
        wire = tuple(rng.choice((0, 3, 28, 29, 33, 75, 79, 81, 82)) for _ in range(n))
        keys = [rng.choice(oracle_keys) for _ in wire]
        matched, _ = certify(wire, keys)
        brute = max(sum(INVERSE[key][rank] < 83 for rank, key in zip(arrangement, keys))
                    for arrangement in set(permutations(wire)))
        assert matched == brute
        strata["full" if matched == len(wire) else "deficient"] += 1
        strata["nontrivial_repair"] += sum(INVERSE[key][rank] < 83 for rank, key in zip(wire, keys)) < matched
    assert all(strata.values())
    return strata


def run():
    start = utc()
    begin = perf_counter()
    support = chart_support()
    tiny = tiny_matching_controls()
    trial = json.loads((RESULTS / "trial.json").read_bytes())
    assert trial["protocol_sha256"] == protocol_hash()
    assert trial["input"] == [pin(CSV), pin(JSON)]
    assert trial["menu"] == [setting.label for setting in MENU]
    panels = read_eyes()
    results, certificates = [], []
    cut = PROTECTED - RAW_PAYLOAD
    witness_count = 0
    for s, setting in enumerate(MENU):
        by_panel = []
        for m, panel in enumerate(panels):
            phases, keys = agenda(panel, setting)
            before = trial["eye"][s][m]
            wire = panel.wire[RAW_PAYLOAD:]
            analysis = [INVERSE[key][rank] for key, rank in zip(keys, wire)]
            for label, floor in (("first_bad", 0), ("first_bad_tail", cut)):
                witness = before.get(label)
                earliest = next((i for i in range(floor, len(wire)) if analysis[i] >= 83), None)
                if earliest is None:
                    assert witness is None
                    continue
                raw_i = earliest + RAW_PAYLOAD
                cell = panel.shapes[raw_i]
                pupils = [panel.rows[r][c] for r, c in cell["coordinates"]]
                rank = int("".join(map(str, pupils)), 5)
                assert witness == {
                    "raw_index": raw_i, "body_index": raw_i - 1, "payload_index": earliest,
                    "native_pair": cell["row_pair"], "coordinates": cell["coordinates"],
                    "clock": phases[earliest], "coefficients": list(keys[earliest][1:]),
                    "cipher_rank": rank, "inverse_rank": INVERSE[keys[earliest]][rank],
                }
                witness_count += 1
            prefix_bad = sum(value >= 83 for value in analysis[:cut])
            tail_bad = sum(value >= 83 for value in analysis[cut:])
            assert prefix_bad + tail_bad == before["bad_ranks"]
            matched, certificate = certify(wire[cut:], keys[cut:])
            forced = len(keys) - cut - matched
            assert forced <= tail_bad
            by_panel.append({
                "body": panel.name,
                "prefix_bad": prefix_bad,
                "tail_bad": tail_bad,
                "forced_tail_bad": forced,
                "tail_ordering_excess": tail_bad - forced,
            })
            certificates.append({"setting": setting.label, "body": panel.name, **certificate})
        results.append({"setting": setting.label, "panels": by_panel})
    record = {
        "start": start, "end": utc(), "elapsed_seconds": perf_counter() - begin,
        "protocol_sha256": protocol_hash(),
        "code": pin(Path(__file__).resolve()),
        "support": support,
        "tiny_matching_controls": tiny,
        "failed_cell_witness_replays": witness_count,
        "tail_cases": results,
        "certificates": write_json(GENERATED / "matching_certificates.json", certificates),
    }
    write_json(RESULTS / "support.json", record)
    print(json.dumps({key: record[key] for key in
                      ("start", "end", "elapsed_seconds", "failed_cell_witness_replays")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preflight", "run"))
    if parser.parse_args().command == "preflight":
        print(json.dumps(tiny_matching_controls()))
        chart_support()
    else:
        run()
