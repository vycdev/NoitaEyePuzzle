"""Separate the last first-mismatch constraint from its full equality partition."""

from itertools import combinations
import time

from fiber import construct, original_children, replay_path, requirements
from prefix_ceiling import completion_census
from replay import independent_menu, physical_bodies, replay, same
from screen import run_menu, save, utc


def verify_fixed(packet, layout, needed, cutoff):
    a, b, c, d = layout
    varying = [False, False]
    for pos, groups in needed.items():
        if pos <= cutoff and any(len({packet[i][pos] for i in rows}) > 1 for rows in groups):
            return False
        if len(groups) == 2 and (pos > cutoff or packet[groups[0][0]][pos] != packet[groups[1][0]][pos]):
            varying[0] |= a <= pos < b
            varying[1] |= c <= pos < d
    return all(varying)


def graph_replay(packet, layout, assignment, fork_depth, cutoff):
    a, b, c, d = layout
    boundary = (a - 1, b, c - 1, d)
    needed = set(boundary) | set(range(a, b)) | set(range(c, d))
    can_vary = [False, False]
    for pos in sorted(needed):
        graph = [set() for _ in packet]
        for (i, j), stop in fork_depth.items():
            if pos < stop:
                graph[i].add(j)
                graph[j].add(i)
        if pos in boundary:
            groups = [[i for i, _ in assignment]]
        else:
            role_bit = 2 if pos < b else 1
            groups = [[i for i, role in assignment if bool(role & role_bit) == value]
                      for value in (False, True)]
        for group in groups:
            for i, j in combinations(group, 2):
                graph[i].add(j)
                graph[j].add(i)
        component = {}
        for panel in range(len(packet)):
            if panel in component:
                continue
            pending = [panel]
            component[panel] = panel
            while pending:
                i = pending.pop()
                for j in graph[i]:
                    if j not in component:
                        component[j] = panel
                        pending.append(j)
        if any(component[i] == component[j] and stop == pos for (i, j), stop in fork_depth.items()):
            return False
        if pos <= cutoff and any(component[i] == component[j] and packet[i][pos] != packet[j][pos]
                                 for i, j in fork_depth):
            return False
        if len(groups) == 2:
            i, j = groups[0][0], groups[1][0]
            if (pos <= cutoff and packet[i][pos] != packet[j][pos]) or (
                pos > cutoff and component[i] != component[j]
            ):
                can_vary[0 if pos < b else 1] = True
    return all(can_vary)


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    menu = independent_menu()
    fork_depth = {(i, j): next(pos for pos, (x, y) in enumerate(zip(packet[i], packet[j])) if x != y)
                  for i, j in combinations(range(len(packet)), 2)}
    children = original_children(packet)
    bounds = []
    cutoff23 = []
    for cutoff in (22, 23, 24):
        bound = {"cutoff": cutoff}
        for name, joint in (("train", False), ("joint", True)):
            surviving_layouts = set()
            candidate_count = 0

            def visit(layout, assignment):
                nonlocal candidate_count
                a, b, c, d = layout
                widths = a, b - a, c, d - c
                needed = requirements(widths, assignment, children)
                passes = needed is not None and verify_fixed(packet, layout, needed, cutoff)
                assert passes == graph_replay(packet, layout, assignment, fork_depth, cutoff)
                if passes:
                    candidate_count += 1
                    surviving_layouts.add(layout)
                    if joint and cutoff == 23 and len(cutoff23) < 64:
                        cutoff23.append((layout, assignment, needed))

            baseline = completion_census(packet, (cutoff,) * 9, menu, joint, visit=visit)
            bound[name] = {"prefix_only_layouts": baseline["layouts"],
                           "prefix_only_assignments": baseline["assignments"],
                           "tree_layouts": sorted(surviving_layouts), "tree_assignments": candidate_count}
        bounds.append(bound)
    trials = []
    certificate = None
    for index, (layout, assignment, needed) in enumerate(cutoff23):
        reduced = {pos: groups for pos, groups in needed.items() if pos >= 24}
        for attempt in range(4):
            made = construct(packet, reduced, children, index + 1000, attempt)
            if made is None:
                trials.append((index, attempt, "no_completion"))
                continue
            sample, path = made
            assert all(row[:24] == old[:24] for row, old in zip(sample, packet))
            replay_path(packet, sample, path)
            scored = run_menu(sample)
            same(replay(sample, menu), scored)
            trials.append((index, attempt, "pass" if scored["pass"] else "failed_selection"))
            if scored["pass"]:
                certificate = {"layout": layout, "roles": assignment, "path": path, "score": scored}
                break
        if certificate is not None:
            break
    report = {"bounds": bounds, "cutoff23_trials": trials, "cutoff23_certificate": certificate,
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "cpu_seconds": time.process_time() - cpu}}
    save("fork_condition", report)
    print({"counts": [(r["cutoff"], {key: (len(r[key]["tree_layouts"]), r[key]["tree_assignments"])
                                     for key in ("train", "joint")}) for r in bounds],
           "constructed": certificate is not None, "trials": len(trials), "run": report["run"]})


if __name__ == "__main__":
    main()
