"""Check whether surviving tandem offsets can coexist in one late-copy graph."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import combinations

import independent
from copies import ATLAS, contradiction, oracle_feasible, qualify_origins, verify_proof
from copies import verify_relaxed_consistency
from independent_origins import STARTS, connect, indices
from offset_triangle import TRIANGLE, origin_triples, propagate
from screen import GENERATED, read_protocol, RESULTS, SHORT, WIDTH, dump, pin, read_inputs, utc
from trial import atlas_rows

SEED = 20268203224
CPU_LIMIT = 900
COLUMN_COUNT = 28
STARTS_IN_BODY = (71, 74, 72)


def as_omissions(columns):
    return frozenset(2 * col + edge for col in columns for edge in (0, 1))


def grouped_search(rows, dropped, budget, width):
    path = contradiction(rows, as_omissions(dropped), width)
    if not path:
        return sorted(dropped), None
    children = []
    if budget:
        for column in dict.fromkeys(i // 2 for i, _ in path):
            good, proof = grouped_search(rows, dropped | {column}, budget - 1, width)
            if good is not None:
                return good, None
            children.append(proof)
    return None, (path, children)


def verify_grouped_proof(rows, proof, dropped, budget, width):
    path, children = proof
    assert verify_proof(rows, (path, []), as_omissions(dropped), 0, width) == 1
    groups = list(dict.fromkeys(i // 2 for i, _ in path))
    assert len(children) == (len(groups) if budget else 0)
    return 1 + sum(verify_grouped_proof(rows, child, dropped | {group}, budget - 1, width)
                   for group, child in zip(groups, children))


def audited(rows, width=WIDTH):
    choices, proof = grouped_search(rows, frozenset(), 3, width)
    if choices is not None:
        assert len(choices) <= 3 and verify_relaxed_consistency(rows, as_omissions(choices), width)
        return True, None, 0
    return False, proof, verify_grouped_proof(rows, proof, frozenset(), 3, width)


def qualify_grouped():
    rng = random.Random(SEED)
    totals = Counter()
    for width in (5, 7):
        for _ in range(128):
            count = rng.randint(4, 7)
            rows = [(rng.randrange(width), rng.randrange(width), rng.randrange(width))
                    for i in range(2 * count)]
            oracle = any(oracle_feasible([row for i, row in enumerate(rows) if i // 2 not in omitted], width)
                         for omitted in combinations(range(count), 3))
            compatible, _, _ = audited(rows, width)
            assert oracle == compatible
            totals[compatible] += 1
    plants = Counter()
    for case in range(24):
        sign = (-1, 1)[case % 2]
        chart = rng.sample(range(WIDTH), WIDTH)
        word = [rng.randrange(WIDTH) for _ in range(COLUMN_COUNT)]
        starts = [rng.randrange(399) for _ in range(3)]
        initial = rng.sample(range(WIDTH), 3)
        origins = rng.sample([(h, k) for h in range(23) for k in range(17)], 3)
        phase = [[(offset + independent.displacement(start + i, 1, sign, *origin)) % WIDTH
                  for i in range(COLUMN_COUNT)] for offset, start, origin in zip(initial, starts, origins)]
        for changes in range(4):
            third = word.copy()
            for i in rng.sample(range(COLUMN_COUNT), changes):
                third[i] = (third[i] + rng.randrange(1, WIDTH)) % WIDTH
            cipher = [[chart[(p + offset) % WIDTH] for p, offset in zip(text, trace)]
                      for text, trace in zip((word, word, third), phase)]
            rows = [(cipher[0][i], cipher[j][i], (phase[j][i] - phase[0][i]) % WIDTH)
                    for i in range(COLUMN_COUNT) for j in (1, 2)]
            assert audited(rows)[0]
            plants[changes] += 1
    return {"exhaustive_tiny_cases": sorted(totals.items()), "triangles_by_altered_column_count": sorted(plants.items())}


def geometry_check(registrations):
    catalogue = {name: (x, at_x, y, at_y, length) for name, x, at_x, y, at_y, length in registrations}
    for name, a, b in (("P09", 0, 1), ("P14", 0, 2), ("P17", 1, 2)):
        body_a, start_a, body_b, start_b, length = catalogue[name]
        assert (body_a, body_b) == (TRIANGLE[a], TRIANGLE[b])
        clipped_a = STARTS_IN_BODY[a] - start_a
        clipped_b = STARTS_IN_BODY[b] - start_b
        assert 0 <= clipped_a == clipped_b <= length - COLUMN_COUNT


def recover_masks(proof_rows, triples):
    masks = []
    for proofs, (a, b) in zip(proof_rows, ((0, 1), (1, 2), (0, 2))):
        masks_per_pair = {}
        for u, v in {(t[a], t[b]) for t in triples}:
            rejected = {data[0] for data in proofs[str((u, v))]}
            assert len(rejected) == len(proofs[str((u, v))])
            masks_per_pair[u, v] = ((1 << WIDTH) - 1) ^ sum(1 << delta for delta in rejected)
        masks.append(masks_per_pair)
    return masks


def candidate_rows(raw, phases, triple):
    a, b, c = triple
    row_a, row_b, row_c = [raw[body][start + 1:start + COLUMN_COUNT + 1]
                          for body, start in zip(TRIANGLE, STARTS_IN_BODY)]
    phase_a, phase_b, phase_c = [phases[origin][start:start + COLUMN_COUNT]
                                for origin, start in zip((a, b, c), STARTS_IN_BODY)]
    return [(x, y, z, db - da, dc - da) for x, y, z, da, db, dc in
            zip(row_a, row_b, row_c, phase_a, phase_b, phase_c)]


def do_sign(sign, raw, origin_state, phases, proof_rows, previous, deadline):
    masks = recover_masks(proof_rows, origin_state)
    clauses, survivors, checked = 0, 0, 0
    first_negative = None
    for u, v, w in origin_state:
        base = candidate_rows(raw, phases, (u, v, w))
        for ab, bc in ((ab, bc) for ab in indices(masks[0][u, v]) for bc in indices(masks[1][v, w])):
            ac = (ab + bc) % WIDTH
            if not (masks[2][u, w] & (1 << ac)):
                continue
            if time.process_time() > deadline:
                return {"sign": sign, "status": "UNKNOWN: cap", "checked": checked,
                        "survivors": survivors, "proof_nodes": clauses, "first_negative": first_negative}
            rows = [(a, b, (db + ab) % WIDTH) if j == 0 else (a, c, (dc + ac) % WIDTH)
                    for a, b, c, db, dc in base for j in (0, 1)]
            good, proof, nodes = audited(rows)
            survivors += good
            checked += 1
            clauses += nodes
            if not good and first_negative is None:
                first_negative = {"origin_pair_indexes": [u, v, w], "deltas": [ab, bc, ac],
                                  "equations": rows, "proof": proof}
    assert checked == previous["relative_displacement_joins"]
    return {"sign": sign, "status": "complete", "checked": checked, "survivors": survivors,
            "proof_nodes": clauses, "first_negative": first_negative}


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 7 ")
    controls = qualify_grouped()
    baseline = json.loads((RESULTS / "offset_triangle.json").read_bytes())
    assert all(row["status"] == "complete" for row in baseline["triangle"])
    _, raw, _, inputs = read_inputs()
    assert inputs == baseline["inputs"]
    registrations = atlas_rows(ATLAS.read_text(encoding="utf-8"))
    geometry_check(registrations)
    payload = (GENERATED / "offset_triangle_proofs.json").read_bytes()
    assert pin(payload) == {key: baseline["proofs"][key] for key in ("bytes", "sha256")}
    proofs = json.loads(payload)
    matrices = (GENERATED / "independent_origin_bounds.bin").read_bytes()
    matrix_receipt = json.loads((RESULTS / "independent_origins.json").read_bytes())
    assert pin(matrices) == {key: matrix_receipt["bulk"][key] for key in ("bytes", "sha256")}
    matrix_rows = [matrices[i:i + STARTS ** 2] for i in range(0, len(matrices), STARTS ** 2)]
    phase_table = qualify_origins(max(map(len, raw)) - 1)
    outcomes = []
    deadline = time.process_time() + CPU_LIMIT
    for sign, subset, proof_rows, previous in zip((1, -1), (matrix_rows[:18], matrix_rows[18:]), proofs, baseline["triangle"]):
        assert sign == previous["sign"]
        relation = connect(registrations[5:], subset[5:], 2)
        state = origin_triples(relation, propagate(relation))
        assert len(state) == previous["candidate_origin_triples"]
        phases = [phase_table[sign, h, k] for h in range(23) for k in range(17)]
        report = do_sign(sign, raw, state, phases, proof_rows, previous, deadline)
        outcomes.append(report)
        print(sign, report["status"], report["checked"], report["survivors"], flush=True)
        if report["status"] != "complete":
            break
    print(dump(RESULTS / "triangle_graph.json", {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
               "protocol": pin(protocol), "inputs": inputs, "controls": controls, "outcomes": outcomes}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
