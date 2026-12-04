"""Qualify and screen the independent-origin shared-renaming relaxation."""

import subprocess
from random import Random
from time import perf_counter

from screen import LENGTHS, OPENING, ORDER, ROOT, atlas_rows, eye_bodies, no_doubles
from screen import synthetic_row, upper_tail, write_receipt
from shared_map import masked_shuffle, retained_cells

NATIVE = ROOT / "generated/work_W230/origin_map"
WIDTH = 25
TRACKS = len(ORDER)
DRAWS = 63


def embed(background, origins, rows):
    planted = list(background)
    for (track, start), row in zip(origins, rows):
        body = planted[track]
        planted[track] = body[:start] + row + body[start + len(row):]
    return tuple(planted)


def make_case(case):
    rng = Random(f"W230|origin-map|{case}")
    origins = [(i, rng.randrange(OPENING, 43)) for i in range(TRACKS)]
    perm = rng.sample(range(TRACKS), TRACKS)
    while sum(i != j for i, j in enumerate(perm)) < 3:
        perm = rng.sample(range(TRACKS), TRACKS)
    endpoints = [(j, rng.randrange(68, LENGTHS[j] - WIDTH + 1)) for j in perm]
    planted = [[*a, *b] for a, b in zip(origins, endpoints)]
    for tries in range(1, 10_001):
        background = tuple(synthetic_row(rng, n) for n in LENGTHS)
        bank = tuple(synthetic_row(rng, WIDTH) for _ in ORDER)
        chart = rng.sample(range(83), 83)
        names = [rng.sample(range(83), 83) for _ in ORDER]
        left = embed(background, origins, bank)
        right_shared = tuple(tuple(chart[a] for a in row) for row in bank)
        right_independent = tuple(tuple(table[a] for a in row) for row, table in zip(bank, names))
        shared = embed(left, endpoints, right_shared)
        independent = embed(left, endpoints, right_independent)
        if all(map(no_doubles, shared)) and all(map(no_doubles, independent)):
            return planted, chart, tries, shared, independent
    raise RuntimeError("Origin control generation reached its fixed proposal cap")


def scan(packets):
    content = []
    for width, packet in packets:
        content.append(str(width))
        for body in packet:
            content.append(" ".join(map(str, (len(body), *body))))
    process = subprocess.run([NATIVE], input="\n".join(content) + "\n",
                             capture_output=True, text=True, check=True, timeout=480)
    results = []
    for line in process.stdout.splitlines():
        windows, edges, compatible, nodes, cardinality, moves, strict, *details = map(int, line.split())
        assert len(details) == 4 * (cardinality + strict)
        witness = [details[i:i + 4] for i in range(0, 4 * cardinality, 4)]
        qualifying = [details[i:i + 4] for i in range(4 * cardinality, len(details), 4)]
        results.append({"windows": windows, "candidate_edges": edges, "compatible_pairs": compatible,
                        "nodes": nodes, "maximum": [cardinality, moves], "witness": witness,
                        "strict": qualifying})
    assert len(results) == len(packets)
    return results


def verify_witness(packet, width, assignment):
    assert len({i for i, _, _, _ in assignment}) == len(assignment)
    assert len({j for _, _, j, _ in assignment}) == len(assignment)
    rows = []
    arrows = []
    for i, s, j, t in assignment:
        assert (i, s) != (j, t) and min(s, t) >= OPENING
        left, right = packet[i][s:s + width], packet[j][t:t + width]
        assert len(left) == len(right) == width
        rows.append(left)
        arrows.extend(zip(left, right))
    assert len({x for x, _ in arrows}) == len(set(arrows)) == len({y for _, y in arrows})
    return len(set(rows)), sum(i != j for i, _, j, _ in assignment)


def grade(packet, width, report):
    _, moved = verify_witness(packet, width, report["witness"])
    assert report["maximum"] == [len(report["witness"]), moved]
    if report["strict"]:
        distinct, moved = verify_witness(packet, width, report["strict"])
        assert len(report["strict"]) == TRACKS and distinct >= 7 and moved >= 3


def main():
    began = perf_counter()
    cases = [make_case(case) for case in range(16)]
    scored = iter(scan([(WIDTH, packet) for data in cases for packet in data[-2:]]))
    controls = []
    for planted, chart, tries, shared, independent in cases:
        a, b = next(scored), next(scored)
        grade(shared, WIDTH, a)
        grade(independent, WIDTH, b)
        distinct, moved = verify_witness(shared, WIDTH, planted)
        assert distinct >= 7 and moved >= 3
        assert all(chart[x] == y for i, s, j, t in planted
                   for x, y in zip(shared[i][s:s + WIDTH], shared[j][t:t + WIDTH]))
        assert len(a["strict"]) == TRACKS and b["maximum"][0] < TRACKS
        controls.append({"planted": planted, "attempts": tries, "shared": a, "independent": b})
    bodies = eye_bodies()
    keep = retained_cells(atlas_rows())
    shuffled = [masked_shuffle(bodies, keep, case) for case in range(DRAWS)]
    eyes = [(20, bodies), (25, bodies)]
    first, second, *controls_null = scan(eyes + [(25, packet) for packet, _ in shuffled])
    grade(bodies, 20, first)
    grade(bodies, WIDTH, second)
    for report, (packet, attempts) in zip(controls_null, shuffled):
        grade(packet, WIDTH, report)
        report["attempts"] = attempts
    tail = upper_tail(second["maximum"][0], [report["maximum"][0] for report in controls_null])
    write_receipt("origin_map.json", {
        "qualification": controls, "eye": {20: first, 25: second},
        "masked_null": controls_null, "tail_25": tail,
        "exploratory_bar_met": bool(second["strict"]) and tail["p"] <= .05,
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
