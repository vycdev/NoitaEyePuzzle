"""Exact W6 projections through known moves, with joint SAT for free rows."""

from dataclasses import dataclass
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from wd1806_oracle import exact_menu, independent_menu_size, inverse, row_paths, traces


@dataclass(frozen=True)
class Path:
    start: int
    letters: tuple
    transfers: tuple
    end: int


class Contradiction(Exception):
    """A necessary equality or permutation condition is false."""


class SearchCap(Exception):
    """The worker CPU allowance has elapsed."""


def paths(packet, q, held, free):
    """Generalize the 1806 held-frame projection to several shared free rows."""
    n, sites = packet["n"], packet["sites"]
    frame_tables = traces(packet, held)
    reset = inverse(q)
    unique = set()
    result = []
    reads = {}
    names = {}
    for text, glyphs, (states, inv) in zip(packet["crib"], packet["ciphertext"], frame_tables, strict=True):
        previous = {}
        prefix = ()
        active = [i for i, x in enumerate(text[:-1]) if x in free]
        transfers = {}
        for end, (x, glyph) in enumerate(zip(text, glyphs, strict=True)):
            # Every common history denotes the same deck, even in the shuffle.
            read = (prefix, sites[x])
            sighting = (prefix, glyph)
            if reads.setdefault(read, glyph) != glyph or names.setdefault(sighting, sites[x]) != sites[x]:
                raise Contradiction
            prefix = (*prefix, x)
            start, src = previous.get(glyph, (0, reset[glyph]))
            previous[glyph] = (end, sites[x])
            used = [i for i in active if start <= i < end]
            if not used:
                if inv[end][states[start][src]] != sites[x]:
                    raise Contradiction
                continue
            start = (inv[used[0]][states[start][src]] - 1) % n
            finish = inv[used[-1] + 1][states[end][sites[x]]]
            maps = []
            for left, right in zip(used, used[1:]):
                if (left, right) not in transfers:
                    forward = tuple((inv[right][z] - 1) % n for z in states[left + 1])
                    transfers[left, right] = (forward, tuple(inverse(forward)))
                maps.append(transfers[left, right])
            path = Path(start, tuple(text[i] for i in used), tuple(maps), finish)
            if path not in unique:
                unique.add(path)
                result.append(path)
    return result


class Anchors:
    def __init__(self, n, width, free):
        self.n, self.width = n, width
        self.push = {x: {} for x in free}
        self.pull = {x: {} for x in free}
        self.support = {x: set() for x in free}
        self.count = 0

    def bind(self, x, src, dest):
        push, pull, support = self.push[x], self.pull[x], self.support[x]
        if src in push or dest in pull:
            if push.get(src) != dest or pull.get(dest) != src:
                raise Contradiction
            return
        push[src], pull[dest] = dest, src
        self.count += 1
        if src != dest:
            support.update((src, dest))
            if len(support) > self.width:
                raise Contradiction
            if len(support) == self.width:
                for i in range(self.n):
                    if i not in support:
                        self.bind(x, i, i)

    def reduce(self, path):
        src, letters, maps, dest = path.start, path.letters, path.transfers, path.end
        left, right = 0, len(letters) - 1
        while left < right and src in self.push[letters[left]]:
            src = maps[left][0][self.push[letters[left]][src]]
            left += 1
        while left < right and dest in self.pull[letters[right]]:
            dest = maps[right - 1][1][self.pull[letters[right]][dest]]
            right -= 1
        return Path(src, letters[left:right + 1], maps[left:right], dest)

    def propagate(self, raw):
        active = raw
        prior = -1
        while prior != self.count:
            prior = self.count
            pending = {}
            for path in active:
                reduced = self.reduce(path)
                if len(reduced.letters) == 1:
                    self.bind(reduced.letters[0], reduced.start, reduced.end)
                else:
                    pending[reduced] = None
            for x, row in self.push.items():
                if len(row) == self.n - 1:
                    src = next(i for i in range(self.n) if i not in row)
                    dest = next(i for i in range(self.n) if i not in self.pull[x])
                    self.bind(x, src, dest)
            active = list(pending)
        return active

    def bounds(self):
        # Full permutation count under proved arcs, ignoring unresolved paths.
        return {x: independent_menu_size([], self.n, self.width, row) for x, row in self.push.items()}


