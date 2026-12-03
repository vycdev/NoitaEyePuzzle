"""Lower-bound registration errors using disjoint exact collision proofs."""

import random
import time
from collections import Counter, defaultdict
from functools import lru_cache

from periodic_copies import atlas_scopes, difference, phase
from phase_cycles import PHASE_COLUMNS, edge_equation, pair_offsets, project
from routes import N
from screen import ATLAS, NOTE, RESULTS, SEED, pin, read_atlas, read_eyes, write_json
from subset_census import collision_of


def endpoints(pairs):
    return {(panel, i) for a, ia, b, ib in pairs for panel, i in ((a, ia), (b, ib))}


def fixed_chart_bound(raw, pairs):
    buckets = defaultdict(list)
    for pair in pairs:
        buckets[phase(pair)].append(difference(raw, pair))
    count_method = sum(len(deltas) - max(Counter(deltas).values()) for deltas in buckets.values())
    independent = sum(
        min(sum(delta != value for delta in deltas) for value in range(N))
        for deltas in buckets.values()
    )
    assert count_method == independent
    return count_method


def packing(raw, pairs, order_count, deadline):
    offsets = pair_offsets(pairs, free_drift=True)
    glyph_base = PHASE_COLUMNS + len(offsets)
    equations = {
        pair: edge_equation(raw, pair, offsets, glyph_base, phases=True)
        for pair in pairs
    }

    @lru_cache(maxsize=8192)
    def oracle(scope):
        return collision_of((equations[pair] for pair in sorted(scope)), glyph_base)

    @lru_cache(maxsize=256)
    def replay(scope):
        result = project(raw, scope, free_drift=True)
        assert bool(result["certificate"]) == oracle(scope)
        return result["certificate"]

    details = {}
    for apart in ("pair", "endpoint"):
        sizes = []
        best, best_run = [], 0
        complete = True
        for run in range(order_count):
            remaining = set(pairs)
            used_pairs, used_endpoints = set(), set()
            proofs = []
            while remaining:
                if time.perf_counter() > deadline:
                    complete = False
                    break
                initial = replay(frozenset(remaining))
                if initial is None:
                    break
                support = {tuple(term["pair"]) for term in initial["terms"]}
                priority = sorted(support, reverse=run == 1)
                if run >= 2:
                    random.Random(SEED + 3000 + 100 * run + len(proofs)).shuffle(priority)
                for pair in priority:
                    reduced = frozenset(support - {pair})
                    if oracle(reduced):
                        support.remove(pair)
                reduced_proof = replay(frozenset(support))
                assert {tuple(term["pair"]) for term in reduced_proof["terms"]} == support
                assert all(not oracle(frozenset(support - {pair})) for pair in support)
                points = endpoints(support)
                assert not (support & used_pairs)
                if apart == "endpoint":
                    assert not (points & used_endpoints)
                used_pairs.update(support)
                used_endpoints.update(points)
                proofs.append(reduced_proof)
                if apart == "pair":
                    remaining.difference_update(support)
                else:
                    remaining = {pair for pair in remaining if not (endpoints([pair]) & points)}
            sizes.append(len(proofs))
            if len(proofs) > len(best):
                best, best_run = proofs, run
            if not complete:
                break
        details[apart] = {"sizes": sizes, "best_run": best_run, "proofs": best, "complete": complete}
    return details


def planted_packets(deadline):
    for k in range(1, 9):
        a, b = "E1", "W1"
        masks = {a: [0] * 16, b: [0] * 16}
        out = {panel: [124 - m] + [(n + 9 * m) % N for n in range(32)]
               for m, panel in enumerate((a, b))}
        pairs = set()
        truth = set()
        for i in range(k):
            u, v = 3 * i, 3 * i + 1
            out[a][i + 1], out[b][i + 1] = u, v
            out[a][i + 17], out[b][i + 17] = v, u
            masks[b][i] = (v - u) % N
            truth.add((a, i, b, i))
            pairs.update(((a, i, b, i), (a, i + 16, b, i + 16)))
        decoded = {panel: [(symbol - masks[panel][i % 16]) % N for i, symbol in enumerate(row[1:])]
                   for panel, row in out.items()}
        assert all(
            [row[0]] + [(rank + masks[panel][i % 16]) % N for i, rank in enumerate(decoded[panel])] == row
            for panel, row in out.items()
        )
        assert {pair for pair in pairs if decoded[a][pair[1]] == decoded[b][pair[3]]} == truth
        assert not project(out, truth, free_drift=True)["forced_pair_count"]
        details = packing(out, pairs, 16, deadline)
        assert all(item["complete"] and item["sizes"] == [k] * 16 for item in details.values())
        assert fixed_chart_bound(out, pairs) == k
    return 8


def main():
    start = time.perf_counter()
    deadline = start + 900
    assert "## Follow-up 6 as fixed before running" in NOTE.read_text(encoding="utf-8")
    controls = planted_packets(deadline)
    eyes = read_eyes()
    atlas = atlas_scopes(read_atlas())
    results = {}
    for scope in ("P01–P05", "P06–P18", "all"):
        pairs = atlas[scope]
        result = packing(eyes, pairs, 16, deadline)
        limit = fixed_chart_bound(eyes, pairs)
        results[scope] = {"distinct_pairs": len(pairs), "chart_bound": limit, "packs": result}
        print(scope, len(pairs), limit, {key: val["sizes"] for key, val in result.items()}, flush=True)
    receipt = {
        "command": "python3 -B scripts/work/W182/disjoint_certificates.py",
        "input": pin(ATLAS), "controls": controls, "results": results,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "disjoint_certificates.json", receipt)
    print(f"{receipt['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
