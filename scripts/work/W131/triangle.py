"""Prove a three-map affine obstruction from an observed composition identity."""
from collections import Counter
from itertools import combinations

from joint import retained_case
from overlap import overlap_plants, positions, triangles
from screen import arrow_menu, cpu_seconds, read_eye, save
from word_proofs import walk

IDS = (8, 10, 14)


def establish_identity(physical):
    tables = {i: dict(arrow for _, arrow in rows) for i, rows in physical.items()}
    f, h, g = (tables[i] for i in IDS)
    return [(x, f[x], h[x]) for x in sorted(f.keys() & h.keys())
            if f[x] in g and g[f[x]] == h[x]]


def closure(physical):
    agreements = establish_identity(physical)
    if len(agreements) < 2:
        return {"status": "identity unproved", "agreement_triples": agreements}
    edges = {i: {} for i in IDS}
    additions = []
    for i, rows in physical.items():
        for offset, (x, y) in rows:
            edges[i].setdefault((x, y), ["observed", i, offset])
    injections = {i: {x: y for x, y in edges[i]} for i in IDS}
    inverses = {i: {y: x for x, y in edges[i]} for i in IDS}

    def add(i, x, y, known_arrows):
        if (x, y) in edges[i]:
            return None
        if x in injections[i] and injections[i][x] != y:
            other = x, injections[i][x]
        elif y in inverses[i] and inverses[i][y] != x:
            other = inverses[i][y], y
        else:
            other = None
        if other is not None:
            return {"status": "excluded", "agreement_triples": agreements, "inferences": additions,
                    "contradiction": {"map": i, "prior": other, "implied": [x, y],
                                      "prior_proof": edges[i][other], "implied_from": known_arrows}}
        edges[i][x, y] = ["inferred", len(additions)]
        injections[i][x] = y
        inverses[i][y] = x
        additions.append({"map": i, "arrow": [x, y], "implied_from": known_arrows})
        return None

    size = -1
    while len(additions) != size:
        size = len(additions)
        for x, y in tuple(injections[8].items()):
            if y in injections[14]:
                z = injections[14][y]
                result = add(10, x, z, ((8, x, y), (14, y, z)))
                if result:
                    return result
            if x in injections[10]:
                z = injections[10][x]
                result = add(14, y, z, ((8, x, y), (10, x, z)))
                if result:
                    return result
        for x, z in tuple(injections[10].items()):
            if z in inverses[14]:
                y = inverses[14][z]
                result = add(8, x, y, ((10, x, z), (14, y, z)))
                if result:
                    return result
    return {"status": "closure consistent", "agreement_triples": agreements, "inferences": additions}


def replay_contradiction(record, physical):
    first_two = record["agreement_triples"][:2]
    assert len({x for x, _, _ in first_two}) == 2
    for x, y, z in first_two:
        end1, walk1 = walk((8, 14), x, physical)
        end2, walk2 = walk((10,), x, physical)
        assert end1 == end2 == z and walk1[0][-1] == y
    present = {i: {arrow for _, arrow in rows} for i, rows in physical.items()}

    def implied_from(target, source):
        i, x, y = target
        assert len(source) == 2
        for p, r, s in source:
            assert (r, s) in present[p]
        left, right = source
        if i == 10:
            assert left[0] == 8 and right[0] == 14 and left[2] == right[1]
            assert (x, y) == (left[1], right[2])
        elif i == 14:
            assert left[0] == 8 and right[0] == 10 and left[1] == right[1]
            assert (x, y) == (left[2], right[2])
        else:
            assert i == 8 and left[0] == 10 and right[0] == 14 and left[2] == right[2]
            assert (x, y) == (left[1], right[1])

    for step in record["inferences"]:
        implied_from((step["map"], *step["arrow"]), step["implied_from"])
        present[step["map"]].add(tuple(step["arrow"]))
    conflict = record["contradiction"]
    implied_from((conflict["map"], *conflict["implied"]), conflict["implied_from"])
    old = tuple(conflict["prior"])
    new = tuple(conflict["implied"])
    assert old != new and old in present[conflict["map"]]
    assert old[0] == new[0] or old[1] == new[1]
    return len(record["inferences"]) + 1


