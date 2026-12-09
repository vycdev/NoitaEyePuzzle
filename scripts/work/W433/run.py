"""Run W433's registered census, plants, domain screen and matched controls."""

import argparse
from collections import Counter
import csv
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter, process_time

import model
import replay
import tiny


ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W013")]
import corpus
from lag4_isomorph_precision import EulerSampler
from qualify import translated_move


P = 83
LEADING = 66
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
WIDTHS = (27, 29)
CELLS = tuple((trim, width) for trim in range(2) for width in WIDTHS)
SEED = 20261203433
PREFIX = 25
RESULTS = ROOT / "results/work/W433"
CARRIERS = (ROOT / "data/derived/messages.json", ROOT / "data/derived/trigrams.csv")


def utc():
    return subprocess.check_output(["date", "-u", "+%FT%TZ"], text=True).strip()


def save(name, value):
    (RESULTS / name).write_text(json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n",
                                encoding="utf-8")


def digest(packet):
    return hashlib.sha256(b"\xff".join(map(bytes, packet))).hexdigest()


def key(trim, width):
    return ("trimmed" if trim else "retained") + f"_{width}"


def carrier_rows():
    by_panel = {name: [] for name in corpus.NAMES}
    with CARRIERS[1].open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            rows = by_panel[record["message"]]
            assert int(record["index"]) == len(rows)
            raw = record["digits_base5"]
            assert len(raw) == 3 and set(raw) <= set("01234")
            rank = int(raw, 5)
            assert rank == int(record["value"])
            rows.append((rank, int(record["row_pair"]), record["type"], list(map(int, raw))))
    return by_panel


def check_wire(packet, require_full_inventory=False):
    assert tuple(map(len, packet)) == LENGTHS
    assert all(body[0] == LEADING for body in packet)
    assert all(s in range(P) for body in packet for s in body)
    assert all(a != b for body in packet for a, b in zip(body, body[1:]))
    if require_full_inventory:
        assert set().union(*map(set, packet)) == set(range(P))


def observation_edges(packet, trim):
    return [
        (panel, i, s, t)
        for panel, body in enumerate(packet)
        for i, (s, t) in enumerate(zip(body[trim:], body[trim + 1:]), trim)
    ]


def primary_events(edges, width):
    additions = model.interval_masks(P, width)
    active = {}
    histories = {}
    first = {}
    for edge in edges:
        _, _, s, t = edge
        d = (t - s) % P
        if d in first:
            continue
        row = active.get(d, model.universe(P))
        allowed = row & additions[s]
        history = histories.setdefault(d, {})
        history.setdefault(s, edge)
        active[d] = allowed
        if not allowed:
            first[d] = list(history.values())
    return first


def assess(packet, physical=None):
    results = {}
    known_domains = {}
    for trim in (0, 1):
        edges = observation_edges(packet, trim)
        support = model.supports(edges, P)
        counted = replay.counted_support(packet, trim, P)
        assert support == {d: set(counts) for d, counts in counted.items()}
        assert len(edges) == sum(sum(c.values()) for c in counted.values())
        for width in WIDTHS:
            domain = model.domains(support, P, width)
            direct = replay.direct_domains(counted, P, width)
            assert {d: set(model.values(row)) for d, row in domain.items()} == direct
            empty = [d for d, row in domain.items() if not row]
            projections = {}
            for subtract, name in enumerate(("u", "d_minus_u")):
                graph = model.project(domain, P, subtract)
                replay_graph = replay.projections(direct, P)[subtract]
                assert {d: set(model.values(row)) for d, row in graph.items()} == replay_graph
                match = model.maximum_matching(graph, P)
                replay.check_matching(replay_graph, match)
                assert len(match) == len(replay.independent_matching(replay_graph))
                proof = None
                if len(match) < len(graph):
                    proof = model.minimum_hall(graph, match)
                    proof["verified_subsets"] = replay.check_minimum_hall(replay_graph, proof)
                projections[name] = {"match_size": len(match), "hall": proof}
            record = {"edges": len(edges), "edge_types": sum(map(len, support.values())),
                      "occupied": len(support), "empty_d": empty, "projections": projections}
            if physical is not None:
                record["domain_rows"] = {d: sorted(row) for d, row in direct.items()}
                record["predecessor_support"] = {d: sorted(s) for d, s in support.items()}
                if empty:
                    primary = primary_events(edges, width)
                    assert sorted(primary) == empty
                    earliest = next(iter(primary))
                    record["empty_events"] = {}
                    for label, d in (("earliest", earliest), ("smallest_d", empty[0])):
                        reproduced_d, history = replay.first_empty_event(
                            packet, P, width, trim, d if label == "smallest_d" else None)
                        assert d == reproduced_d and primary[d] == history
                        record["empty_events"][label] = {
                            "d": d,
                            "history": [replay.physical_edge(physical, e, PANELS) for e in history],
                        }
                hall_support = {}
                for row in projections.values():
                    if row["hall"] is None:
                        continue
                    for d in row["hall"]["rows"]:
                        first_by_source = {}
                        for e in edges:
                            if (e[3] - e[2]) % P == d:
                                first_by_source.setdefault(e[2], e)
                        hall_support[d] = [replay.physical_edge(physical, e, PANELS)
                                           for e in first_by_source.values()]
                record["hall_support"] = hall_support
            results[key(trim, width)] = record
            known_domains[key(trim, width)] = domain
    return results, known_domains


