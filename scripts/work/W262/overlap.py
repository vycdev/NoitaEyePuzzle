"""Atlas controls that preserve shared coordinates and paired equality."""

import random
from collections import Counter, defaultdict
from math import factorial, prod
from time import perf_counter, process_time

from screen import checked_result, equal_positions, load_atlas, score, write_report
from solver import CpuLimit, check_limit
from work.W007.delayed_parity import no_doubles

COUNT = 199
SEED = "W262:copy-overlap-v1"


def atlas_graph(entries):
    connections = defaultdict(dict)
    roles = defaultdict(list)
    copies = {}
    for entry in entries:
        for record in entry["legs"]:
            copies.setdefault(record["passage"], []).append(record)
    for pid, (left, right) in sorted(copies.items()):
        for a, b in zip(cells(left), cells(right)):
            assert pid not in connections[a] and pid not in connections[b]
            connections[a][pid] = b
            connections[b][pid] = a
            roles[a].append((pid, 0))
            roles[b].append((pid, 1))
    return connections, roles, copies


def cells(leg):
    return [(leg["body"], i) for i in range(leg["start"], leg["end"])]


def root_code(root, connections, roles):
    order = [root]
    queue_index = {root: 0}
    code = []
    for cell in order:
        edges = []
        for pid, neighbor in sorted(connections[cell].items()):
            if neighbor not in queue_index:
                queue_index[neighbor] = len(order)
                order.append(neighbor)
            edges.append((pid, queue_index[neighbor]))
        code.append((tuple(roles[cell]), tuple(edges)))
    return tuple(code), tuple(order)


def component_groups(connections, roles):
    left = set(connections)
    groups = defaultdict(list)
    while left:
        _, component = root_code(min(left), connections, roles)
        code, order = min(root_code(root, connections, roles) for root in component)
        left.difference_update(order)
        groups[code].append(order)
    assert sum(len(c) for group in groups.values() for c in group) == len(connections)
    return list(groups.values())


def draw_controls(original, groups, rng, deadline):
    tries = 0
    while True:
        check_limit(deadline)
        tries += 1
        candidate = {body: list(word) for body, word in original.items()}
        orders = []
        for group in groups:
            selection = list(range(len(group)))
            rng.shuffle(selection)
            orders.append(selection)
            for target, source in zip(group, selection):
                for (into, i), (out_of, j) in zip(target, group[source]):
                    candidate[into][i] = original[out_of][j]
        if all(map(no_doubles, candidate.values())):
            return candidate, orders, tries


def slice_leg(bodies, leg):
    return bodies[leg["body"]][leg["start"]:leg["end"]]


def main():
    entries, original = load_atlas()
    connections, roles, copies = atlas_graph(entries)
    groups = component_groups(connections, roles)
    movable = [group for group in groups if len(group) > 1]
    moved_cells = {cell for group in movable for component in group for cell in component}
    # Check every elementary generator against every original graph edge, through
    # a direct map of original cells rather than the canonical code.
    checked_transpositions = 0
    for group in movable:
        anchor, *others = group
        for other in others:
            image = {**dict(zip(anchor, other)), **dict(zip(other, anchor))}
            for cell, neighbors in connections.items():
                target = image.get(cell, cell)
                assert roles[cell] == roles[target]
                assert {pid: image.get(neighbor, neighbor) for pid, neighbor in neighbors.items()} == connections[target]
            checked_transpositions += 1

    histograms = {pid: [Counter(slice_leg(original, leg)) for leg in pair] for pid, pair in copies.items()}
    start = perf_counter()
    rng = random.Random(SEED)
    controls = []
    for number in range(1, COUNT + 1):
        cpu = process_time()
        deadline = cpu + 2
        report = {"packet": number, "slots": []}
        try:
            candidate, orders, tries = draw_controls(original, movable, rng, deadline)
            report.update(orders=orders, draws=tries)
            for pid, pair in copies.items():
                left, right = [slice_leg(candidate, leg) for leg in pair]
                assert [Counter(left), Counter(right)] == histograms[pid]
                assert equal_positions(left) == equal_positions(right)
            for entry in entries:
                word = slice_leg(candidate, entry["legs"][0])
                report["slots"].append({"id": entry["id"], **checked_result(word, deadline)})
        except CpuLimit:
            report["slots"].extend({"id": entry["id"], "status": "UNKNOWN"}
                                   for entry in entries[len(report["slots"]):])
        report["cpu_seconds"] = process_time() - cpu
        report["score_range"] = score(report["slots"])
        controls.append(report)

    primary = {row["id"]: row for row in entries}
    locations = {
        pid: [{"leg": leg, "movable": [i for body, i in cells(leg) if (body, i) in moved_cells]}
              for leg in primary[pid]["legs"]]
        for pid in ("P12", "P13")
    }
    complete = all(low == high for low, high in (row["score_range"] for row in controls))
    tails = [sum(row["score_range"][end] >= 2 for row in controls) + 1 for end in (0, 1)]
    report = {
        "atlas_vertices": len(connections), "components": sum(map(len, groups)),
        "groups": len(groups), "movable_vertices": len(moved_cells),
        "movable_group_sizes": [(len(group), len(group[0])) for group in movable],
        "pre_rejection_group_size": prod(factorial(len(group)) for group in movable),
        "checked_transpositions": checked_transpositions,
        "failure_leg_movable_positions": locations, "controls": controls,
        "complete": complete, "upper_tail_numerator_range": tails, "upper_tail_denominator": COUNT + 1,
        "wall_seconds": perf_counter() - start,
    }
    write_report("overlap.json", report, compact=True)
    print("Graph:", report["atlas_vertices"], "vertices;", report["components"], "components;",
          report["groups"], "groups;", report["movable_vertices"], "movable vertices.")
    print("Movable groups:", report["movable_group_sizes"])
    print("Control ranks:", Counter(row["score_range"] for row in controls),
          "tail:", tails, "wall seconds:", report["wall_seconds"])


if __name__ == "__main__":
    main()
