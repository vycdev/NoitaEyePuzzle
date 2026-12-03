"""Recheck the three exact block repairs with the stronger affine invariants."""

import itertools
import json
import math
import sys
import time
from collections import Counter, defaultdict

import blocks
import replay
from affine_collisions import audit_sample, connected_equations, fast_collision
from affine_cycles import audit_group, cell_constraints, primitive_logs, word_tables
from localize import ORDER, RECEIPTS
from run import assess, w005


LIMIT_SECONDS = 90


def remove_positions(rows, selected):
    drop = set(map(tuple, selected))
    return tuple(tuple(dict.fromkeys(pair for t, pair in enumerate(row) if (i, t) not in drop))
                 for i, row in enumerate(rows))


def joint_inputs(packet):
    a8, a10, a14, _ = map(dict, packet)
    return {x for x, y in a8.items() if y in a14 and a10.get(x) == a14[y]}


def logarithmic_law(vector, constraints):
    return all((mask >> (sum(a * e for a, e in zip(vector, coefficients)) % 40)) & 1
               for coefficients, mask in constraints)


def multiplicative_law(constraints, powers):
    audit = []
    for coefficients, mask in constraints:
        allowed = {n for i, n in enumerate(powers) if (mask >> i) & 1}
        columns = tuple({n: pow(n, e, 41) for n in powers} for e in coefficients)
        audit.append((columns, allowed))
    return lambda v: all(math.prod(col[n] for col, n in zip(columns, v)) % 41 in allowed
                         for columns, allowed in audit)


def test_cell(components, constraints, powers, end):
    tried = set()
    collision_example = None
    along_field = multiplicative_law(constraints, powers)
    for a, c, d in itertools.product(range(40), repeat=3):
        if time.perf_counter() >= end:
            return {"status": "unknown", "quotient_candidates_checked": len(tried)}
        exponents = a, (a + c) % 40, c, d
        if not logarithmic_law(exponents, constraints):
            continue
        slopes = tuple(powers[e] for e in exponents)
        tried.add(slopes)
        collision = fast_collision(components, slopes)
        if collision is None:
            assert along_field(slopes)
            audit_sample(components, slopes, None)
            return {"status": "retained", "quotient_candidates_checked": len(tried)}
        if collision_example is None:
            audit_sample(components, slopes, collision)
            collision_example = collision[1]

    n_replayed = 0
    for a, c, d in itertools.product(range(40, 0, -1), repeat=3):
        if time.perf_counter() >= end:
            return {"status": "unknown", "quotient_candidates_checked": len(tried)}
        slopes = a, a * c % 41, c, d
        if along_field(slopes):
            assert slopes in tried
            n_replayed += 1
    assert n_replayed == len(tried)
    return {"status": "rejected", "quotient_candidates_checked": len(tried),
            "first_replayed_collision": collision_example}


def repair_screen(packet, catalog, powers):
    started = time.perf_counter()
    end = started + LIMIT_SECONDS
    cells, _, _ = assess(ORDER, packet)
    windows = joint_inputs(packet)
    assert min(len(windows - {z}) for z, _ in cells) >= 3
    tables = tuple(word_tables(packet))
    assert len(tables) == 3200
    variants = []
    slope_cache = {}
    outcomes = {}
    for (zero, mode), (_, count) in cells.items():
        if not count:
            continue
        components = connected_equations(ORDER, packet, zero, mode)
        constraints = cell_constraints(catalog, tables, zero, mode, slope_cache)
        signature = components, constraints
        if signature not in outcomes:
            outcomes[signature] = test_cell(components, constraints, powers, end)
        variants.append({"zero": zero, "mode": mode, **outcomes[signature]})
    return {"block_cells": len(variants), "cells": variants,
            "counts": dict(Counter(item["status"] for item in variants)),
            "distinct_overlap_inputs": len(windows), "words": len(tables),
            "runtime_seconds": time.perf_counter() - started}