class Joint:
    def __init__(self, anchors, active, sat):
        self.anchors = anchors
        self.n = anchors.n
        self.sat = sat
        self.ids = IDPool()
        self.edges = {}
        self.incoming = {}
        self.diag = {}
        self.active = []
        self.clauses = set()
        self.rounds = 0
        self.learned = 0
        for x in anchors.push:
            if len(anchors.push[x]) < self.n:
                self.make_row(x)
        # Short paths are exact up front, longer ones enter through valid
        # touch clauses and exact counterexample refinement.
        for path in active:
            if len(path.letters) == 2:
                self.encode_pair(path)
            else:
                self.active.append(path)
                self.touch_clauses(path)
        self.sat.set_phases([lit for lit in self.diag.values() if lit])

    def exactly_one(self, options):
        self.sat.add_clause(options)
        if len(options) >= 2:
            self.sat.append_formula(CardEnc.atmost(options, 1, vpool=self.ids,
                                                   encoding=EncType.seqcounter))

    def make_row(self, x):
        push, pull = self.anchors.push[x], self.anchors.pull[x]
        support = self.anchors.support[x]
        n = self.n
        incoming = [{} for _ in range(n)]
        edges = []
        untaken = set(range(n)) - pull.keys()
        for src in range(n):
            choices = {push[src]} if src in push else untaken - ({src} if src in support else set())
            edge = {dest: self.ids.id() for dest in sorted(choices)}
            edges.append(edge)
            self.exactly_one(list(edge.values()))
            for dest, lit in edge.items():
                incoming[dest][src] = lit
        for edge in incoming:
            self.exactly_one(list(edge.values()))
        diagonals = []
        for i in range(n):
            if i in support or (i in push and push[i] == i):
                continue
            lit = edges[i].get(i)
            assert lit is not None
            diagonals.append(-lit)
            self.diag[x, i] = lit
        cap = self.anchors.width - len(support)
        if len(diagonals) > cap:
            self.sat.append_formula(CardEnc.atmost(diagonals, cap, vpool=self.ids,
                                                   encoding=EncType.seqcounter))
        self.edges[x], self.incoming[x] = edges, incoming

    def encode_pair(self, path):
        left, right = path.letters
        forward, backward = path.transfers[0]
        first = self.edges[left][path.start]
        last = self.incoming[right][path.end]
        for meet, lit in first.items():
            other = last.get(forward[meet])
            self.sat.add_clause([-lit, other] if other else [-lit])
        for meet, lit in last.items():
            if backward[meet] not in first:
                self.sat.add_clause([-lit])

    def touch_clauses(self, path):
        """Every split needs a departure if the two default paths disagree."""
        letters, maps = path.letters, path.transfers
        front, back = [(path.start, ())], [(path.end, ())]
        left_guards, right_guards = (), ()
        src, dest = path.start, path.end
        for x, (forward, _) in zip(letters[:-1], maps, strict=True):
            lit = self.diag.get((x, src))
            push = self.anchors.push[x]
            if src in self.anchors.support[x] and src not in push:
                left_guards = None
            if lit and left_guards is not None:
                left_guards += (-lit,)
            src = forward[push.get(src, src)]
            front.append((src, left_guards))
        for x, (_, backward) in zip(reversed(letters[1:]), reversed(maps), strict=True):
            lit = self.diag.get((x, dest))
            pull = self.anchors.pull[x]
            if dest in self.anchors.support[x] and dest not in pull:
                right_guards = None
            if lit and right_guards is not None:
                right_guards += (-lit,)
            dest = backward[pull.get(dest, dest)]
            back.append((dest, right_guards))
        # Split just before each free move and compare the predicted output of
        # that move with the position reached by the suffix read backwards.
        for x, (src, left), (dest, right) in zip(letters, front, reversed(back), strict=True):
            push = self.anchors.push[x]
            if left is None or right is None or (src in self.anchors.support[x] and src not in push):
                continue
            guard = self.diag.get((x, src))
            if push.get(src, src) != dest:
                clause = tuple(sorted(set((*left, *right, *([-guard] if guard else [])))))
                if clause not in self.clauses:
                    self.sat.add_clause(list(clause))
                    self.clauses.add(clause)

    def extract(self):
        positive = {lit for lit in self.sat.get_model() if lit > 0}
        rows, signature = {}, {}
        for x, edges in self.edges.items():
            row = [next(dest for dest, lit in options.items() if lit in positive) for options in edges]
            rows[x] = row
            signature[x] = tuple(options[dest] for options, dest in zip(edges, row, strict=True)
                                 if len(options) > 1)
        return rows, signature

    def refine(self, rows):
        learned = 0
        mismatch = False
        backward_rows = {x: inverse(row) for x, row in rows.items()}
        for path in self.active:
            src = path.start
            chosen = []
            for index, x in enumerate(path.letters):
                dest = rows[x][src]
                if len(self.edges[x][src]) > 1:
                    chosen.append(-self.edges[x][src][dest])
                if index < len(path.transfers):
                    src = path.transfers[index][0][dest]
            if dest == path.end:
                continue
            mismatch = True
            forward = tuple(sorted(set(chosen)))
            # A backward trace gives an independent, often shorter conflict.
            dest = path.end
            chosen = []
            for index in reversed(range(len(path.letters))):
                x = path.letters[index]
                # The incoming literal represents the same selected arc.
                src = backward_rows[x][dest]
                if len(self.incoming[x][dest]) > 1:
                    chosen.append(-self.incoming[x][dest][src])
                if index:
                    dest = path.transfers[index - 1][1][src]
            backward = tuple(sorted(set(chosen)))
            for clause in dict.fromkeys((forward, backward)):
                if clause not in self.clauses:
                    self.sat.add_clause(list(clause))
                    self.clauses.add(clause)
                    learned += 1
        assert not mismatch or learned
        self.learned += learned
        return learned

    def query(self, stop, tick, assumptions=()):
        while process_time() < stop:
            self.sat.conf_budget(500)
            self.sat.dec_budget(8000)
            status = self.sat.solve_limited(assumptions=list(assumptions))
            self.rounds += 1
            tick()
            if status is False:
                return False
            if status is True:
                rows, signature = self.extract()
                if not self.refine(rows):
                    return rows, signature
        raise SearchCap

    def block(self, signature, gate=None):
        clause = [-lit for lit in signature]
        if gate is not None:
            clause.append(-gate)
        self.sat.add_clause(clause)


