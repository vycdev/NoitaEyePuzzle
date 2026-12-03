"""Construct and replay legal paths to positive tables in the tree-control fiber."""

from collections import Counter, defaultdict
import random
import time

from prefix_ceiling import witness_roles
from replay import independent_menu, physical_bodies, replay, same
from screen import MENU, flank_indices, mismatch_depths, no_doubles, run_menu, save, utc
from tree_control import prefix_groups


def original_children(packet):
    by_position = defaultdict(list)
    for pos, members, siblings in prefix_groups(packet, 2, 32):
        by_position[pos].append((members, siblings))
    return by_position


def requirements(layout, assignment, children):
    a, w, c, v = layout
    requested = {}
    all_panels = tuple(i for i, _ in assignment)
    for boundary in flank_indices(layout):
        if boundary >= 2:
            requested[boundary] = (all_panels,)
    for start, width, mask in ((a, w, 2), (c, v, 1)):
        bank = tuple(tuple(i for i, role in assignment if bool(role & mask) == bit)
                     for bit in (False, True))
        requested.update((pos, bank) for pos in range(start, start + width))
    requirements_by_position = {}
    distinct_left = distinct_right = False
    for pos, groups in sorted(requested.items()):
        partitions = {i: {i} for i in range(9)}
        for join in [*(group for group, _ in children[pos]), *groups]:
            union = set().union(*(partitions[i] for i in join))
            for i in union:
                partitions[i] = union
        if any(sibling in partitions[group[0]] for group, siblings in children[pos] for sibling in siblings):
            return None
        active = {tuple(sorted(partitions[group[0]])) for group in groups}
        requirements_by_position[pos] = tuple(sorted(active, key=lambda group: (-len(group), group)))
        if len(active) == 2:
            distinct_left |= a <= pos < a + w
            distinct_right |= c <= pos < c + v
    return requirements_by_position if distinct_left and distinct_right else None


def legal_donors(row, position):
    original = row[position]
    candidates = defaultdict(list)
    candidates[original] = []
    for site in range(33, len(row)):
        desired = row[site]
        if desired == original:
            continue
        if row[position - 1] == desired or (position + 1 != site and row[position + 1] == desired):
            continue
        if (site - 1 != position and row[site - 1] == original) or (
            site + 1 < len(row) and row[site + 1] == original
        ):
            continue
        candidates[desired].append(site)
    return candidates


def construct(packet, needed, children, proposal, attempt):
    rng = random.Random(f"W194|fiber|{proposal}|{attempt}")
    rows = [list(row) for row in packet]
    path = []
    for pos, classes in needed.items():
        used = set()
        for group in classes:
            donors = {row: legal_donors(rows[row], pos) for row in group}
            forbidden = used | {
                rows[sibling][pos] for members, siblings in children[pos] if members[0] in group
                for sibling in siblings
            }
            if len(classes) == 2:
                forbidden |= {
                    rows[i][pos] for other in classes if other != group
                    for i in other if i not in group
                }
            common = set.intersection(*(set(choices) for choices in donors.values())) - forbidden
            if not common:
                return None
            if attempt % 2:
                choose = sorted(common)
            else:
                max_retain = max(sum(rows[i][pos] == glyph for i in group) for glyph in common)
                choose = sorted(glyph for glyph in common
                                if sum(rows[i][pos] == glyph for i in group) == max_retain)
            target = rng.choice(choose)
            used.add(target)
            for members, _ in children[pos]:
                if members[0] not in group or rows[members[0]][pos] == target:
                    continue
                old = rows[members[0]][pos]
                moves = [(i, rng.choice(donors[i][target])) for i in members]
                for i, site in moves:
                    assert rows[i][pos] == old and rows[i][site] == target
                    rows[i][pos], rows[i][site] = rows[i][site], rows[i][pos]
                    assert no_doubles(rows[i])
                path.append({"position": pos, "old": old, "new": target, "donors": moves})
    return tuple(tuple(row) for row in rows), path


def replay_path(packet, candidate, path):
    initial_depths = mismatch_depths(packet)
    rows = [list(row) for row in packet]
    for step in path:
        pos = step["position"]
        moves = step["donors"]
        panels = {i for i, _ in moves}
        representative = rows[moves[0][0]][:pos + 1]
        if pos <= 24:
            assert panels == {i for i, row in enumerate(rows) if row[:pos + 1] == representative}
        else:
            assert len(panels) == 1
        for i, site in moves:
            assert 33 <= site < len(rows[i]) and rows[i][site] == step["new"]
            assert rows[i][pos] == step["old"] and step["old"] != step["new"]
            rows[i][pos], rows[i][site] = rows[i][site], rows[i][pos]
            assert no_doubles(rows[i])
        assert mismatch_depths(rows) == initial_depths
    assert tuple(map(tuple, rows)) == candidate
    assert list(map(Counter, rows)) == list(map(Counter, packet))
    assert all(tuple(a[:2]) == b[:2] for a, b in zip(rows, packet))
    for step in reversed(path):
        pos = step["position"]
        for i, site in step["donors"]:
            assert rows[i][pos] == step["new"] and rows[i][site] == step["old"]
            rows[i][pos], rows[i][site] = rows[i][site], rows[i][pos]
    assert tuple(map(tuple, rows)) == packet


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    children = original_children(packet)
    rng = random.Random("W194|fiber|geometries")
    role_menu = tuple(witness_roles(True))
    replay_menu = independent_menu()
    processed = 0
    histories = []
    certificates = []
    seen = set()
    for draw in range(1, 10_001):
        layout, assignment = rng.choice(MENU), rng.choice(role_menu)
        if (layout, assignment) in seen:
            continue
        seen.add((layout, assignment))
        needed = requirements(layout, assignment, children)
        if needed is None:
            continue
        proposal = processed
        processed += 1
        for attempt in range(4):
            constructed = construct(packet, needed, children, proposal, attempt)
            if constructed is None:
                histories.append({"proposal": proposal, "attempt": attempt, "status": "no_completion"})
                continue
            candidate, path = constructed
            replay_path(packet, candidate, path)
            score = run_menu(candidate)
            same(replay(candidate, replay_menu), score)
            histories.append({"proposal": proposal, "attempt": attempt, "status": "pass" if score["pass"] else "failed_selection",
                              "candidate_layout": layout, "moves": len(path)})
            if score["pass"]:
                certificates.append({"proposal": proposal, "attempt": attempt, "constructed_layout": layout,
                                     "constructed_roles": assignment, "score": score, "path": path})
                break
        if len(certificates) == 3 or processed == 128:
            break
    result = {"random_layout_role_draws": draw, "compatible_proposals": processed,
              "unique_draws": len(seen), "histories": histories, "certificates": certificates,
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "cpu_seconds": time.process_time() - cpu}}
    save("fiber", result)
    print({"draws": draw, "proposals": processed, "passes": len(certificates),
           "paths": [len(c["path"]) for c in certificates], "run": result["run"]})


if __name__ == "__main__":
    main()
