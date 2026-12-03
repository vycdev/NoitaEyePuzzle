"""Exact table feasibility after allowing arbitrary completions of a fixed prefix."""

from argparse import ArgumentParser
from functools import lru_cache
from itertools import combinations, permutations
import time

from replay import independent_menu, physical_bodies
from screen import plants, save, utc


MAX_CELL = 32


def branch_cutoffs(packet):
    pair_depth = {}
    for i, j in combinations(range(len(packet)), 2):
        pair_depth[i, j] = next(k for k, (a, b) in enumerate(zip(packet[i], packet[j])) if a != b)
    return tuple(max(depth for pair, depth in pair_depth.items() if i in pair)
                 for i in range(len(packet)))


def witness_roles(joint):
    for triple in permutations(range(6), 3):
        if not joint:
            yield tuple((panel, role) for role, panel in enumerate(triple))
            continue
        for held_missing, held_repeated in permutations(range(6, 9), 2):
            for repeat in range(3):
                yield (*((panel, role) for role, panel in enumerate(triple)),
                       (held_missing, 3), (held_repeated, repeat))


def window_menu(menu):
    return tuple(sorted({(a, b) for a, b, _, _ in menu} | {(c, d) for _, _, c, d in menu}))


def completion_census(packet, cutoffs, menu, joint, visit=None):
    windows = window_menu(menu)
    legal_layouts = set(menu)
    witnessed = set()
    total = 0
    witness = None

    @lru_cache(maxsize=None)
    def profile(indices):
        observed = [None] * (MAX_CELL + 1)
        conflicts = 0
        for panel in indices:
            for position in range(cutoffs[panel] + 1):
                glyph = packet[panel][position]
                if observed[position] is not None and observed[position] != glyph:
                    conflicts |= 1 << position
                observed[position] = glyph
        return tuple(observed), conflicts

    @lru_cache(maxsize=None)
    def valid_windows(members, first, second):
        first_labels, first_conflicts = profile(first)
        second_labels, second_conflicts = profile(second)
        field_conflicts = first_conflicts | second_conflicts
        _, flanks_conflict = profile(members)
        forced_same = sum(1 << position for position, (a, b) in enumerate(zip(first_labels, second_labels))
                          if a is not None and a == b)
        return tuple((start, end) for start, end in windows
                     if not (flanks_conflict & ((1 << (start - 1)) | (1 << end)))
                     and not (field_conflicts & ((1 << end) - (1 << start)))
                     and (forced_same & ((1 << end) - (1 << start))) != ((1 << end) - (1 << start)))

    for assignment in witness_roles(joint):
        members = tuple(sorted(panel for panel, _ in assignment))
        groups = [tuple(sorted(panel for panel, role in assignment if bool(role & bit) == value))
                  for bit in (2, 1) for value in (False, True)]
        lefts = valid_windows(members, groups[0], groups[1])
        if not lefts:
            continue
        rights = valid_windows(members, groups[2], groups[3])
        for a, b in lefts:
            for c, d in rights:
                layout = a, b, c, d
                if layout not in legal_layouts:
                    continue
                total += 1
                witnessed.add(layout)
                if visit is not None:
                    visit(layout, assignment)
                if witness is None:
                    witness = {"layout": layout, "roles": assignment}
    return {"layouts": len(witnessed), "assignments": total, "witness": witness}


def direct_census(packet, cutoffs, menu, joint):
    windows = window_menu(menu)
    legal_layouts = set(menu)

    @lru_cache(maxsize=None)
    def observed(indices):
        return tuple({packet[i][pos] for i in indices if pos <= cutoffs[i]}
                     for pos in range(MAX_CELL + 1))

    @lru_cache(maxsize=None)
    def valid_partition(members, first, second):
        all_cells = observed(members)
        a = observed(first)
        b = observed(second)
        consistent = tuple(max(len(x), len(y)) <= 1 for x, y in zip(a, b))
        separable = tuple(not x or not y or x != y for x, y in zip(a, b))
        return tuple((start, end) for start, end in windows
                     if len(all_cells[start - 1]) <= 1 and len(all_cells[end]) <= 1
                     and all(consistent[start:end]) and any(separable[start:end]))

    arrangements = []
    for panels in combinations(range(6), 3):
        for common in panels:
            others = [p for p in panels if p != common]
            for left_single, right_single in (others, others[::-1]):
                train_left = [[common, right_single], [left_single]]
                train_right = [[common, left_single], [right_single]]
                if not joint:
                    arrangements.append((panels, train_left, train_right))
                    continue
                for missing, repeated in permutations((6, 7, 8), 2):
                    for side_a, side_b in ((0, 0), (0, 1), (1, 0)):
                        left = [g + ([repeated] if i == side_a else [])
                                + ([missing] if i == 1 else []) for i, g in enumerate(train_left)]
                        right = [g + ([repeated] if i == side_b else [])
                                 + ([missing] if i == 1 else []) for i, g in enumerate(train_right)]
                        arrangements.append(((*panels, missing, repeated), left, right))

    total = 0
    surviving = set()
    for members, left, right in arrangements:
        panels = tuple(sorted(members))
        left_windows = valid_partition(panels, *sorted(tuple(sorted(g)) for g in left))
        right_windows = valid_partition(panels, *sorted(tuple(sorted(g)) for g in right))
        for a, b in left_windows:
            for c, d in right_windows:
                layout = a, b, c, d
                if layout in legal_layouts:
                    surviving.add(layout)
                    total += 1
    return {"layouts": len(surviving), "assignments": total}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--full-replay", action="store_true")
    args = parser.parse_args()
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    menu = independent_menu()
    rows = []
    cutoffs = [(str(i), (i,) * 9) for i in range(1, 25)] + [("row_specific", branch_cutoffs(packet))]
    for name, mask in cutoffs:
        rows.append({"mask": name, "cutoffs": mask, **{
            mode: completion_census(packet, mask, menu, joint)
            for mode, joint in (("train", False), ("joint", True))
        }})
    checked = []
    for row in rows:
        if not args.full_replay and row["mask"] not in ("24", "row_specific"):
            continue
        for mode, joint in (("train", False), ("joint", True)):
            primary = {k: row[mode][k] for k in ("layouts", "assignments")}
            assert direct_census(packet, row["cutoffs"], menu, joint) == primary
        checked.append(row["mask"])
    synthetic = []
    for case in range(3):
        layout, arms = plants(case)
        a, w, c, v = layout
        tiny_menu = [(a, a + w, c, c + v)]
        for arm, body in arms.items():
            mask = (32,) * 9
            results = {}
            for mode, joint in (("train", False), ("joint", True)):
                fast = completion_census(body, mask, tiny_menu, joint)
                slow = direct_census(body, mask, tiny_menu, joint)
                assert {k: fast[k] for k in slow} == slow
                results[mode] = slow
            assert (results["joint"]["layouts"] == 1) == (arm == "two_slot")
            synthetic.append({"case": case, "arm": arm, **results})
    receipt = {"menu_count": len(menu), "prefix_rows": rows,
               "independently_replayed_masks": checked, "synthetic": synthetic,
               "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                       "cpu_seconds": time.process_time() - cpu}}
    save("prefix_ceiling", receipt)
    print({"replayed": checked, "masks": [(r["mask"], r["train"]["layouts"], r["joint"]["layouts"]) for r in rows]})


if __name__ == "__main__":
    main()
