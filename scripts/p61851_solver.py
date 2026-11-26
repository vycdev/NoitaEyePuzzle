"""Peel W6 move rows in first-use order with exact practice-prefix replay."""

from time import process_time

from pysat.solvers import Solver

from ld1828_solver import Anchors, Contradiction, Joint, SearchCap, paths
from wd1806_oracle import inverse


class Projection(Joint):
    """Necessary route constraints, queried for the current row only."""

    def __init__(self, anchors, active, sat):
        super().__init__(anchors, active, sat)
        self.triples = 0
        for path in self.active:
            if len(path.letters) == 3:
                self.encode_triple(path)
                self.triples += 1

    def encode_triple(self, path):
        left, center, right = path.letters
        forward = path.transfers[0][0]
        backward = path.transfers[1][1]
        for outgoing, first in self.edges[left][path.start].items():
            middle = self.edges[center][forward[outgoing]]
            for incoming, last in self.incoming[right][path.end].items():
                route = middle.get(backward[incoming])
                self.sat.add_clause([-first, -last, route] if route else [-first, -last])

    def candidate(self, target, assumptions, tick, stop):
        while process_time() < stop:
            self.sat.conf_budget(500)
            self.sat.dec_budget(8000)
            status = self.sat.solve_limited(assumptions=assumptions)
            self.rounds += 1
            tick()
            if status is False:
                return None
            if status is True:
                selected = {lit for lit in self.sat.get_model() if lit > 0}
                edges = self.edges[target]
                push = [next(dst for dst, lit in options.items() if lit in selected) for options in edges]
                moved = [src for src, dst in enumerate(push) if src != dst]
                signature = moved if len(moved) == self.anchors.width else range(self.n)
                return inverse(push), [edges[src][push[src]] for src in signature if len(edges[src]) > 1]
        raise SearchCap

    def chosen_arc(self, row, source, dest):
        if row in self.edges:
            choices = self.edges[row][source]
            if len(choices) > 1:
                return choices[dest]
        return None

    def reject(self, literals):
        clause = tuple(sorted(-lit for lit in set(literals) if lit is not None))
        if clause not in self.clauses:
            self.clauses.add(clause)
            self.sat.add_clause(list(clause))
            self.learned += 1


class Replay:
    def __init__(self, packet, reset):
        self.n = packet["n"]
        self.sites = packet["sites"]
        self.crib = packet["crib"]
        self.cipher = packet["ciphertext"]
        self.reset = reset
        self.reset_site = inverse(reset)
        self.earlier = []
        for message in self.cipher:
            last = {}
            earlier = []
            for index, glyph in enumerate(message):
                earlier.append(last.get(glyph))
                last[glyph] = index
            self.earlier.append(earlier)
        self.pull, self.push, self.moved = {}, {}, {}
        for row, pull in packet["moves"]:
            self.set_row(row, pull)

    def set_row(self, row, pull):
        self.pull[row] = pull
        self.push[row] = inverse(pull)
        self.moved[row] = [(to, src) for to, src in enumerate(pull) if to != src]

    def release(self, row):
        del self.pull[row], self.push[row], self.moved[row]

    def cuts(self, order):
        opened = set(self.pull)
        cuts = []
        for row in [None, *order]:
            opened.add(row)
            cuts.append([next((i + 1 for i, x in enumerate(message) if x not in opened), len(message))
                         for message in self.crib])
        return cuts

    def check(self, cuts):
        """Replay all readable cells in each prefix, including its last read."""
        failures = []
        n, sites = self.n, self.sites
        for m, end in enumerate(cuts):
            deck = self.reset.copy()
            offset = 0
            for i in range(end):
                row = self.crib[m][i]
                site = sites[row]
                if deck[(site + offset) % n] != self.cipher[m][i]:
                    failures.append((m, i))
                if i + 1 == end:
                    break
                offset = (offset + 1) % n
                changes = [(to, deck[(src + offset) % n]) for to, src in self.moved[row]]
                for to, glyph in changes:
                    deck[(to + offset) % n] = glyph
        return failures

    def route_conflicts(self, projection, failure):
        """Use the previous sighting and reset to learn the two failed routes."""
        m, end = failure
        text = self.crib[m]
        previous = self.earlier[m][end]
        target = self.sites[text[end]]
        first = 0 if previous is None else previous
        initial = self.reset_site[self.cipher[m][end]] if previous is None else self.sites[text[previous]]

        route = []
        pos = initial
        for row in text[first:end]:
            source = (pos - 1) % self.n
            pos = self.push[row][source]
            route.append(projection.chosen_arc(row, source, pos))
        if pos != target:
            projection.reject(route)
            route = []
            pos = target
            for row in reversed(text[first:end]):
                source = self.pull[row][pos]
                route.append(projection.chosen_arc(row, source, pos))
                pos = (source + 1) % self.n
            assert pos != initial
            projection.reject(route)


