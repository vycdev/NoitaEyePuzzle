"""Independent completion of the reduced four-by-six bipartite graph classes."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from time import process_time

from join15 import attachment_triangles, col_links, combines, components, row_links
from join17 import append_arrows, load_rows, row_arrows
from replay import placed_maps
from run import DOMAIN_SIZES, GENERATED, RESULTS, closure, load_maps, planted, save, solve, utc


def row_first(edges):
    charts = (0, 1, 4, 5, 6, 7, 2, 3, 8, 9)
    return [(charts[a], charts[b]) for a, b in edges]


def signatures(codes):
    return sum(1 << (code // 2) for code in codes)


def option(choices, maps, lookup):
    active = {i for i, code in enumerate(choices) if code >= 0}
    maps_used = {code // 2 for code in choices if code >= 0}
    return choices, active, maps_used, row_links(choices, maps, lookup)


def options_for(rows, maps, used, lookup, masks):
    free = sorted(set(range(len(maps))) - set(used))
    result = {}
    common = [{2 * i + flip: col_links(row, 2 * i + flip, maps, lookup)
               for i in free for flip in range(2)} for row in (6, 7)]
    for row in rows:
        first = {2 * i + flip: col_links(row, 2 * i + flip, maps, lookup)
                 for i in free for flip in range(2)}
        good = attachment_triangles([first, *common], masks)
        result[row] = [(signatures(codes), codes) for codes in good]
    return result


def search(maps, anchors, rows, allowed, cap):
    started = process_time()
    color_cpu = 0.0
    counts = {key: Counter() for key in allowed}
    grouped = defaultdict(list)
    for index, choices in rows:
        grouped[index].append(choices)

    def remaining():
        return cap - (process_time() - started + color_cpu)

    def summary(status, figures=None):
        out = {"status": status, "counts": {str(k): v for k, v in counts.items()},
               "cpu_s": cap - remaining()}
        if figures is not None:
            out["coloring"] = figures
        return out

    for index, candidates in grouped.items():
        if remaining() <= 0:
            return summary("UNKNOWN")
        if len(candidates) < 2:
            continue
        fixed_map, fixed_edges, fixed_ids = placed_maps(maps, anchors[index])
        lookup, masks = components(83, 6, fixed_map, fixed_edges)
        rows_here = [option(choices, maps, lookup) for choices in candidates]
        for (u, sites_a, used_a, links_a), (v, sites_b, used_b, links_b) in combinations(rows_here, 2):
            overlap = len(sites_a & sites_b)
            keys = [key for key in allowed if key[0] == overlap]
            if not keys:
                continue
            for key in keys:
                counts[key]["row_pairs"] += 1
            if used_a & used_b or not combines(links_a, links_b, masks):
                continue
            if remaining() <= 0:
                return summary("UNKNOWN")
            row_data = row_arrows(u, 6, maps) + row_arrows(v, 7, maps)
            m_ids, m_arrows, m_pairs = map(list, zip(*row_data))
            base = fixed_ids + m_ids, fixed_map + m_arrows, fixed_edges + m_pairs
            lookup2, masks2 = components(83, 8, base[1], base[2])
            roof = options_for((0, 1), maps, base[0], lookup2, masks2)
            for key in keys:
                _, same_owner = key
                count = counts[key]
                count["consistent_rows"] += 1
                last_owner = 0 if same_owner else 1
                if roof[0] and roof[last_owner]:
                    count["both_column_domains_nonempty"] += 1
                for used_first, choices_first in roof[0]:
                    for used_last, choices_last in roof[last_owner]:
                        if used_first & used_last:
                            continue
                        count["disjoint_two_column_trials"] += 1
                        full = tuple(items.copy() for items in base)
                        for col, owner, oriented in ((8, 0, choices_first), (9, last_owner, choices_last)):
                            for row, code in zip((owner, 6, 7), oriented):
                                append_arrows(full, code, (row, col), maps)
                        _, path = closure(83, 10, full[1], full[2])
                        if path:
                            continue
                        count["collision_free_leaves"] += 1
                        assigned = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                                    for i, pair in zip(full[0], row_first(full[2]))}
                        edges = tuple(sorted(assigned))
                        rest = remaining()
                        if rest <= 0:
                            return summary("UNKNOWN")
                        color = solve(83, 4, 6, edges, maps, min(rest, 5), [assigned[e] for e in edges])
                        color_cpu += color["cpu_s"]
                        if color["status"] in ("SAT", "UNKNOWN"):
                            return summary(color["status"], color)
    return summary("EXHAUSTED")


def roles(edges):
    common = [b for b in range(4, 10) if (0, b) in edges and (1, b) in edges]
    outside = [b for b in range(4, 10) if b not in common]
    assert len(common) == 4 and len(outside) == 2
    overlap = sum((2, b) in edges and (3, b) in edges for b in common)
    owners = [next(a for a in range(2) if (a, b) in edges) for b in outside]
    return common, (overlap, owners[0] == owners[1])


def control(template, seed):
    edges = tuple(map(tuple, template["edges"]))
    maps, witness = planted(83, 4, 6, edges, DOMAIN_SIZES, seed)
    lookup = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
              for i, pair in enumerate(witness["pairs"])}
    common, key = roles(edges)
    anchors = [tuple(lookup[(a, b)] for b in common for a in range(2))]
    rows = [(0, tuple(lookup.get((a, b), -1) for b in common)) for a in (2, 3)]
    result = search(maps, anchors, rows, (key,), 15)
    if result["status"] != "SAT":
        # Rename the two anchor rows if this plant has the common outside owner second.
        swapped = [tuple(a for p in zip(anchor[1::2], anchor[0::2]) for a in p) for anchor in anchors]
        result = search(maps, swapped, rows, (key,), 15)
    assert result["status"] == "SAT"
    assert result["coloring"]["replay"]["arrows"] == 440
    return {"seed": seed, "shape": key, "result": result}


def main():
    types = json.loads((RESULTS / "ten_topology_classes.json").read_text())["templates"]
    positives = [control(t, 106901 + i) for i, t in enumerate(types)]
    allowed = tuple(sorted({tuple(p["shape"]) for p in positives}))
    assert allowed == ((0, False), (0, True), (1, False))
    save("join18_controls", {"cases": positives, "shapes": allowed, "finished": utc()})

    maps, hashes = load_maps()
    report = json.loads((RESULTS / "join15_eye.json").read_text())
    assert hashes == report["inputs"]
    anchors = json.loads((GENERATED / "slabs4.json").read_text())
    choices = load_rows(GENERATED / "join15_eye.rows", 2)
    assert len(choices) == report["retained"] == 87174
    result = search(maps, anchors, choices, allowed, 130)
    result.update({"finished": utc(), "inputs": hashes, "retained": len(choices)})
    save("join18_eye", result)


if __name__ == "__main__":
    main()
