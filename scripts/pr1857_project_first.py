"""Project a window by splitting only observable first-row arcs."""

from time import process_time

from ld1828_solver import Contradiction, SearchCap
from p61851_solver import Replay, order_of
from pf1855_solver import Arcs
from pr1857_solver import anchor, arc_choices, packed, pivot, routes_for


def compact(group):
    if len(group.moved) < group.width:
        return packed(group)
    return sorted((src, dst) for src, dst in group.push.items() if src != dst)


def leading_first(paths):
    """No glyph route can return to the first row after a later row acts."""
    for path in paths:
        later = False
        for row in path.letters:
            if later and row == 0:
                return False
            later |= row != 0
    return True


def exact_first_groups(paths, n, width, tick, emit):
    assert leading_first(paths)
    count = inspected = groups_found = 0

    def a_witness(requirements, groups):
        """The first row has disappeared, so one later witness suffices."""
        tick()
        groups, pending = anchor(requirements, groups)
        if groups is None:
            return None
        if not pending:
            return groups if all(group.count() for group in groups) else None
        _, _, reverse, row, site, choices = min(pivot(path, groups) for path in pending)
        assert row != 0
        for value in sorted(choices, key=lambda val: (val != site, val)):
            src, dst = (value, site) if reverse else (site, value)
            branch = groups[row].extend(src, dst)
            if branch is None:
                continue
            result = a_witness(pending, groups[:row] + [branch] + groups[row + 1:])
            if result is not None:
                return result
        return None

    def split(requirements, groups):
        nonlocal count, inspected, groups_found
        tick()
        inspected += 1
        groups, pending = anchor(requirements, groups)
        if groups is None:
            return
        active = [path for path in pending if path.letters[0] == 0]
        if not active:
            witness = a_witness(pending, groups)
            if witness is not None:
                size = groups[0].count()
                count += size
                groups_found += 1
                emit(dict(arcs=compact(groups[0]), count=size, joint_witness=[compact(g) for g in witness[1:]]))
            return
        options = []
        for path in active:
            if len(path.letters) == 2:
                # The transfer between the two hops must land at a legal source.
                incoming = set(arc_choices(groups[path.letters[1]], path.end, True))
                allowed = tuple(dst for dst in arc_choices(groups[0], path.start, False)
                                if path.transfers[0][0][dst] in incoming)
            else:
                allowed = arc_choices(groups[0], path.start, False)
            options.append((len(allowed), path.start, allowed))
        _, site, values = min(options)
        for value in values:
            changed = groups[0].extend(site, value)
            if changed is not None:
                split(pending, [changed, *groups[1:]])

    width_rows = max(max(path.letters) for path in paths) + 1 if paths else 1
    split(paths, [Arcs(n, width) for _ in range(width_rows)])
    return count, inspected, groups_found


def project_first(packet, reset, unknown, size, stop, emit, *, width=6):
    replay = Replay(packet, reset)
    order = order_of(replay.crib, unknown)
    window = order[:size]
    cuts = replay.cuts(order)

    def tick():
        if process_time() >= stop:
            raise SearchCap

    try:
        paths = routes_for(replay, window, cuts[len(window)], packet["a"])
    except Contradiction:
        return dict(status="EXACT_MENU", window=window, count=0, groups=0,
                    paths=0, nodes=0, prefix_conflict=True, cuts=cuts[len(window)],
                    new_reads=sum(cuts[len(window)]) - sum(cuts[0]))
    if not leading_first(paths):
        return dict(status="INELIGIBLE", window=window)
    found = 0

    def pad(record):
        nonlocal found
        found += 1
        count = len(window) - 1 - len(record["joint_witness"])
        record["joint_witness"].extend([[] for _ in range(count)])
        emit(record)

    try:
        count, nodes, groups = exact_first_groups(paths, replay.n, width, tick, pad)
    except SearchCap:
        return dict(status="CPU_CAP", window=window, groups=found)
    return dict(status="EXACT_MENU", window=window, count=count, groups=groups,
                nodes=nodes, paths=len(paths), prefix_conflict=False, cuts=cuts[len(window)],
                new_reads=sum(cuts[len(window)]) - sum(cuts[0]))
