"""Exact W6 menus from readable prefixes, with replayable lazy rejection."""

from bisect import bisect_left
from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from time import process_time

from ld1828_solver import SearchCap
from p61851_solver import Replay, order_of
from wd1806_oracle import independent_menu_size, inverse


@dataclass(frozen=True)
class Route:
    # Messages and clocks are zero-based. -1 means the reset position.
    witness: tuple
    source: int
    maps: tuple
    dest: int


class Arcs:
    def __init__(self, n, width, push=None, pull=None, moved=None):
        self.n, self.width = n, width
        self.push = {} if push is None else push
        self.pull = {} if pull is None else pull
        self.moved = frozenset() if moved is None else moved

    def extend(self, source, dest):
        if source in self.push or dest in self.pull:
            return self if self.push.get(source) == dest else None
        if source == dest:
            if source in self.moved:
                return None
            moved = self.moved
        else:
            moved = self.moved | {source, dest}
            if len(moved) > self.width:
                return None
        push = self.push | {source: dest}
        pull = self.pull | {dest: source}
        if len(moved) == self.width:
            fixed = {i: i for i in range(self.n) if i not in moved}
            push.update(fixed)
            pull.update(fixed)
        return Arcs(self.n, self.width, push, pull, moved)

    def count(self):
        return independent_menu_size([], self.n, self.width, self.push)

    def choices(self, source):
        for dest in range(self.n):
            option = self.extend(source, dest)
            if option is not None:
                yield dest, option

    def completions(self, tick, prune=None):
        tick()
        if len(self.push) == self.n:
            yield [self.push[i] for i in range(self.n)]
            return
        source = next(i for i in range(self.n) if i not in self.push)
        choices = list(self.choices(source))
        if prune is None:
            for _, option in choices:
                yield from option.completions(tick)
            return

        def split(options):
            tick()
            if not options:
                return
            if len(options) > 1 and prune(self, (source, [dest for dest, _ in options])):
                return
            if len(options) == 1:
                _, option = options[0]
                if len(choices) == 1 or not prune(option):
                    yield from option.completions(tick, prune)
                return
            middle = len(options) // 2
            yield from split(options[:middle])
            yield from split(options[middle:])

        yield from split(choices)

    def rank(self, target):
        """Zero-based lexicographic rank among this partial map's completions."""
        if any(target[i] != v for i, v in self.push.items()):
            return None
        branch = self
        rank = 0
        for source, actual in enumerate(target):
            if source in branch.push:
                continue
            for dest, option in branch.choices(source):
                if dest == actual:
                    branch = option
                    break
                if dest > actual:
                    return None
                rank += option.count()
            else:
                return None
        return rank


def routes(replay, target, cuts):
    """Constrain consecutive sightings using only intervening readable moves."""
    n = replay.n
    required, fixed_conflicts = {}, []
    for m, (text, glyphs, cut) in enumerate(zip(replay.crib, replay.cipher, cuts, strict=True)):
        prior = {}
        uses = [i for i in range(cut - 1) if text[i] == target]
        blocked = -1
        between = {}

        def forward(site, start, end):
            for x in text[start:end]:
                site = replay.push[x][(site - 1) % n]
            return site

        def backward(site, start, end):
            for x in reversed(text[start:end]):
                site = (replay.pull[x][site] + 1) % n
            return site

        for end in range(cut):
            glyph = glyphs[end]
            last = prior.get(glyph, -1)
            prior[glyph] = end
            if end and text[end - 1] != target and text[end - 1] not in replay.push:
                blocked = end - 1
            start = max(last, 0)
            if start <= blocked:
                continue
            site = replay.reset_site[glyph] if last < 0 else replay.sites[text[last]]
            reader = replay.sites[text[end]]
            first = bisect_left(uses, start)
            stop = bisect_left(uses, end)
            witness = (m, last, end, glyph)
            if first == stop:
                actual = forward(site, start, end)
                if actual != reader:
                    fixed_conflicts.append(dict(witness=witness, expected=reader, actual=actual, arcs=[]))
                continue
            events = uses[first:stop]
            maps = []
            for left, right in zip(events, events[1:]):
                if (left, right) not in between:
                    move = tuple((forward(i, left + 1, right) - 1) % n for i in range(n))
                    between[left, right] = (move, tuple(inverse(move)))
                maps.append(between[left, right])
            source = (forward(site, start, events[0]) - 1) % n
            dest = backward(reader, events[-1] + 1, end)
            required.setdefault((source, tuple(maps), dest), witness)
    return [Route(witness, *route) for route, witness in required.items()], fixed_conflicts


