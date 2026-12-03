"""Independent fourth- and fifth-column checks for the two 15-edge templates."""

from collections import Counter, defaultdict, deque
from itertools import combinations, permutations, product
import json
from time import process_time

from join17 import append_arrows, load_rows, normalized, row_arrows
from lower15_wide import planted_template
from replay import placed_maps, row_replay
from run import GENERATED, RESULTS, closure, load_maps, save, solve, utc


def components(size, chart_count, arrows, edges):
    groups, path = closure(size, chart_count, arrows, edges)
    assert not path
    lookup = {vertex: i for i, group in enumerate(groups) for vertex in group}
    masks = [sum(1 << a for a, _ in group) for group in groups]
    return lookup, masks


def row_links(choices, maps, lookup):
    by_part = {}
    by_label = defaultdict(set)
    for col, code in enumerate(choices, 2):
        if code < 0:
            continue
        for x, y in maps[code // 2]:
            source, site = (y, x) if code % 2 else (x, y)
            part = lookup[(col, site)]
            assert by_part.setdefault(part, source) == source
            by_label[source].add(part)
    return by_part, by_label


def combines(first, second, masks):
    """Traverse the arrow graph after contracting the fixed two-row components."""
    rows = (first, second)
    done = set()
    for part in first[0].keys() & second[0].keys():
        if part in done:
            continue
        targets = {part}
        vertices = deque([part])
        reached_labels = [None, None]
        chart_mask = 0
        while vertices:
            node = vertices.popleft()
            if masks[node] & chart_mask:
                return False
            chart_mask |= masks[node]
            for i, (by_part, by_label) in enumerate(rows):
                label = by_part.get(node)
                if label is None:
                    continue
                if reached_labels[i] is not None:
                    if label != reached_labels[i]:
                        return False
                    continue
                reached_labels[i] = label
                pending = by_label[label] - targets
                vertices.extend(pending)
                targets.update(pending)
        done.update(targets)
    return True


def col_links(row, code, maps, lookup):
    arrows = maps[code // 2]
    return ([(lookup[(row, y)], x) for x, y in arrows] if code % 2
            else [(lookup[(row, x)], y) for x, y in arrows])


def can_add_column(links, masks):
    by_part = {}
    used_at_label = defaultdict(int)
    for group in links:
        for part, label in group:
            previous = by_part.get(part)
            if previous is not None:
                if label != previous:
                    return False
                continue
            if used_at_label[label] & masks[part]:
                return False
            used_at_label[label] |= masks[part]
            by_part[part] = label
    return True


def attachment_triangles(links, masks):
    def index(options):
        return {code: (dict(arrows), {label: part for part, label in arrows})
                for code, arrows in options.items()}

    def support(first, second):
        result = defaultdict(set)
        for a, (parts_a, labels_a) in first.items():
            for b, (parts_b, labels_b) in second.items():
                if a // 2 == b // 2:
                    continue
                if any(parts_a[p] != parts_b[p] for p in parts_a.keys() & parts_b.keys()):
                    continue
                if any(labels_a[x] != labels_b[x] and masks[labels_a[x]] & masks[labels_b[x]]
                       for x in labels_a.keys() & labels_b.keys()):
                    continue
                result[a].add(b)
        return result

    first, second, third = map(index, links)
    ab, ac, bc = support(first, second), support(first, third), support(second, third)
    return [(a, b, c) for a, second_options in ab.items() for b in sorted(second_options)
            for c in sorted(ac[a] & bc[b])]


def add_fifth(maps, ids, arrows, pairs, elapsed, cap, counts, audit, pairwise=False):
    lookup, masks = components(83, 8, arrows, pairs)
    unused = sorted(set(range(len(maps))) - set(ids))
    relevant_rows = (0, 6, 7)
    links = [{2 * i + flip: col_links(row, 2 * i + flip, maps, lookup)
              for i in unused for flip in range(2)} for row in relevant_rows]
    color_cpu = 0.0
    all_trials = (tuple(2 * i + f for i, f in zip(order, directions))
                  for order in permutations(unused, 3) for directions in product((0, 1), repeat=3))
    if pairwise:
        counts["last_column_menus"] += len(unused) * (len(unused) - 1) * (len(unused) - 2) * 8
        allowed = attachment_triangles(links, masks)
        if audit:
            checked = set()
            for added in all_trials:
                full = ids.copy(), arrows.copy(), pairs.copy()
                for row, code in zip(relevant_rows, added):
                    append_arrows(full, code, (row, 8), maps)
                _, path = closure(83, 9, full[1], full[2])
                if not path:
                    checked.add(added)
            assert checked == set(allowed)
        trials = iter(allowed)
    else:
        trials = all_trials
    for added in trials:
        if elapsed() + color_cpu >= cap:
            return None, None, True, color_cpu
        counts["last_column_trials"] += 1
        valid = can_add_column([options[code] for options, code in zip(links, added)], masks)
        if not valid and not audit:
            continue
        full = ids.copy(), arrows.copy(), pairs.copy()
        for row, code in zip(relevant_rows, added):
            append_arrows(full, code, (row, 8), maps)
        _, path = closure(83, 9, full[1], full[2])
        assert valid == (path is None)
        if not valid:
            continue
        counts["collision_free_leaves"] += 1
        assignment = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                      for i, pair in zip(full[0], normalized(full[2]))}
        slots = tuple(sorted(assignment))
        remaining = cap - elapsed() - color_cpu
        if remaining <= 0:
            return None, None, True, color_cpu
        color = solve(83, 4, 5, slots, maps, min(5, remaining), list(map(assignment.get, slots)))
        color_cpu += color["cpu_s"]
        if color["status"] != "UNSAT":
            return color, assignment, color["status"] == "UNKNOWN", color_cpu
    return None, None, False, color_cpu


def join(maps, anchors, rows, overlaps, cap, audit=False, pairwise=False):
    started = process_time()
    color_cpu = 0.0
    counts = {o: Counter() for o in overlaps}
    winner = None
    grouped = defaultdict(list)
    for index, choices in rows:
        grouped[index].append(choices)

    def elapsed():
        return process_time() - started + color_cpu

    capped = False
    for index, choices in grouped.items():
        if elapsed() >= cap:
            capped = True
            break
        if len(choices) < 2:
            continue
        anchor = anchors[index]
        arrow0, pair0, ids0 = placed_maps(maps, anchor)
        lookup, masks = components(83, 6, arrow0, pair0)
        options = [(row, {c for c, code in enumerate(row) if code >= 0},
                    {code // 2 for code in row if code >= 0}, row_links(row, maps, lookup))
                   for row in choices]
        for (upper, cols_a, maps_a, links_a), (lower, cols_b, maps_b, links_b) in combinations(options, 2):
            overlap = len(cols_a & cols_b)
            if overlap not in counts:
                continue
            c = counts[overlap]
            c["aligned_row_pairs"] += 1
            if maps_a & maps_b:
                continue
            c["disjoint_row_pairs"] += 1
            valid = combines(links_a, links_b, masks)
            if not valid and not audit:
                continue
            extra = row_arrows(upper, 6, maps) + row_arrows(lower, 7, maps)
            ids, arrows, pairs = map(list, zip(*extra))
            args = ids0 + ids, arrow0 + arrows, pair0 + pairs
            _, path = closure(83, 8, args[1], args[2])
            assert valid == (path is None)
            if not valid:
                continue
            c["consistent_row_pairs"] += 1
            color, assignment, cap_during_column, color_cost = add_fifth(
                maps, *args, elapsed, cap, c, audit, pairwise)
            color_cpu += color_cost
            if color:
                if color["status"] == "SAT":
                    winner = {"overlap": overlap, "anchor": index, "coloring": color,
                              "assignment": [[list(slot), code] for slot, code in sorted(assignment.items())]}
                    break
            if cap_during_column:
                capped = True
                break
    if winner:
        status = "SAT"
    else:
        status = "UNKNOWN" if capped else "EXHAUSTED"
    return {"status": status, "counts_by_intersection": counts, "cpu_s": elapsed(), "witness": winner}


def control(template, seed, overlap, pairwise=False):
    edges, maps, supplied = planted_template(template, seed)
    lookup = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
              for i, pair in enumerate(supplied["pairs"]) if tuple(pair) != (-1, -1)}
    columns = [b for b in range(4, 9) if (1, b) in edges]
    anchor = tuple(lookup[(a, b)] for b in columns for a in range(2))
    file = GENERATED / f"join15_control_{overlap}.rows"
    row = row_replay(83, maps, [anchor], 10, file, degree=2)
    assert row["status"] == "EXHAUSTED"
    result = join(maps, [anchor], load_rows(file, 2), (overlap,), 15, audit=True, pairwise=pairwise)
    assert result["status"] == "SAT", result
    return {"seed": seed, "two_edge_rows": row["survived"][2], "join": result}


def main():
    menu = json.loads((RESULTS / "lower15_wide_topologies.json").read_text())
    known = [control(menu["templates"][i], 106501 + i, i) for i in range(2)]
    save("join15_controls", known)
    maps, hashes = load_maps()
    report = json.loads((RESULTS / "four_column_slabs.json").read_text())
    assert report["inputs"] == hashes
    anchors = json.loads((GENERATED / "slabs4.json").read_text())
    file = GENERATED / "join15_eye.rows"
    retained = row_replay(83, maps, anchors, 90, file, degree=2)
    rows = load_rows(file, 2)
    assert len(rows) == retained["survived"][2]
    if retained["status"] == "EXHAUSTED":
        assert retained["survived"] == report["survived"] and retained["rejected"] == report["rejected"]
    result = join(maps, anchors, rows, (0, 1), 150)
    if retained["status"] != "EXHAUSTED" and result["status"] != "SAT":
        result["status"] = "UNKNOWN"
    result.update({"finished": utc(), "inputs": hashes, "retained": len(rows),
                   "retention_native_cpu_s": retained["cpu_s"]})
    save("join15_eye", result)


def zero_intersection():
    menu = json.loads((RESULTS / "lower15_wide_topologies.json").read_text())
    positive = control(menu["templates"][0], 106501, 0, pairwise=True)
    save("zero_intersection_control", positive)
    maps, hashes = load_maps()
    report = json.loads((RESULTS / "join15_eye.json").read_text())
    assert hashes == report["inputs"]
    anchors = json.loads((GENERATED / "slabs4.json").read_text())
    rows = load_rows(GENERATED / "join15_eye.rows", 2)
    assert len(rows) == report["retained"] == 87174
    result = join(maps, anchors, rows, (0,), 110, pairwise=True)
    result.update({"finished": utc(), "inputs": hashes, "retained": len(rows)})
    save("zero_intersection_eye", result)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zero-intersection", action="store_true")
    if parser.parse_args().zero_intersection:
        zero_intersection()
    else:
        main()
