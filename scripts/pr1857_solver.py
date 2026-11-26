"""Exact first-move projection of a joint W6 prefix window."""

from dataclasses import replace
from time import process_time

from ld1828_solver import Contradiction, SearchCap, paths
from p61851_solver import Replay, order_of
from pf1855_solver import Arcs, Reasons, shared_history_conflict
from wd1806_oracle import inverse


def packed(group):
    return sorted(group.push.items())


def routes_for(replay, window, cuts, alphabet):
    # Unknown moves strictly beyond a cut never enter any glyph path.
    free = {row: i for i, row in enumerate(window)}
    packet = dict(n=replay.n, sites=replay.sites,
                  crib=[row[:c] for row, c in zip(replay.crib, cuts, strict=True)],
                  ciphertext=[row[:c] for row, c in zip(replay.cipher, cuts, strict=True)])
    identity = list(range(replay.n))
    held = [replay.pull.get(row, identity) for row in range(alphabet)]
    return tuple(replace(path, letters=tuple(free[row] for row in path.letters))
                 for path in paths(packet, replay.reset, held, free))


def contract(path, groups):
    """Push forward and pull back as far as assigned arcs permit."""
    left, right, src, dst = 0, len(path.letters) - 1, path.start, path.end
    while left < right and src in groups[path.letters[left]].push:
        src = path.transfers[left][0][groups[path.letters[left]].push[src]]
        left += 1
    while left < right and dst in groups[path.letters[right]].pull:
        dst = path.transfers[right - 1][1][groups[path.letters[right]].pull[dst]]
        right -= 1
    return replace(path, letters=path.letters[left:right + 1],
                   transfers=path.transfers[left:right], start=src, end=dst)


def difference(domain, mask, tick):
    """Disjoint arc groups for domain minus mask, in numeric arc order."""
    missing = [(x, y) for x, y in mask.push.items() if domain.push.get(x) != y]
    if not missing:
        return
    overlap = domain
    for x, y in missing:
        overlap = overlap.extend(x, y)
        if overlap is None:
            yield domain
            return
    if not overlap.count():
        yield domain
        return
    for x, y in missing:
        tick()
        if domain.push.get(x) == y:
            continue
        for dst, branch in domain.choices(x):
            if dst != y and branch.count():
                yield branch
        domain = domain.extend(x, y)


class Cover:
    """Union the projected groups without counting a first move twice."""

    def __init__(self, tick, emit):
        self.entries = []
        self.sources = {}
        self.destinations = {}
        self.directed = {}
        self.count = 0
        self.joint_groups = 0
        self.tick = tick
        self.emit = emit

    def compatible(self, group):
        candidates = (1 << len(self.entries)) - 1
        for src, dst in group.push.items():
            fixed = self.sources.get(src, 0) | self.destinations.get(dst, 0)
            candidates &= ~(fixed ^ self.directed.get((src, dst), 0))
            if not candidates:
                return
        while candidates:
            bit = candidates & -candidates
            yield self.entries[bit.bit_length() - 1]
            candidates ^= bit

    def index(self, group, size):
        bit = 1 << len(self.entries)
        self.entries.append((group, size))
        for src, dst in group.push.items():
            self.sources[src] = self.sources.get(src, 0) | bit
            self.destinations[dst] = self.destinations.get(dst, 0) | bit
            self.directed[src, dst] = self.directed.get((src, dst), 0) | bit

    def add(self, masks):
        self.joint_groups += 1
        remainder = [masks[0]]
        for prior, _ in self.compatible(masks[0]):
            remainder = [part for group in remainder for part in difference(group, prior, self.tick)]
            if not remainder:
                return
        witness = [packed(row) for row in masks[1:]]
        for group in remainder:
            size = group.count()
            self.count += size
            self.index(group, size)
            self.emit(dict(arcs=packed(group), count=size, joint_witness=witness))

    def covers(self, group):
        if not self.entries:
            return False
        size = group.count()
        if size > self.count:
            return False
        source = group.push
        remaining = size
        for other, cardinality in self.compatible(group):
            if all(source.get(x) == y for x, y in other.push.items()):
                return True
            overlap = group
            for x, y in other.push.items():
                overlap = overlap.extend(x, y)
                if overlap is None:
                    break
            if overlap is not None:
                # Intersections with already disjoint groups stay disjoint.
                remaining -= min(cardinality, overlap.count())
                if remaining == 0:
                    return True
        return False


