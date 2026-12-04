"""Certify offset joins on the independently mounted tandem copy relaxation."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import combinations

import independent
from copies import ATLAS, certified, qualify_origins
from independent_origins import FULL_DOMAIN, STARTS, connect, indices
from screen import GENERATED, read_protocol, RESULTS, SHORT, WIDTH, dump, pin, read_inputs, utc
from trial import atlas_rows

SEED = 20265203224
PROCESS_BUDGET = 1200
TRIANGLE = tuple(SHORT.index(body) for body in ("E4", "W4", "E5"))


def mod_sum_direct(first, second, result, width):
    return sum(result & (1 << ((a + b) % width)) != 0
               for a in indices(first) for b in indices(second))


def mod_sum_rotations(first, second, result, width):
    full = (1 << width) - 1
    return sum(bin((((second << a) | (second >> (width - a))) & full) & result).count("1")
               for a in indices(first))


def qualify_offsets():
    rng = random.Random(SEED)
    joins = Counter()
    for width in (5, 7):
        for _ in range(128):
            masks = [rng.randrange(1 << width) for _ in range(3)]
            actual = mod_sum_rotations(*masks, width)
            assert actual == mod_sum_direct(*masks, width)
            joins[actual > 0] += 1
    controls = Counter()
    for case in range(24):
        sign = (1, -1)[case % 2]
        chart = rng.sample(range(WIDTH), WIDTH)
        starts = (11 + case, 21 + case, 382 + case)
        origins = rng.sample([(h, k) for h in range(23) for k in range(17)], 3)
        offsets = rng.sample(range(WIDTH), 3)
        size = 39
        source = [rng.randrange(WIDTH) for _ in range(size)]
        for changes in (0, 1, 2):
            third = source.copy()
            for i in rng.sample(range(size), changes):
                third[i] = (third[i] + rng.randrange(1, WIDTH)) % WIDTH
            phases = [[independent.displacement(t0 + i + case % 2, 1, sign, *origin) for i in range(size)]
                      for t0, origin in zip(starts, origins)]
            packets = [[chart[(p + phase + offset) % WIDTH] for p, phase in zip(body, trace)]
                       for body, trace, offset in zip((source, source, third), phases, offsets)]
            known = [(offsets[b] - offsets[a]) % WIDTH for a, b in ((0, 1), (1, 2), (0, 2))]
            for (a, b), delta in zip(((0, 1), (1, 2), (0, 2)), known):
                eq = [(x, y, (delta + phase_b - phase_a) % WIDTH)
                      for x, y, phase_a, phase_b in zip(packets[a], packets[b], phases[a], phases[b])]
                grade, _, _, _ = certified(eq)
                assert grade <= (changes if b == 2 else 0)
                controls[changes, grade] += 1
            masks = [1 << offset for offset in known]
            assert mod_sum_direct(*masks, WIDTH) == mod_sum_rotations(*masks, WIDTH) == 1
    witness = [(2, 5, 0), (2, 5, 1), (2, 5, 2), (4, 3, 5), (4, 3, 5), (4, 3, 6)]
    assert certified(witness)[0] == 3
    for at, edge, expected in ((0, (2, 5, 1), 2), (2, (2, 5, 1), 1), (5, (4, 3, 5), 0)):
        witness[at] = edge
        assert certified(witness)[0] == expected
    return {"exhaustive_small_joins": sorted(joins.items()), "planted_triangle_count": 24,
            "planted_window_checks": sorted(controls.items()), "repeated_arrow_mutations": 3}



def verify_sign_alias(registrations, matrices):
    compared = 0
    for (_, _, a0, _, b0, _), plus, minus in zip(registrations, matrices[:18], matrices[18:]):
        gap = b0 - a0
        for h_a in range(23):
            for k_a in range(17):
                a = 17 * h_a + k_a
                flipped_k_b = (k_a - gap) % 17
                for h_b in range(23):
                    for k_b in range(17):
                        b = 17 * h_b + k_b
                        flipped_a = 17 * h_a + (k_b + gap) % 17
                        flipped_b = 17 * h_b + flipped_k_b
                        assert plus[a * STARTS + b] == minus[flipped_a * STARTS + flipped_b]
                        compared += 1
    return compared


def group_robustness(subsets, registrations, pair):
    selected = [i for i, (_, a, _, b, _, _) in enumerate(registrations) if (a, b) == pair]
    group = [registrations[i][0] for i in selected]
    best_worst = [min(map(max, zip(*(subset[i] for i in selected)))) for subset in subsets]
    for count in range(1, len(selected) + 1):
        failures = []
        for choice in combinations(selected, count):
            minima = [min(map(max, zip(*(subset[i] for i in choice)))) for subset in subsets]
            if all(floor > 2 for floor in minima):
                failures.append({"windows": [registrations[i][0] for i in choice], "best_worst": minima})
        if failures:
            break
    return {"group": group, "best_worst": best_worst, "smallest_two_difference_contradictions": failures}


def propagate(pairs):
    domains = {v: FULL_DOMAIN for edge in pairs for v in edge}
    while True:
        reduced = domains.copy()
        for (a, b), (forward, reverse) in pairs.items():
            reduced[a] &= sum(1 << i for i in indices(domains[a]) if forward[i] & domains[b])
            reduced[b] &= sum(1 << i for i in indices(domains[b]) if reverse[i] & domains[a])
        if reduced == domains or not all(reduced.values()):
            return reduced
        domains = reduced


def origin_triples(pairs, domains):
    a, b, c = TRIANGLE
    ab, _ = pairs[a, b]
    ac, _ = pairs[a, c]
    bc, _ = pairs[b, c]
    return [(u, v, w) for u in indices(domains[a]) for v in indices(domains[b] & ab[u])
            for w in indices(domains[c] & ac[u] & bc[v])]


def offset_masks(pair, origin_pairs, phases, raw, registrations, deadline):
    a, b = pair
    windows = [(name, left, right, length) for name, x, left, y, right, length in registrations
               if (x, y) == pair]
    verified = Counter()
    all_proofs, masks = {}, {}
    for index_a, index_b in origin_pairs:
        phase_a, phase_b = phases[index_a], phases[index_b]
        lists = [(name, [(raw[a][left + i + 1], raw[b][right + i + 1],
                         (phase_b[right + i] - phase_a[left + i]) % WIDTH) for i in range(length)])
                 for name, left, right, length in windows]
        support = 0
        proofs = []
        for delta in range(WIDTH):
            if time.process_time() > deadline:
                raise TimeoutError("Frozen offset-triangle process budget exhausted")
            for name, equations in lists:
                shifted = [(x, y, (d + delta) % WIDTH) for x, y, d in equations]
                level, _, proof, checks = certified(shifted)
                verified["signed_proof_nodes"] += checks
                verified["window_checks"] += 1
                if level == 3:
                    proofs.append([delta, name, proof])
                    break
            else:
                support |= 1 << delta
        masks[index_a, index_b] = support
        verified["tested_offsets"] += WIDTH
        verified["allowed_offsets"] += bin(support).count("1")
        all_proofs[str((index_a, index_b))] = proofs
    return masks, dict(verified), all_proofs


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 4 ")
    controls = qualify_offsets()
    chart_data = json.loads((RESULTS / "independent_origins.json").read_bytes())
    data = (GENERATED / "independent_origin_bounds.bin").read_bytes()
    assert pin(data) == {key: chart_data["bulk"][key] for key in ("bytes", "sha256")}
    matrices = [data[i:i + STARTS ** 2] for i in range(0, len(data), STARTS ** 2)]
    subsets = (matrices[:18], matrices[18:])
    atlas = ATLAS.read_bytes()
    assert pin(atlas) == chart_data["atlas"]
    registrations = atlas_rows(atlas.decode("utf-8"))
    _, raw, _, inputs = read_inputs()
    assert inputs == chart_data["inputs"]
    alias = verify_sign_alias(registrations, matrices)
    groups = {f"{a}-{b}": group_robustness(subsets, registrations, (SHORT.index(a), SHORT.index(b)))
              for a, b in (("W1", "E2"), ("W4", "E5"))}
    phase_table = qualify_origins(max(map(len, raw)) - 1)
    deadline = time.process_time() + PROCESS_BUDGET
    signed, bulk = [], []
    for sign, subset in zip((1, -1), subsets):
        pairs = connect(registrations[5:], subset[5:], 2)
        domains = propagate(pairs)
        triples = origin_triples(pairs, domains)
        edge_options = [sorted({(triple[i], triple[j]) for triple in triples}) for i, j in ((0, 1), (1, 2), (0, 2))]
        phases = [phase_table[sign, h, k] for h in range(23) for k in range(17)]
        a, b, c = TRIANGLE
        checked, summaries, proofs = [], [], []
        try:
            for edge, options in zip(((a, b), (b, c), (a, c)), edge_options):
                masks, audit, proof = offset_masks(edge, options, phases, raw, registrations, deadline)
                checked.append(masks)
                summaries.append({"edge": [SHORT[v] for v in edge], "origin_pairs": len(options), **audit})
                proofs.append(proof)
        except TimeoutError:
            signed.append({"sign": sign, "status": "UNKNOWN: cap", "edges_completed": summaries})
            bulk.append(proofs)
            break
        joined = []
        for u, v, w in triples:
            delta_masks = checked[0][u, v], checked[1][v, w], checked[2][u, w]
            direct = mod_sum_direct(*delta_masks, WIDTH)
            assert direct == mod_sum_rotations(*delta_masks, WIDTH)
            joined.append(direct)
        signed.append({"sign": sign, "status": "complete", "candidate_origin_triples": len(triples),
                       "surviving_origin_triples": sum(count > 0 for count in joined),
                       "relative_displacement_joins": sum(joined), "edges": summaries})
        bulk.append(proofs)
    proof_pin = dump(GENERATED / "offset_triangle_proofs.json", bulk)
    result = {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
              "protocol": pin(protocol), "inputs": inputs, "controls": controls, "sign_alias_checks": alias,
              "groups": groups, "triangle": signed, "proofs": proof_pin}
    print(dump(RESULTS / "offset_triangle.json", result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