def search(packet, q, unknown, limit, budget, update, *, peel=False, width=6):
    stop = process_time() + budget - 0.10
    n = packet["n"]
    held = dict(packet["moves"])
    table = [held.get(x, list(range(n))) for x in range(packet["a"])]
    solutions = []
    bounds = {x: None for x in unknown}
    pins = {x: 0 for x in unknown}
    projections = {x: {"verified_candidates": 0, "complete": False} for x in unknown}
    forced = {}
    engine = None
    last_report = -100.0

    def result(status):
        open_rows = [x for x in unknown if x not in forced]
        return dict(status=status, rows_left=0 if status in ("SOLVED", "ENUMERATED", "ENUM_LIMIT") else len(open_rows),
                    open_rows=open_rows, anchored_arcs=pins, row_candidate_upper_bounds=bounds,
                    projections=projections, solutions=solutions, forced_rows=sorted(forced),
                    rounds=engine.rounds if engine else 0, learned=engine.learned if engine else 0)

    def tick(immediate=False):
        nonlocal last_report
        now = process_time()
        if immediate or now - last_report >= 1.0:
            update(**result("RUNNING"))
            last_report = now

    tick(True)
    try:
        raw = paths(packet, q, table, set(unknown))
        anchors = Anchors(n, width, unknown)
        active = anchors.propagate(raw)
        bounds.update(anchors.bounds())
        pins.update({x: len(row) for x, row in anchors.push.items()})
        if any(v == 0 for v in bounds.values()):
            raise Contradiction
        local_menus = {}
        if peel:
            active, local_menus = local_projections(anchors, active, stop)
            bounds.update(anchors.bounds())
            pins.update({x: len(row) for x, row in anchors.push.items()})
            for x, menu in local_menus.items():
                bounds[x] = len(menu)
        for x in unknown:
            if pins[x] == n:
                forced[x] = inverse([anchors.push[x][i] for i in range(n)])
                projections[x] = dict(verified_candidates=1, complete=True, proof="anchored arcs")
        tick(True)
        free = [x for x in unknown if x not in forced]
        if not free:
            solutions.append(forced.copy())
            return result("SOLVED" if peel else "ENUMERATED")
        if len(free) == 1:
            x = free[0]
            for y, row in forced.items():
                table[y] = row
            single = row_paths(packet, q, table, x)
            menu, complete, _, _, count = exact_menu(single, n, width, cap=limit)
            bounds[x] = count if count is not None else bounds[x]
            projections[x] = dict(verified_candidates=len(menu), complete=complete, proof="1806 single row")
            solutions.extend(forced | {x: row} for row in menu)
            if not menu:
                raise Contradiction
            if complete and len(menu) == 1:
                forced[x] = menu[0]
            return result("SOLVED" if peel else "ENUMERATED" if complete else "ENUM_LIMIT")
        with Solver(name="cadical195") as sat:
            engine = Joint(anchors, active, sat)
            if peel:
                answer = peel_search(engine, stop, tick, free, bounds, forced, projections, local_menus)
                if answer is not None:
                    solutions.append(answer)
                    return result("SOLVED")
                raise Contradiction
            seen = {x: set() for x in free}
            while len(solutions) < limit:
                match = engine.query(stop, tick)
                if match is False:
                    for x, signatures in seen.items():
                        projections[x] = dict(verified_candidates=len(signatures), complete=True)
                        bounds[x] = len(signatures)
                    return result("ENUMERATED" if solutions else "KEYLESS")
                rows, signatures = match
                solutions.append(forced | {x: inverse(row) for x, row in rows.items()})
                for x, sig in signatures.items():
                    seen[x].add(sig)
                    projections[x]["verified_candidates"] = len(seen[x])
                tick(True)
                engine.block([lit for sig in signatures.values() for lit in sig])
            return result("ENUM_LIMIT")
    except Contradiction:
        assert not solutions
        return result("KEYLESS")
    except SearchCap:
        return result("CPU_CAP")