def rank_score(rows):
    cells = tuple(rows[0])
    ranks = [
        {cell: sum(len(other[cell]["empty_d"]) <= len(packet[cell]["empty_d"]) for other in rows)
         for cell in cells}
        for packet in rows
    ]
    values = list(map(lambda row: min(row.values()), ranks))
    return {"ranks_eye": ranks[0], "adjusted_tail_numerator": sum(x <= values[0] for x in values),
            "denominator": len(rows)}


def histogram_control(packet, rng):
    result, attempts = [], []
    for body in packet:
        middle = body[PREFIX:-1]
        for count in range(1, 10_001):
            rng.shuffle(middle)
            candidate = body[:PREFIX] + middle + body[-1:]
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                result.append(candidate)
                attempts.append(count)
                break
        else:
            raise TimeoutError("histogram sampling cap")
    return result, attempts


def opening_depths(packet):
    depth_counts = []
    for x, y in combinations(packet, 2):
        depth = 0
        while depth < min(len(x), len(y)) and x[depth] == y[depth]:
            depth += 1
        depth_counts.append(depth)
    return depth_counts


def matched_controls(packet, eye, eye_domains):
    opening = opening_depths(packet)
    assert max(opening) < PREFIX
    histogram = []
    rng = random.Random(SEED + 1)
    for _ in range(39):
        control, attempts = histogram_control(packet, rng)
        check_wire(control, require_full_inventory=True)
        for original, draw in zip(packet, control):
            assert draw[:PREFIX] == original[:PREFIX] and draw[-1] == original[-1]
            assert Counter(draw) == Counter(original)
        assert opening_depths(control) == opening
        cells, _ = assess(control)
        histogram.append({"sha256": digest(control), "attempts": attempts, "cells": cells,
                          "different_cells": sum(a != b for x, y in zip(packet, control)
                                                 for a, b in zip(x, y))})
    ranks = rank_score([eye, *(entry["cells"] for entry in histogram)])
    euler = []
    rng = random.Random(SEED + 2)
    samplers = [EulerSampler(body[PREFIX - 1:]) for body in packet]
    for _ in range(8):
        control = [body[:PREFIX - 1] + sampler.draw(rng)
                   for body, sampler in zip(packet, samplers)]
        check_wire(control, require_full_inventory=True)
        for original, draw in zip(packet, control):
            assert draw[:PREFIX] == original[:PREFIX] and draw[-1] == original[-1]
            for trim in (0, 1):
                assert replay.counted_support([draw], trim, P) == (
                    replay.counted_support([original], trim, P))
        cells, control_domains = assess(control)
        assert control_domains == eye_domains
        indicators = ("edges", "edge_types", "occupied", "empty_d", "projections")
        assert all(cells[cell][field] == eye[cell][field] for cell in cells for field in indicators)
        euler.append({"sha256": digest(control),
                      "different_cells": sum(a != b for x, y in zip(packet, control)
                                             for a, b in zip(x, y))})
    assert any(row["different_cells"] for row in euler)
    return {"fixed_prefix": PREFIX, "opening_pair_depths": opening, "histogram_seed": SEED + 1,
            "histogram": histogram, "menu_rank": ranks, "euler_seed": SEED + 2, "euler": euler}


