"""Search the two edge-deletion orbits of the capped sixteen-edge topology."""

from itertools import combinations, permutations
import random

from boundary import choose_slab
from capacity import neighborhoods
from run import (DOMAIN_SIZES, closure, complete_edges, load_maps, planted, save, solve, utc,
                 verify_witness)


PARENT_MISSING = ((0, 4), (1, 5), (2, 6), (3, 7))


def proper_templates():
    edges = set(complete_edges(4, 5)) - set(PARENT_MISSING)
    automorphisms = []
    for p in permutations(range(4)):
        for q in permutations(range(4, 9)):
            if {(p[a], q[b - 4]) for a, b in PARENT_MISSING} == set(PARENT_MISSING):
                automorphisms.append((p, q))
    assert len(automorphisms) == 24
    result = []
    for target in ((0, 8), (0, 5)):
        a, b = target
        orbit = {(p[a], q[b - 4]) for p, q in automorphisms}
        assert orbit == ({(a, b) for a, b in edges if b == 8} if target[1] == 8 else
                         {(a, b) for a, b in edges if b != 8})
        result.append((tuple(sorted(edges - {target})), target, len(orbit)))
    assert sum(row[2] for row in result) == len(edges) == 16
    return result


def transpose(edges):
    inverted = [(b - 4, a + 5) for a, b in edges]
    adj = neighborhoods(5, 4, inverted)[0]
    a, b = max(combinations(range(5), 2), key=lambda ab: (
        len(adj[ab[0]] & adj[ab[1]]), adj[ab[0]] == adj[ab[1]],
        len(adj[ab[0]]) + len(adj[ab[1]])))
    rows = (a, b) + tuple(i for i in range(5) if i not in (a, b))
    rename = {old: new for new, old in enumerate(rows)}
    axis = {a: a + 5 for a in range(4)}
    axis.update({b: rename[b - 4] for b in range(4, 9)})
    transposed = tuple(sorted(tuple(sorted((axis[a], axis[b]))) for a, b in edges))
    return transposed, axis


def mirrored_witness(maps, original, axis, destination):
    charts = [None] * 9
    for old, new in axis.items():
        charts[new] = original["charts"][old]
    palette = {value: i for i, value in enumerate(charts[0])}
    charts = [[palette[value] for value in chart] for chart in charts]
    pairs = [(-1, -1) if tuple(pair) == (-1, -1) else tuple(axis[v] for v in pair)
             for pair in original["pairs"]]
    result = {"charts": charts, "pairs": pairs}
    verify_witness(83, 5, 4, destination, maps, result)
    return result


def control(edges, mirror, axis, seed):
    maps, witness = planted(83, 4, 5, edges, DOMAIN_SIZES[:15], seed)
    noise = random.Random(seed ^ 217)
    for _ in range(3):
        choice = noise.randrange(len(maps) + 1)
        decoy = tuple(sorted(zip(noise.sample(range(83), 27), noise.sample(range(83), 27))))
        maps.insert(choice, decoy)
        witness["pairs"].insert(choice, (-1, -1))
    original = verify_witness(83, 4, 5, edges, maps, witness)
    supply = mirrored_witness(maps, witness, axis, mirror)
    anchor = choose_slab(5, 4, mirror, supply["pairs"])
    trial = solve(83, 5, 4, mirror, maps, 10, anchor)
    assert trial["status"] == "SAT"
    return {"seed": seed, "original_replay": original, "transposed": trial}


def augment(maps, mirror, witness):
    parts = set(complete_edges(5, 4))
    missing = parts - set(mirror)
    options = []
    for edge in sorted(missing):
        other = missing - {edge}
        if len({a for a, _ in other}) == len({b for _, b in other}) == 4:
            options.append(edge)
    placement = [tuple(pair) for pair in witness["pairs"]]
    unused = [i for i, pair in enumerate(placement) if pair == (-1, -1)]
    count, closed, caps = 0, 0, 0
    sample = None
    for a, b in options:
        edges = tuple(sorted(mirror + ((a, b),)))
        for i in unused:
            for pair in ((a, b), (b, a)):
                count += 1
                trial = placement.copy()
                trial[i] = pair
                currently = [(maps[j], p) for j, p in enumerate(trial) if p != (-1, -1)]
                _, path = closure(83, 9, [row[0] for row in currently], [row[1] for row in currently])
                if path:
                    sample = {"added_map": i, "pair": pair, "path": path}
                    continue
                closed += 1
                choices = {tuple(sorted(p)): 2 * j + int(p[0] > p[1])
                           for j, p in enumerate(trial) if p != (-1, -1)}
                cert = solve(83, 5, 4, edges, maps, 5, [choices[edge] for edge in edges])
                if cert["status"] == "SAT":
                    return {"candidates": options, "trials": count, "collision_free": closed, "witness": cert}
                caps += cert["status"] == "UNKNOWN"
    return {"candidates": options, "trials": count, "collision_free": closed,
            "coloring_caps": caps, "example_collision": sample}


def main():
    menu = []
    for i, (edges, removed, orbit) in enumerate(proper_templates()):
        mirror, axis = transpose(edges)
        control_result = control(edges, mirror, axis, 106601 + i)
        menu.append((mirror, {"removed": removed, "orbit_size": orbit, "axis": axis,
                              "plant": control_result, "topology": mirror}))
    save("proper16_controls", {"cases": [row[1] for row in menu], "finished": utc()})
    maps, hashes = load_maps()
    results = []
    for mirror, item in menu:
        started = utc()
        result = solve(83, 5, 4, mirror, maps, 150)
        if result["status"] == "SAT":
            result["augment"] = augment(maps, mirror, result["witness"])
        results.append({"removed": item["removed"], "orbit_size": item["orbit_size"],
                        "transposed_edges": mirror, "started": started, "finished": utc(), "result": result})
        save("proper16_eye", {"inputs": hashes, "cases": results})
        if result.get("augment", {}).get("witness"):
            break


if __name__ == "__main__":
    main()