def order_of(crib, unknown):
    remaining = set(unknown)
    order = []
    for i in range(max(map(len, crib))):
        for message in crib:
            if i + 1 < len(message) and message[i] in remaining:
                row = message[i]
                remaining.remove(row)
                order.append(row)
    return order + sorted(remaining)


def setup_projection(packet, q, order, width, stop):
    n = packet["n"]
    held = dict(packet["moves"])
    identity = list(range(n))
    table = [held.get(row, identity) for row in range(packet["a"])]
    free = order.copy()
    forced = {}
    while True:
        if process_time() >= stop:
            raise SearchCap
        anchors = Anchors(n, width, free)
        active = anchors.propagate(paths(packet, q, table, set(free)))
        complete = [row for row in free if len(anchors.push[row]) == n]
        if not complete:
            return anchors, active, forced
        for row in complete:
            forced[row] = table[row] = inverse([anchors.push[row][src] for src in range(n)])
            free.remove(row)


def search(packet, q, unknown, stop, update, *, width=6, emit=None):
    """Find one replay, or emit every replay when supplied an enumerator callback."""
    order = order_of(packet["crib"], unknown)
    replay = Replay(packet, q)
    cuts = replay.cuts(order)
    projection = None
    forced = {}
    branch = {row: dict(candidates=0, rejected_prefix=0, prefix_passes=0, exhausted=0) for row in order}
    prefix_sizes = [sum(depth) for depth in cuts]
    depth = max_settled = 0
    best_cells = 0
    last_report = -100.0

    def state(status):
        return dict(status=status, order=order, branches=branch, max_settled=max_settled,
                    stall_row=order[depth] if depth < len(order) else None, best_prefix_cells=best_cells,
                    prefix_cells_by_depth=prefix_sizes, pinned_full_rows=sorted(forced),
                    projection_queries=projection.rounds if projection else 0,
                    learned_clauses=projection.learned if projection else 0,
                    encoded_triples=projection.triples if projection else 0)

    def tick(immediate=False):
        nonlocal last_report
        now = process_time()
        if now >= stop:
            raise SearchCap
        if immediate or now - last_report >= 2.0:
            update(state("RUNNING"))
            last_report = now

    def visit(level, assumptions):
        nonlocal depth, max_settled, best_cells
        depth = level
        max_settled = max(max_settled, level)
        best_cells = max(best_cells, prefix_sizes[level])
        tick()
        if level == len(order):
            solution = [(row, replay.pull[row]) for row in order]
            if emit is None:
                return solution
            emit(solution)
            return None

        row = order[level]
        stats = branch[row]
        while True:
            depth = level
            tick()
            match = (forced[row], []) if row in forced else projection.candidate(row, assumptions, tick, stop)
            if match is None:
                stats["exhausted"] += 1
                return None
            pull, signature = match
            stats["candidates"] += 1
            replay.set_row(row, pull)
            failures = replay.check(cuts[level + 1])
            if failures:
                stats["rejected_prefix"] += 1
                before = projection.learned
                for failure in failures:
                    replay.route_conflicts(projection, failure)
                assert projection.learned > before
            else:
                stats["prefix_passes"] += 1
                answer = visit(level + 1, assumptions + signature)
                if answer is not None:
                    return answer
            replay.release(row)
            if row in forced:
                stats["exhausted"] += 1
                return None
            # All suffixes of this branch are now exhausted, or its prefix failed.
            projection.reject(assumptions + signature)

    try:
        tick(True)
        if replay.check(cuts[0]):
            raise Contradiction
        anchors, active, forced = setup_projection(packet, q, order, width, stop)
        with Solver(name="cadical195") as sat:
            projection = Projection(anchors, active, sat)
            answer = visit(0, [])
            if answer is not None:
                return state("SOLVED") | {"solution": answer}
            return state("KEYLESS" if emit is None else "ENUMERATED")
    except Contradiction:
        return state("KEYLESS")
    except SearchCap:
        return state("CPU_CAP")
