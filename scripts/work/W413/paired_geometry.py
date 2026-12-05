"""Exhaust paired phase covers subject to chart-free circular geometry."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
from random import Random
from runpy import run_path
from time import perf_counter, process_time

CIRCLE = run_path(str(Path(__file__).with_name("circle.py")))
BULK, NOTE, RESULTS, WIDTHS = (CIRCLE[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (CIRCLE[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
compatible, collect_sets = (CIRCLE[key] for key in ("compatible", "collect_sets"))
combine_bits, prefix_bits = (CIRCLE[key] for key in ("combine_bits", "prefix_bits"))
ERASURES = run_path(str(Path(__file__).with_name("erasures.py")))
oriented_offsets, has_three = (ERASURES[key] for key in ("oriented_offsets", "has_three"))
from controls import NATIVE
from feasibility import SIZE, starts

CAP = 600
ROUTE_CAP = 20
NODE_CAP = 350_000


class Cap(Exception):
    pass


class Budget:
    def __init__(self, total_end):
        self.start = process_time()
        self.end = min(self.start + ROUTE_CAP, total_end)
        self.nodes = 0

    def tick(self):
        self.nodes += 1
        if self.nodes > NODE_CAP or process_time() >= self.end:
            raise Cap


def radial_cover(bits, width, budget):
    period = len(bits)
    banks = {edge: bits[edge[0]] | bits[edge[1]] for edge in combinations(range(period), 2)
             if bin(bits[edge[0]] | bits[edge[1]]).count("1") <= width}
    by_phase = [[edge for edge in banks if phase in edge] for phase in range(period)]

    @lru_cache(maxsize=None)
    def distance(edge, other):
        a, b = banks[edge], banks[other]
        union, shared = bin(a | b).count("1"), bin(a & b).count("1")
        return max(1, union - width), width - shared if shared else SIZE // 2

    def extend(edge, chosen):
        for other in chosen:
            low, high = distance(edge, other)
            if low > high:
                return False
        return all(compatible(distance(edge, a), distance(edge, b), distance(a, b), SIZE)
                   for a, b in combinations(chosen, 2))

    def search(free, chosen):
        budget.tick()
        if not free:
            return chosen
        choices = {p: [e for e in by_phase[p] if set(e) <= free and extend(e, chosen)] for p in free}
        first = min(free, key=lambda p: (len(choices[p]), p))
        for edge in choices[first]:
            witness = search(free.difference(edge), (*chosen, edge))
            if witness is not None:
                return witness
        return None

    return search(set(range(period)), ())


def literal_edge(a, b, width):
    permitted = oriented_offsets(SIZE, width, len(a & b), len(a | b))
    return permitted & ~1


def verify(bank_sets, width, witness):
    assert sorted(p for pair in witness for p in pair) == list(range(len(bank_sets)))
    banks = [bank_sets[a] | bank_sets[b] for a, b in witness]
    if any(len(bank) > width for bank in banks):
        return False
    edges = {(a, b): literal_edge(banks[a], banks[b], width) for a, b in combinations(range(len(banks)), 2)}
    return all(edges.values()) and all(has_three((edges[a, b], edges[a, c], edges[b, c]), SIZE)
                                       for a, b, c in combinations(range(len(banks)), 3))


def oriented_cover(sets, width, budget):
    period = len(sets)
    groups = {(a, b): sets[a] | sets[b] for a, b in combinations(range(period), 2) if len(sets[a] | sets[b]) <= width}

    @lru_cache(maxsize=None)
    def offsets(pair, neighbor):
        return literal_edge(groups[pair], groups[neighbor], width)

    def visit(free, chosen):
        budget.tick()
        if not free:
            return chosen
        first = free[0]
        for j in range(1, len(free)):
            edge = (first, free[j])
            if edge not in groups:
                continue
            compatible_offsets = [offsets(a, edge) for a in chosen]
            if not all(compatible_offsets):
                continue
            if any(not has_three((offsets(a, b), compatible_offsets[i], compatible_offsets[k]), SIZE)
                   for (i, a), (k, b) in combinations(enumerate(chosen), 2)):
                continue
            hit = visit(free[1:j] + free[j + 1:], (*chosen, edge))
            if hit is not None:
                return hit
        return None

    return visit(tuple(range(period)), ())


def decide(bits, sets, width, end):
    assert bits == [sum(1 << x for x in col) for col in sets]
    records = []
    for route, data in ((radial_cover, bits), (oriented_cover, sets)):
        budget = Budget(end)
        try:
            witness = route(data, width, budget)
        except Cap:
            records.append({"status": "cap", "nodes": budget.nodes, "cpu_seconds": process_time() - budget.start})
            continue
        row = {"status": "survives" if witness else "excluded", "nodes": budget.nodes,
               "cpu_seconds": process_time() - budget.start}
        records.append(row)
        if witness:
            assert verify(sets, width, witness)
            row["pairing"] = witness
    states = {d["status"] for d in records}
    assert not {"survives", "excluded"} <= states
    return {"status": "survives" if "survives" in states else "cap" if "cap" in states else "excluded",
            "routes": records}


def all_matchings(free):
    if not free:
        yield ()
        return
    for i, other in enumerate(free[1:], 1):
        for sub in all_matchings(free[1:i] + free[i + 1:]):
            yield ((free[0], other), *sub)


def tiny(end):
    rng = Random("W413|paired-geometry|tiny")
    tally = Counter()
    for period in (4, 6, 8):
        schedules = list(all_matchings(tuple(range(period))))
        for i in range(36):
            width = 8
            rows = [set() for _ in range(period)]
            if i % 2:
                for a, b in rng.choice(schedules):
                    shift = rng.randrange(SIZE)
                    support = [(shift + j) % SIZE for j in range(width)]
                    rows[a] = set(rng.sample(support, rng.randrange(3, width + 1)))
                    rows[b] = set(rng.sample(support, rng.randrange(3, width + 1)))
            else:
                rows = [set(rng.sample(range(21), rng.randrange(3, width + 1))) for _ in range(period)]
            expected = any(verify(rows, width, pairs) for pairs in schedules)
            result = decide([sum(1 << x for x in row) for row in rows], rows, width, end)
            assert all(route["status"] == ("survives" if expected else "excluded") for route in result["routes"])
            tally[result["status"]] += 1
    bank_a, bank_b = set(range(28)), set(range(18, 46))
    bank_c = set(range(10)) | set(range(36, 54))
    rows = [bank_a, bank_a, bank_b, bank_b, bank_c, bank_c]
    assert all(len(bank) == 28 for bank in rows)
    assert all(len(a & b) == 10 for a, b in combinations((bank_a, bank_b, bank_c), 2))
    assert all(len(rows[a] | rows[b]) <= 28 for a, b in ((0, 1), (2, 3), (4, 5)))
    witness = decide([sum(1 << x for x in row) for row in rows], rows, 28, end)
    assert witness["status"] == "excluded"
    tally["saturated_triangle"] = 1
    return tally


def controls_audit(cases, end):
    records, summary = [], {}
    for case in cases:
        assert case["status"] == "complete"
        width = NATIVE[case["language"]]
        phases = starts(case["true_mask"], 6)
        for arm, wire in case["wires"].items():
            bitsets = combine_bits(prefix_bits(wire[:6]), phases)
            observed = collect_sets(wire[:6], phases)
            checked = decide(bitsets, observed, width, end)
            records.append(dict(language=case["language"], index=case["index"], arm=arm, width=width, **checked))
            summary.setdefault(arm, Counter())[checked["status"]] += 1
    qualified = summary["paired"]["survives"] >= 6 and summary["dual"]["survives"] == 8
    return {"cases": records, "summary": summary, "qualified": qualified}


def eye_audit(upstream, end):
    assert upstream["qualified"]
    first, second, _ = carriers()
    bits = prefix_bits(first[:6])
    scopes = []
    for item in upstream["eyes"]["6"]["records"]:
        m = item["mask"]
        b = item["queries"]["28"]["decision"]
        if b == "excluded":
            scopes.append({"mask": m, "status": "capacity_exclusion"})
            continue
        if b == "cap":
            scopes.append({"mask": m, "status": "cap"})
            continue
        origins = starts(m, 6)
        recalc = [17 * int(bit) for bit in f"0{m:08b}"[:6]]
        row = decide(combine_bits(bits, origins), collect_sets(second[:6], recalc), 28, end)
        scopes.append(dict(mask=m, **row))
    assert len(scopes) == 32
    return scopes


def main():
    before, initial_cpu = perf_counter(), process_time()
    end = initial_cpu + CAP
    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    fixed = NOTE.read_text().split("### Follow-up H", 1)[1].split("\n## ", 1)[0].strip()
    upstream = RESULTS / "capacity.json"
    save(RESULTS / "paired_geometry_freeze.json", {"utc": now(), "protocol": "### Follow-up H" + fixed,
         "script_sha256": digest(Path(__file__)), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "capacity_sha256": digest(upstream),
         "cpu_cap": CAP, "per_route_cap": ROUTE_CAP, "node_cap": NODE_CAP})
    oracle = tiny(end)
    controls = controls_audit(json.loads(path.read_text()), end)
    results = eye_audit(json.loads(upstream.read_text()), end)
    summary = Counter(row["status"] for row in results)
    save(RESULTS / "paired_geometry.json", {"eyes": results, "eye_counts": summary, "controls": controls,
         "tiny": oracle, "wall_seconds": perf_counter() - before, "cpu_seconds": process_time() - initial_cpu})
    print({"eyes": summary, "controls": controls["summary"], "qualified": controls["qualified"]}, flush=True)


if __name__ == "__main__":
    main()