def anchor(requirements, groups):
    """Apply single-arc equations to a fixed point; keep longer paths."""
    groups = list(groups)
    while True:
        pending = {}
        changed = False
        for path in requirements:
            path = contract(path, groups)
            if len(path.letters) != 1:
                pending[path] = None
                continue
            row = path.letters[0]
            new = groups[row].extend(path.start, path.end)
            if new is None:
                return None, ()
            changed |= new is not groups[row]
            groups[row] = new
        if not changed:
            return groups, tuple(pending)
        requirements = pending


def arc_choices(group, site, reverse):
    mapping, occupied = (group.pull, group.push) if reverse else (group.push, group.pull)
    if site in mapping:
        return (mapping[site],)
    return tuple(candidate for candidate in range(group.n)
                 if candidate not in occupied
                 and ((candidate == site and site not in group.moved)
                      or (candidate != site and len(group.moved | {site, candidate}) <= group.width)))


def pivot(path, groups):
    first, last = path.letters[0], path.letters[-1]
    outgoing = arc_choices(groups[first], path.start, False)
    incoming = arc_choices(groups[last], path.end, True)
    if len(path.letters) == 2:
        # For two hops, the intermediate transfer must match both chosen arcs.
        fwd, back = path.transfers[0]
        good = set(incoming)
        outgoing = tuple(x for x in outgoing if fwd[x] in good)
        incoming = tuple(fwd[x] for x in outgoing)
        assert set(outgoing) == {back[x] for x in incoming}
    left = (len(outgoing), first != 0, False, first, path.start, outgoing)
    right = (len(incoming), last != 0, True, last, path.end, tuple(sorted(incoming)))
    return min(left, right)


def solve(replay, window, cuts, alphabet, width, tick, emit=lambda _: None):
    cover = Cover(tick, emit)
    nodes = 0
    try:
        requirements = routes_for(replay, window, cuts, alphabet)
    except Contradiction:
        return cover, dict(paths=0, nodes=0, prefix_conflict=True)

    def visit(requirements, groups):
        nonlocal nodes
        tick()
        nodes += 1
        groups, pending = anchor(requirements, groups)
        if groups is None or cover.covers(groups[0]):
            return
        if not pending:
            if all(group.count() for group in groups):
                cover.add(groups)
            return
        # Prefer the smallest route split; breaks ties toward the projected row.
        _, _, reverse, row, site, choices = min(pivot(path, groups) for path in pending)
        for candidate in choices:
            src, dst = (candidate, site) if reverse else (site, candidate)
            branch = groups[row].extend(src, dst)
            if branch is not None:
                child = groups.copy()
                child[row] = branch
                visit(pending, child)
                if row and cover.covers(groups[0]):
                    return

    visit(requirements, [Arcs(replay.n, width) for _ in window])
    return cover, dict(paths=len(requirements), nodes=nodes, prefix_conflict=False)


def compile_groups(replay, window, cuts, alphabet, width, tick, emit, stop, upper):
    """Find a witness outside the current cover and keep only its observed arcs."""
    from pf1855_refute import Refuter

    cover = Cover(tick, emit)
    try:
        requirements = routes_for(replay, window, cuts, alphabet)
    except Contradiction:
        return cover, dict(paths=0, nodes=0, prefix_conflict=True)
    prefix = dict(n=replay.n, a=alphabet, sites=replay.sites, moves=list(replay.pull.items()),
                  crib=[row[:c] for row, c in zip(replay.crib, cuts, strict=True)],
                  ciphertext=[row[:c] for row, c in zip(replay.cipher, cuts, strict=True)])
    assert width == 6
    refuter = Refuter(prefix, replay.reset, window, stop)
    try:
        while not refuter.refutes([], window[0], [], exact=True):
            tick()
            witness = [refuter.witness[row] for row in window]
            assert refuter.witness is not None
            groups = [Arcs(replay.n, width) for _ in window]
            for path in requirements:
                src = path.start
                for i, row in enumerate(path.letters):
                    dst = witness[row][src]
                    groups[row] = groups[row].extend(src, dst)
                    assert groups[row] is not None
                    if i < len(path.transfers):
                        src = path.transfers[i][0][dst]
                assert dst == path.end
            count_before = cover.count
            cover.add(groups)
            assert cover.count > count_before
            if upper is not None:
                assert cover.count <= upper
                if cover.count == upper:
                    break
            clause = []
            for src, dst in groups[0].push.items():
                if src == dst and len(groups[0].moved) == width:
                    continue  # The W6 support bound already implies this arc.
                literals = refuter.allowed(window[0], src, (dst,))
                assert len(literals) == 1
                if literals != [None]:
                    clause.append(-literals[0])
            refuter.witness = None
            refuter.sat.add_clause(clause)
        return cover, dict(paths=len(requirements), nodes=cover.joint_groups,
                           prefix_conflict=False, prefix_sat_queries=refuter.queries)
    finally:
        refuter.close()


