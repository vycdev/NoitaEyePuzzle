"""Classify and test the remaining fifteen-edge templates on a four-by-five split."""

from collections import Counter
from itertools import combinations, permutations
import random

from boundary import choose_slab
from capacity import anchor_rows, explicit_motif, mask_motif, neighborhoods
from replay16 import composition_controls
from run import DOMAIN_SIZES, complete_edges, load_maps, planted, save, solve, utc, verify_witness


def new_motif(shore):
    another_row = outside_column = False
    for a, b in combinations(range(len(shore)), 2):
        for common in combinations(sorted(shore[a] & shore[b]), 4):
            common = set(common)
            for extra, row in enumerate(shore):
                if extra in (a, b) or len(common & row) != 3:
                    continue
                missed = common - row
                outside_column |= bool((row & (shore[a] | shore[b])) - common)
                another_row |= any(missed <= neighbor and len(neighbor & common) >= 2
                                   for i, neighbor in enumerate(shore) if i not in (a, b, extra))
    return another_row, outside_column


def explicit_edges(groups):
    extra_row = extra_column = False
    for shore in groups:
        columns = sorted(set().union(*shore))
        edges = {(a, b) for a, neighbors in enumerate(shore) for b in neighbors}
        for a, b in combinations(range(len(shore)), 2):
            for common in combinations(columns, 4):
                if not all((a, col) in edges and (b, col) in edges for col in common):
                    continue
                for c in range(len(shore)):
                    if c in (a, b):
                        continue
                    for missed in common:
                        if not all((c, col) in edges for col in common if col != missed):
                            continue
                        extra_row |= any(
                            (d, missed) in edges and any((d, col) in edges for col in common if col != missed)
                            for d in range(len(shore)) if d not in (a, b, c)
                        )
                        extra_column |= any(
                            (c, e) in edges and ((a, e) in edges or (b, e) in edges)
                            for e in columns if e not in common
                        )
    return extra_row, extra_column


def classify():
    all_edges = complete_edges(4, 5)
    counts, candidates = Counter(), set()
    for missing in combinations(all_edges, 5):
        groups = neighborhoods(4, 5, set(all_edges) - set(missing))
        motif = explicit_motif(groups)
        assert mask_motif(groups) == motif
        if motif == "candidate":
            observed = tuple(any(part[i] for part in map(new_motif, groups)) for i in range(2))
            assert observed == explicit_edges(groups)
            if observed[0]:
                motif = "K2,4 with degrees three and two meeting the missed column"
            elif observed[1]:
                motif = "K2,4 with degree three and another two-edge column"
            else:
                candidates.add(missing)
        counts[motif] += 1
    assert sum(counts.values()) == 15504
    templates = []
    while candidates:
        missing = min(candidates)
        orbit = {
            tuple(sorted((p[a], q[b - 4]) for a, b in missing))
            for p in permutations(range(4)) for q in permutations(range(4, 9))
        }
        assert orbit <= candidates
        candidates -= orbit
        edges, shared = anchor_rows(4, 5, missing)
        shore = neighborhoods(4, 5, edges)[0]
        squares = sum(len(common) * (len(common) - 1) // 2
                      for a, b in combinations(shore, 2) for common in (a & b,))
        templates.append({"edges": edges, "common_columns": shared, "squares": squares,
                          "orbit_size": len(orbit)})
    templates.sort(key=lambda t: (-t["common_columns"], t["squares"], t["edges"]))
    return counts, templates


def planted_template(template, seed):
    edges = tuple(map(tuple, template["edges"]))
    maps, witness = planted(83, 4, 5, edges, DOMAIN_SIZES[:15], seed)
    rng = random.Random(seed ^ 217)
    for _ in range(3):
        decoy = tuple(sorted(zip(rng.sample(range(83), 27), rng.sample(range(83), 27))))
        i = rng.randrange(len(maps) + 1)
        maps.insert(i, decoy)
        witness["pairs"].insert(i, (-1, -1))
    verify_witness(83, 4, 5, edges, maps, witness)
    return edges, maps, witness


def control(template, seed):
    edges, maps, witness = planted_template(template, seed)
    assigned = choose_slab(4, 5, edges, witness["pairs"])
    result = solve(83, 4, 5, edges, maps, 15, assigned)
    assert result["status"] == "SAT"
    return {"seed": seed, "result": result}


def main():
    products = composition_controls(extra=3)
    counts, templates = classify()
    save("lower15_wide_topologies", {"classes": counts, "templates": templates, "composition": products})
    controls = [control(t, 106501 + i) for i, t in enumerate(templates)]
    save("lower15_wide_controls", {"finished": utc(), "plants": controls})
    maps, hashes = load_maps()
    results = []
    used_cpu = 0.0
    for template in templates:
        cap = min(120, 600 - used_cpu)
        if cap <= 0:
            break
        started = utc()
        result = solve(83, 4, 5, template["edges"], maps, cap)
        used_cpu += result["cpu_s"]
        result.update({"template": template, "started": started, "finished": utc()})
        results.append(result)
        save("lower15_wide_eye", {"inputs": hashes, "tested": results, "total_native_cpu_s": used_cpu})
        if result["status"] == "SAT":
            break
    if not results:
        save("lower15_wide_eye", {"inputs": hashes, "tested": [], "total_native_cpu_s": 0.0})


if __name__ == "__main__":
    main()