def positive_replays(plants, removals, catalog, powers, logs):
    for index, plant in enumerate(plants):
        rows = tuple(tuple(map(tuple, row)) for row in plant["rows"])
        packet = remove_positions(rows, removals[index % len(removals)])
        zero, mode = plant["zero"], tuple(plant["mode"])
        assert len(joint_inputs(packet) - {zero}) >= 3
        a, c, d = (math.prod(n for n, _ in factors) % 41 for factors in plant["factors"])
        slopes = a, a * c % 41, c, d
        tables = tuple(word_tables(packet))
        constraints = cell_constraints(catalog, tables, zero, mode, {})
        assert logarithmic_law(tuple(logs[n] for n in slopes), constraints)
        assert multiplicative_law(constraints, powers)(slopes)
        cells, _, _ = assess(ORDER, packet)
        assert cells[zero, mode][0] == "pass"
        geometry = connected_equations(ORDER, packet, zero, mode)
        audit_sample(geometry, slopes, fast_collision(geometry, slopes))
        assert fast_collision(geometry, slopes) is None


def word_exponents(word):
    a, b, c, d = (word.count(i) - word.count(-i) for i in range(1, 5))
    return a + b, c + b, d


def direct_step(rows, start, word):
    x = start
    for step in word:
        j = abs(step) - 1
        index, dest = (0, 1) if step > 0 else (1, 0)
        nexts = {pair[dest] for pair in rows[j] if pair[index] == x}
        if not nexts:
            return None
        x, = nexts
    return x


def mode_bit(word, mode):
    return sum(mode[abs(i) - 1] for i in word) % 2


def independent_certificate(packet, zero, mode):
    classes = blocks.components(blocks.graph(ORDER, packet), zero, mode)
    alternatives = defaultdict(list)
    generators = tuple(i for i in (-4, -3, -2, -1, 1, 2, 3, 4) if packet[abs(i) - 1])
    tables = {i: dict(packet[i - 1]) for i in range(1, 5)}
    tables.update({-i: {b: a for a, b in packet[i - 1]} for i in range(1, 5)})
    for length in range(1, 5):
        for word in itertools.product(generators, repeat=length):
            if any(a == -b for a, b in zip(word, word[1:])):
                continue
            signature = word_exponents(word), mode_bit(word, mode)
            image = {}
            for start in tables[word[0]]:
                x = start
                for step in word:
                    x = tables[step].get(x)
                    if x is None:
                        break
                else:
                    image[start] = x
            if len(image) >= 2:
                alternatives[signature].append((word, image))
    for words in alternatives.values():
        for (u, a), (v, b) in itertools.combinations(words, 2):
            common = a.keys() & b.keys()
            if len(common) < 2:
                continue
            for classes_pair in classes:
                for block in classes_pair:
                    shared = sorted(common.intersection(block))
                    same = next((x for x in shared if a[x] == b[x]), None)
                    distinct = next((x for x in shared if a[x] != b[x]), None)
                    if same is not None and distinct is not None:
                        return {
                            "words": (u, v), "agreement": (same, a[same]),
                            "disagreement": (distinct, a[distinct], b[distinct]),
                        }
    return None


def check_certificate(raw_rows, packet, zero, mode, evidence):
    u, v = evidence["words"]
    x, y = evidence["agreement"]
    w, a, b = evidence["disagreement"]
    assert word_exponents(u) == word_exponents(v)
    assert mode_bit(u, mode) == mode_bit(v, mode)
    assert all(x != zero for x in (x, y, w, a, b)) and a != b
    assert direct_step(raw_rows, x, u) == direct_step(raw_rows, x, v) == y
    assert (direct_step(raw_rows, w, u), direct_step(raw_rows, w, v)) == (a, b)

    pending = [(x, 0)]
    seen = set()
    while pending:
        label, parity = pending.pop()
        if label == w:
            assert parity == 0
            return
        if label in seen:
            continue
        seen.add(label)
        for bit, arrow in zip(mode, packet):
            for src, dst in arrow:
                if label == src:
                    pending.append((dst, parity ^ bit))
                if label == dst:
                    pending.append((src, parity ^ bit))
    raise AssertionError("Certificate inputs have no forced relative color")