def test(rows, physical, chosen):
    _, positioned = retained_case("triangle", rows, physical, IDS, chosen)
    result = closure(positioned)
    if result["status"] == "excluded":
        result["replayed_inferences"] = replay_contradiction(result, positioned)
    return result, positioned


def historical_walks(physical, labels):
    compared = ((-14,), (-14, -14, -8, 10))
    outputs = {}
    for start in labels:
        try:
            a, first = walk(compared[0], start, physical)
            b, second = walk(compared[1], start, physical)
        except AssertionError:
            continue
        if a != b:
            outputs[start] = {"outputs": [a, b], "walks": [first, second]}
    return {"words": compared, "conflicts": outputs}


def minimum_certificate(rows, physical, repeat_proof, whole_proof, singles):
    repeated, _ = arrow_menu(rows, IDS)
    assert len(repeat_proof["agreement_triples"]) == 1
    singleton = {(passage, *arrow): (offset, passage, arrow)
                 for offset, passage, arrow in singles}
    checked = set()
    triangle_requirements = Counter()
    for x, y, z in whole_proof["agreement_triples"]:
        arrows = ((8, x, y), (14, y, z), (10, x, z))
        required = frozenset(singleton[i, a, b] for i, a, b in arrows if (a, b) not in repeated[i])
        if not required:
            continue
        triangle_requirements[len(required)] += 1
        extras = [a for a in singles if a not in required]
        for n in range(4 - len(required)):
            for added in combinations(extras, n):
                chosen = tuple(sorted(required.union(added)))
                if chosen in checked:
                    continue
                checked.add(chosen)
                previous, _ = test(rows, physical, chosen)
                assert previous["status"] != "excluded"
    candidate_arrows = ((14, 67, 21), (10, 40, 21), (14, 21, 73), (10, 26, 54))
    chosen = tuple(sorted(singleton[edge] for edge in candidate_arrows))
    assert len(chosen) == 4
    result, _ = test(rows, physical, chosen)
    assert result["status"] == "excluded"
    return {"minimum_singletons": 4, "smaller_completions_checked": len(checked),
            "required_singletons_per_agreement": triangle_requirements,
            "certificate_arrows": chosen, "certificate": result}


def main():
    before = cpu_seconds()
    chart, rows, physical, _ = read_eye()
    windows = positions()
    controls = Counter()
    for packet in overlap_plants(chart, windows, triangles(windows)):
        _, singles = arrow_menu(packet, IDS)
        result, _ = test(packet, packet, singles)
        assert result["status"] != "excluded"
        controls[result["status"]] += 1
    _, singles = arrow_menu(rows, IDS)
    r, _ = test(rows, physical, ())
    w, positioned = test(rows, physical, singles)
    alternate = historical_walks(positioned, chart)
    if alternate["conflicts"]:
        assert len(w["agreement_triples"]) >= 2
    first, reduced, reduced_result = None, (), None
    if w["status"] == "excluded":
        for i in range(len(singles) + 1):
            result, _ = test(rows, physical, singles[:i])
            if result["status"] == "excluded":
                first, reduced = i, singles[:i]
                break
        for arrow in singles[:first]:
            smaller = tuple(a for a in reduced if a != arrow)
            result, _ = test(rows, physical, smaller)
            if result["status"] == "excluded":
                reduced = smaller
        reduced_result, _ = test(rows, physical, reduced)
        assert reduced_result["status"] == "excluded"
        for arrow in reduced:
            smaller = tuple(a for a in reduced if a != arrow)
            result, _ = test(rows, physical, smaller)
            assert result["status"] != "excluded"
    answer = {"R": r, "W": w, "historical_walk_replay": alternate, "plant_statuses": controls,
              "first_prefix": first, "core_singletons": reduced, "core_proof": reduced_result,
              "minimum_proof": minimum_certificate(rows, physical, r, w, singles),
              "time_cpu_seconds": cpu_seconds() - before}
    save("triangle", answer)
    print({key: answer[key] for key in ("first_prefix", "core_singletons", "plant_statuses")}, flush=True)


if __name__ == "__main__":
    main()