def project(replay, window, cuts, alphabet, width, tick, emit, stop, symbolic, upper=None):
    if symbolic and len(window) > 1:
        return compile_groups(replay, window, cuts, alphabet, width, tick, emit, stop, upper)
    return solve(replay, window, cuts, alphabet, width, tick, emit)


def menu(packet, reset, unknown, size, stop, emit, *, width=6, symbolic=True, upper=None):
    replay = Replay(packet, reset)
    order = order_of(replay.crib, unknown)
    window = order[:size]
    cuts = replay.cuts(order)

    def tick():
        if process_time() >= stop:
            raise SearchCap

    try:
        cover, stats = project(replay, window, cuts[len(window)], packet["a"], width, tick, emit, stop, symbolic, upper)
    except SearchCap:
        return dict(status="CPU_CAP", window=window)
    return dict(status="EXACT_MENU", window=window, count=cover.count,
                groups=len(cover.entries), joint_groups=cover.joint_groups,
                cuts=cuts[len(window)], new_reads=sum(cuts[len(window)]) - sum(cuts[0]), **stats)


def peel(packet, reset, unknown, size, stop, log, *, width=6, limit=10**6):
    from pf1855_refute import Refuter

    replay = Replay(packet, reset)
    order = order_of(replay.crib, unknown)
    cuts = replay.cuts(order)
    reasons = Reasons(log)
    stats = [dict(row=row, max_menu=0, calls=0, visited=0, nodes=0, oversized=0) for row in order]
    refuter = None
    max_settled = 0
    blocked = False

    def tick():
        if process_time() >= stop:
            raise SearchCap

    def visit(depth):
        nonlocal refuter, max_settled, blocked
        tick()
        max_settled = max(depth, max_settled)
        if depth == len(order):
            assert not replay.check(list(map(len, replay.crib)))
            return [(row, replay.pull[row]) for row in order]
        row, stats_here = order[depth], stats[depth]
        stop_at = min(depth + size, len(order))
        window = order[depth:stop_at]
        cover, details = project(replay, window, cuts[stop_at], packet["a"], width, tick, lambda _: None, stop, True)
        stats_here["calls"] += 1
        stats_here["nodes"] += details["nodes"]
        stats_here["max_menu"] = max(stats_here["max_menu"], cover.count)
        if cover.count >= limit:
            stats_here["oversized"] += 1
            blocked = True
            return None
        if cover.entries and refuter is None:
            refuter = Refuter(packet, reset, order, stop)
        opened = [(x, replay.pull[x]) for x in order[:depth]]
        for group, _ in cover.entries:
            selected = packed(group)

            def prune(part, choice=None):
                tick()
                arcs = packed(part)
                if not refuter.refutes(opened, row, arcs, choice):
                    return False
                reasons.add(dict(kind="global_query", row=row, arcs=arcs, choice=choice),
                            level=depth, opened=opened, family=selected)
                return True

            if prune(group):
                continue
            for push in group.completions(tick, prune):
                replay.set_row(row, inverse(push))
                assert not replay.check(cuts[depth + 1])
                stats_here["visited"] += 1
                result = visit(depth + 1)
                replay.release(row)
                if result is not None:
                    return result
        return None

    try:
        conflict = shared_history_conflict(replay)
        if conflict:
            return dict(status="KEYLESS", shared_history=conflict)
        solution = visit(0)
        status = "SOLVED" if solution is not None else "WINDOW_LIMIT" if blocked else "KEYLESS"
    except SearchCap:
        solution, status = None, "CPU_CAP"
    finally:
        if refuter:
            refuter.close()
    state = dict(status=status, order=order, branches=stats, max_settled=max_settled,
                 lazy_refutations=reasons.receipt(), global_queries=refuter.queries if refuter else 0)
    return state if solution is None else state | {"solution": solution}