def reduce(route, arcs):
    # Contract the bound ends of a glyph's path before branching on an arc.
    left, right = 0, len(route.maps)
    source, dest = route.source, route.dest
    while left < right and source in arcs.push:
        source = route.maps[left][0][arcs.push[source]]
        left += 1
    while left < right and dest in arcs.pull:
        dest = route.maps[right - 1][1][arcs.pull[dest]]
        right -= 1
    return right - left, source, dest


def partition(requirements, arcs, tick, reject):
    """Disjoint partial permutations whose every completion satisfies the paths."""
    while True:
        tick()
        pending = []
        before = len(arcs.push)
        for route in requirements:
            gaps, source, dest = reduce(route, arcs)
            if not gaps:
                bound = arcs.extend(source, dest)
                if bound is None:
                    reject(dict(witness=route.witness, required_arc=(source, dest),
                                arcs=sorted(arcs.push.items())))
                    return
                arcs = bound
            else:
                pending.append((gaps, source, dest, route))
        if not pending:
            if arcs.count():
                yield arcs
            return
        requirements = [entry[-1] for entry in pending]
        if len(arcs.push) == before:
            break
    _, source, _, _ = min(pending, key=lambda entry: entry[:3])
    for _, option in arcs.choices(source):
        yield from partition(requirements, option, tick, reject)


def shared_history_conflict(replay):
    """A common update history has one permutation, regardless of its key."""
    glyph_at, site_of = {}, {}
    for m, (text, glyphs) in enumerate(zip(replay.crib, replay.cipher, strict=True)):
        history = ()
        for i, (row, glyph) in enumerate(zip(text, glyphs, strict=True)):
            read = replay.sites[row]
            observed_glyph, old_m = glyph_at.setdefault((history, read), (glyph, m))
            observed_site, prior_m = site_of.setdefault((history, glyph), (read, m))
            if observed_glyph != glyph:
                return dict(kind="shared_history_site", clock=i, messages=[old_m, m],
                            site=read, glyphs=[observed_glyph, glyph], updates=history)
            if observed_site != read:
                return dict(kind="shared_history_glyph", clock=i, messages=[prior_m, m],
                            sites=[observed_site, read], glyph=glyph, updates=history)
            history += (row,)
    return None


class Reasons:
    """Record representative contradictions and hash the reproducible stream."""
    def __init__(self, emit):
        self.emit = emit
        self.count = 0
        self.samples = []
        self.digest = sha256()

    def add(self, reason, *, level, opened, family):
        row = dict(level=level, opened=opened, family=family, **reason)
        line = (dumps(row, separators=(",", ":"), sort_keys=True) + "\n").encode()
        self.digest.update(line)
        self.emit(line)
        self.count += 1
        if len(self.samples) < 12:
            self.samples.append(row)

    def receipt(self):
        return dict(count=self.count, sha256=self.digest.hexdigest(), samples=self.samples)


def first_menu(packet, reset, unknown, stop, emit, *, width=6):
    start = process_time()
    order = order_of(packet["crib"], unknown)
    replay = Replay(packet, reset)
    cuts = replay.cuts(order)
    target = order[0]

    def tick():
        if process_time() >= stop:
            raise SearchCap

    requirements, conflicts = routes(replay, target, cuts[1])
    count = families = 0
    try:
        if not conflicts:
            for family in partition(requirements, Arcs(replay.n, width), tick, lambda _: None):
                size = family.count()
                emit(dict(arcs=sorted(family.push.items()), count=size))
                count += size
                families += 1
        status = "EXACT_MENU"
    except SearchCap:
        status = "CPU_CAP"
    return dict(status=status, row=target, order=order, count=count, families=families,
                path_count=len(requirements), fixed_conflicts=conflicts,
                before_cuts=cuts[0], after_cuts=cuts[1],
                extension_reads=sum(cuts[1]) - sum(cuts[0]),
                internal_cpu_seconds=process_time() - start)