def physicalize(raw, template, row_lengths):
    rows = [[-1] * length for length in row_lengths]
    for glyph, tri in zip(raw, template):
        digits = (glyph // 25, glyph // 5 % 5, glyph % 5)
        for (r, c), digit in zip(tri["coordinates"], digits):
            assert rows[r][c] == -1
            rows[r][c] = digit
    assert all(0 <= d < 5 for row in rows for d in row)
    assert [tri["value"] for tri in corpus.triangles(rows)] == raw
    assert [tri["value"] for tri in replay.read_physical(rows)] == raw
    return rows


def plants(physical, messages):
    rng = random.Random(SEED)
    squares = {x * x % P for x in range(1, P)}
    nonlinear_pairs = [
        (q, n) for q, n in product(range(2, P), repeat=2)
        if q != n and q * n % P in squares and (q - 1) * (n - 1) % P in squares
    ]
    results = []
    for width in WIDTHS:
        for nonlinear, force_edges in product((False, True), repeat=2):
            for replicate in (1, 2):
                if nonlinear:
                    slopes = rng.choice(nonlinear_pairs)
                else:
                    slope = rng.randrange(2, P)
                    slopes = slope, slope
                while True:
                    shift = rng.randrange(P)
                    theta = [(shift + slopes[x not in squares] * x) % P for x in range(P)]
                    move = translated_move(theta, P)
                    first = move(LEADING, 0)
                    if not force_edges or (first != LEADING and move(first, width - 1) != first):
                        break
                assert (len({(theta[x] - shift) * pow(x, -1, P) % P for x in range(1, P)}) == 2
                        if nonlinear else
                        all(theta[x] == (shift + slopes[0] * x) % P for x in range(P)))

                packet, schedules = [], []
                for length in LENGTHS:
                    body, schedule = [LEADING], []
                    for i in range(length - 1):
                        s = body[-1]
                        if force_edges and i < 2:
                            b = (0, width - 1)[i]
                        else:
                            b = rng.choice([b for b in range(width) if move(s, b) != s])
                        t = move(s, b)
                        body.append(t)
                        schedule.append(b)
                    packet.append(body)
                    schedules.append(schedule)
                check_wire(packet)
                for name, body, panel in zip(corpus.NAMES, packet, physical):
                    assert len(panel) == len(body) + 1
                    physicalize([0, *body], panel, [len(row) for row in messages[name]["rows"]])
                inverse = replay.check_full_table(theta, packet, schedules, width, P)
                report, domains = assess(packet)
                for trim, tested_width in CELLS:
                    cell = key(trim, tested_width)
                    domain = domains[cell]
                    positive = tested_width >= width
                    status, completed, nodes = model.pack(domain, P)
                    projected = all(row["hall"] is None for row in report[cell]["projections"].values())
                    if positive:
                        replay.check_inverse(domain, inverse, P)
                        assert projected and status != "UNSAT"
                    if completed is not None:
                        replay.check_inverse(domain, completed, P)
                        alternate_theta = [completed.index(u) for u in range(P)]
                        rechosen = [[(s + completed[(t - s) % P]) % P
                                     for s, t in zip(body[trim:], body[trim + 1:])]
                                    for body in packet]
                        replay.check_full_table(alternate_theta, [b[trim:] for b in packet],
                                                rechosen, tested_width, P)
                    independent = None
                    if status == "UNSAT" and projected:
                        independent, _, _ = replay.packing_check(domain, P)
                        assert independent != "SAT"
                    if status == "SAT":
                        assert projected
                    report[cell].update({"exact_status": status, "exact_nodes": nodes,
                                         "completion": completed, "independent_unsat_check": independent,
                                         "supplied_completion_checked": positive})
                results.append({"width": width, "nonaffine": nonlinear, "force_edges": force_edges,
                                "replicate": replicate, "slopes": slopes, "shift": shift,
                                "theta": theta, "packet": packet, "schedules": schedules,
                                "sha256": digest(packet), "cells": report})
    return {"seed": SEED, "positive_cases": results, "eligible_nonlinear_pairs": len(nonlinear_pairs)}


def preflight():
    start, wall, cpu = utc(), perf_counter(), process_time()
    summary = tiny.census()
    save("tiny.json", {"fields": summary, "start": start, "end": utc(),
                      "seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu})
    for field in summary:
        print(field["p"], {name: row["counts_u_v_packing"] for name, row in field["menus"].items()})


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    preflight_path = RESULTS / "tiny.json"
    assert [field["p"] for field in json.loads(preflight_path.read_text())["fields"]] == [3, 5]
    csv_rows = carrier_rows()
    messages = replay.geometry(CARRIERS[0], corpus.NAMES)
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[row[0] for row in csv_rows[name][1:]] for name in corpus.NAMES]
    check_wire(packet, require_full_inventory=True)
    layout = plants(physical, messages)
    save("plants.json", layout)
    eye, domains = assess(packet, physical)
    controls = matched_controls(packet, eye, domains)
    closed = sum(any(p["hall"] is not None for p in row["projections"].values())
                 for row in eye.values())
    ranks = controls["menu_rank"]
    best_rank = min(ranks["ranks_eye"].values())
    passing_best = any(
        all(p["hall"] is None for p in eye[cell]["projections"].values()) and rank == best_rank
        for cell, rank in ranks["ranks_eye"].items()
    )
    verdict = "NOTHING" if closed == 4 else (
        "SIGNAL" if passing_best and ranks["adjusted_tail_numerator"] <= 2 else "UNCLEAR")
    save("eye.json", {"start": start, "end": utc(), "sha256": digest(packet),
                     "physical_pupils": sum(len(panel) * 3 for panel in physical),
                     "panel_order": PANELS, "cells": eye, "closed": closed, "verdict": verdict,
                     "seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu})
    save("controls.json", controls)
    print(verdict, [len(row["empty_d"]) for row in eye.values()], ranks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "main"))
    (preflight if parser.parse_args().stage == "preflight" else main)()