def raw_omission(rows, skip):
    drop = set(map(tuple, skip))
    return tuple(tuple(pair for t, pair in enumerate(row) if (i, t) not in drop)
                 for i, row in enumerate(rows))


def algebraic_replay(rows, plants, removals):
    started = time.perf_counter()
    for i, plant in enumerate(plants):
        raw = tuple(tuple(map(tuple, row)) for row in plant["rows"])
        packet = remove_positions(raw, removals[i % len(removals)])
        assert independent_certificate(packet, plant["zero"], tuple(plant["mode"])) is None
        assert independent_certificate(packet[:3] + ((),), plant["zero"],
                                       tuple(plant["mode"][:3]) + (0,)) is None
    repairs = []
    for skip in removals:
        packet = remove_positions(rows, skip)
        source = raw_omission(rows, skip)
        cells, _, _ = assess(ORDER, packet)
        entries = []
        for (zero, mode), (_, count) in cells.items():
            if count:
                evidence = independent_certificate(packet, zero, mode)
                if evidence:
                    check_certificate(source, packet, zero, mode, evidence)
                entries.append({"zero": zero, "mode": mode, "certificate": evidence})
        repairs.append({"omitted": skip, "cells": entries,
                        "certified": sum(bool(item["certificate"]) for item in entries)})
    triple_source = rows[:3] + ((),)
    triple = tuple(tuple(dict.fromkeys(row)) for row in triple_source)
    cells, _, _ = assess(ORDER, triple[:3])
    triple_entries = []
    assert len(joint_inputs(triple)) >= 4
    for (zero, bits), (_, count) in cells.items():
        if count:
            mode = bits + (0,)
            evidence = independent_certificate(triple, zero, mode)
            if evidence:
                check_certificate(triple_source, triple, zero, mode, evidence)
            triple_entries.append({"zero": zero, "mode": bits, "certificate": evidence})
    triple_certified = sum(bool(item["certificate"]) for item in triple_entries)
    output = {"repairs": repairs, "triple_8_10_14": triple_entries, "triple_certified": triple_certified,
              "positive_packets": len(plants),
              "seconds": time.perf_counter() - started}
    print(json.dumps({"certified": [r["certified"] for r in repairs], "triple": triple_certified,
                      "seconds": output["seconds"]}))
    (RECEIPTS / "affine_repair_certificates.json").write_text(json.dumps(output, indent=2) + "\n")


def main():
    began = time.perf_counter()
    primary = json.loads((RECEIPTS / "block_invariant.json").read_text())
    local = json.loads((RECEIPTS / "localize.json").read_text())
    overlap = json.loads((RECEIPTS / "panel_overlap.json").read_text())
    _, rows, _ = replay.extract(primary["input"]["chart_in_rank_order"])
    removals = [item["cells"] for item in local["repairs"]["position_repairs"]]
    assert len(removals) == 3
    if sys.argv[1:] == ["--certify"]:
        algebraic_replay(rows, overlap["plants"], removals)
        return
    keys, images, _ = w005.census()
    catalog, _ = audit_group(keys, images)
    _, logs, powers = primitive_logs(41)
    positive_replays(overlap["plants"], removals, catalog, powers, logs)
    repaired = []
    for skip in removals:
        assessment = repair_screen(remove_positions(rows, skip), catalog, powers)
        repaired.append({"omitted": skip, **assessment})
        print(json.dumps({"omitted": skip, "counts": assessment["counts"],
                          "seconds": assessment["runtime_seconds"]}), flush=True)
    output = {"known_planted_controls": len(overlap["plants"]), "repairs": repaired,
              "cap_seconds_per_repair": LIMIT_SECONDS, "seconds": time.perf_counter() - began}
    (RECEIPTS / "affine_repairs.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