def search(packet, reset, unknown, stop, update, *, width=6, emit=None, reject_log=lambda _: None,
           whole_message_refutations=False):
    """Enumerate each prefix menu exactly; test global routes after selection."""
    replay = Replay(packet, reset)
    order = order_of(replay.crib, unknown)
    cuts = replay.cuts(order)
    end = list(map(len, replay.crib))
    stats = [dict(row=row, families=0, visited=0, candidates_covered=0, menu_complete=False)
             for row in order]
    reasons = Reasons(reject_log)
    max_settled = 0
    last_report = -100.0
    refuter = None

    def state(status):
        return dict(status=status, order=order, max_settled=max_settled, branches=stats,
                    lazy_refutations=reasons.receipt(),
                    global_queries=refuter.queries if refuter else 0,
                    global_query_unknown=refuter.unresolved if refuter else 0,
                    prefix_cells_by_depth=list(map(sum, cuts)))

    def tick():
        nonlocal last_report
        now = process_time()
        if now >= stop:
            raise SearchCap
        if now - last_report >= 2:
            update(state("RUNNING"))
            last_report = now

    def visit(level):
        nonlocal max_settled, refuter
        tick()
        max_settled = max(level, max_settled)
        if level == len(order):
            failures = replay.check(end)
            if failures:
                for message, clock in failures:
                    reasons.add(dict(kind="full_replay", message=message, clock=clock),
                                level=level, opened=sorted(replay.pull.items()), family=[])
                return None
            answer = [(row, replay.pull[row]) for row in order]
            if emit is None:
                return answer
            emit(answer)
            return None
        row, ledger = order[level], stats[level]
        required, mismatches = routes(replay, row, cuts[level + 1])
        if mismatches:
            for reason in mismatches:
                reasons.add(dict(kind="fixed_prefix", **reason), level=level,
                            opened=[(x, replay.pull[x]) for x in order[:level]], family=[])
            return None

        later = None
        families = partition(required, Arcs(replay.n, width), tick, lambda _: None)
        for family in families:
            ledger["families"] += 1
            ledger["candidates_covered"] += family.count()
            opened = [(x, replay.pull[x]) for x in order[:level]]
            selected = sorted(family.push.items())

            def reject(reason):
                reasons.add({"kind": "global_route"} | reason, level=level,
                            opened=opened, family=selected)

            if later is None:
                conflict = shared_history_conflict(replay)
                if conflict:
                    reject(conflict | {"kind": "global_history"})
                    return None
                later, fixed = routes(replay, row, end)
                if fixed:
                    for reason in fixed:
                        reject(reason)
                    return None
            if whole_message_refutations and refuter is None:
                from pf1855_refute import Refuter

                refuter = Refuter(packet, reset, order, stop)

            def prune(arcs, choice=None):
                tick()
                assignments = sorted(arcs.push.items())
                if not refuter.refutes(opened, row, assignments, choice):
                    return False
                reject(dict(kind="global_query", row=row, arcs=assignments, choice=choice))
                return True

            for qualified in partition(later, family, tick, reject):
                if refuter and prune(qualified):
                    continue
                for push in qualified.completions(tick, prune if refuter else None):
                    ledger["visited"] += 1
                    replay.set_row(row, inverse(push))
                    assert not replay.check(cuts[level + 1])
                    result = visit(level + 1)
                    replay.release(row)
                    if result is not None:
                        return result
        ledger["menu_complete"] = True
        return None

    try:
        solution = visit(0)
        if solution is not None:
            return state("SOLVED") | dict(solution=solution)
        return state("KEYLESS" if emit is None else "ENUMERATED")
    except SearchCap:
        return state("CPU_CAP")
    finally:
        if refuter:
            refuter.close()