def local_projections(anchors, active, stop):
    """Use complete lists from necessary target-only paths as safe upper sets."""
    while process_time() < stop:
        count = anchors.count
        menus = {}
        bounds = anchors.bounds()
        for x, pinned in anchors.push.items():
            if bounds[x] == 0:
                raise Contradiction
            if len(pinned) == anchors.n or bounds[x] > 16:
                continue
            constraints = [(src, (), dest) for src, dest in pinned.items()]
            constraints += [(p.start, tuple(m[0] for m in p.transfers), p.end)
                            for p in active if set(p.letters) == {x}]
            # At most 16 solutions to the row-width restriction plus pins,
            # even before applying the extra paths.
            rows, complete, _, _, _ = exact_menu(constraints, anchors.n, anchors.width, cap=17)
            assert complete
            if not rows:
                raise Contradiction
            if len(rows) == 1:
                for src, dest in enumerate(inverse(rows[0])):
                    anchors.bind(x, src, dest)
            else:
                menus[x] = rows
        if count == anchors.count:
            return active, menus
        active = anchors.propagate(active)
    raise SearchCap


def peel_search(engine, stop, tick, order, bounds, forced, projections, local_menus):
    """Project with other rows free, keeping complete menus for branching."""
    menus = {}
    for x, rows in local_menus.items():
        choices = []
        for row in rows:
            push = inverse(row)
            choices.append(tuple(options[dest] for options, dest in zip(engine.edges[x], push, strict=True)
                                 if len(options) > 1))
        menus[x] = choices

    first = None
    for target in order:
        gate = engine.ids.id()
        signatures = []
        rows = []
        projection_stop = min(stop, process_time() + 2.0)
        complete = False
        try:
            while len(rows) < 4:
                match = engine.query(projection_stop, tick, (gate,))
                if match is False:
                    complete = True
                    break
                found, signature = match
                if first is None:
                    first = found, signature
                rows.append(found[target])
                signatures.append(signature[target])
                engine.block(signature[target], gate)
        except SearchCap:
            pass
        engine.sat.add_clause([-gate])
        if complete and not rows:
            return None
        projections[target] = dict(verified_candidates=len(rows), complete=complete, proof="joint SAT")
        if complete:
            bounds[target] = len(rows)
            menus[target] = signatures
            if len(rows) == 1:
                forced[target] = inverse(rows[0])
                for lit in signatures[0]:
                    engine.sat.add_clause([lit])
                del menus[target]
        tick(True)

    def branch(open_menus, assumptions, witness):
        if not open_menus:
            return engine.query(stop, tick, assumptions) if witness is None else witness
        target = min(open_menus, key=lambda x: (len(open_menus[x]), x))
        choices = open_menus[target]
        rest = {x: menu for x, menu in open_menus.items() if x != target}
        if witness is not None:
            preferred = witness[1][target]
            assert preferred in choices
            choices = [preferred] + [choice for choice in choices if choice != preferred]
        for choice in choices:
            child = branch(rest, (*assumptions, *choice), witness)
            if child is not False:
                return child
        return False

    # An open projection remains wholly free in the backend. Complete menus
    # cover every possible choice and can be explored depth-first.
    answer = branch(menus, (), first)
    if answer is False:
        return None
    rows, _ = answer
    return forced | {x: inverse(row) for x, row in rows.items()}
