"""Exact short-window constraints for a fixed L1249 reader bank.

Rows have an unrestricted choice of sites. In clock-adjusted coordinates a
pure advance leaves a card in place. A nontrivial row permutes three or four
chosen sites at that clock. The only externally supplied arrays are the
letters, glyphs and the candidate reader bank.
"""
from collections import defaultdict
from itertools import combinations
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from nj1775_model import separated
from sp1788_paths import observations
from jl1778_outer import reset_contradiction
from jl1778_signal import shared_depth


TRUE = 1


class Budget(Exception):
    """The bank remains unresolved after the CPU allowance."""


class Circuit:
    def __init__(self, sat):
        self.sat = sat
        self.vars = 1
        self.clauses = 0
        self.clause(TRUE)

    def new(self):
        self.vars += 1
        return self.vars

    def clause(self, *terms):
        if TRUE in terms and self.clauses:
            return
        self.sat.add_clause([t for t in terms if t != -TRUE])
        self.clauses += 1

    def conjunction(self, *terms):
        if -TRUE in terms:
            return -TRUE
        nontrivial = tuple(dict.fromkeys(t for t in terms if t != TRUE))
        if len(nontrivial) < 2:
            return nontrivial[0] if nontrivial else TRUE
        if any(-t in nontrivial for t in nontrivial):
            return -TRUE
        literal = self.new()
        for term in nontrivial:
            self.clause(-literal, term)
        self.clause(literal, *(-term for term in nontrivial))
        return literal

    def disjunction(self, *terms):
        return -self.conjunction(*(-t for t in terms))

    def xor(self, first, second):
        if first == second:
            return -TRUE
        if first == -second:
            return TRUE
        if abs(first) == TRUE:
            return -second if first == TRUE else second
        if abs(second) == TRUE:
            return -first if second == TRUE else first
        out = self.new()
        self.clause(first, second, -out)
        self.clause(-first, -second, -out)
        self.clause(-first, second, out)
        self.clause(first, -second, out)
        return out

    def equal(self, first, second):
        return self.conjunction(*(-self.xor(a, b) for a, b in zip(first, second, strict=True)))

    def equal_if(self, test, first, second):
        if test == -TRUE:
            return
        for a, b in zip(first, second, strict=True):
            if a != b:
                self.clause(-test, -a, b)
                self.clause(-test, a, -b)

    def less(self, first, second):
        answer = -TRUE
        for a, b in zip(first, second, strict=True):
            answer = self.disjunction(self.conjunction(-a, b),
                                      self.conjunction(-self.xor(a, b), answer))
        return answer

    def at_least(self, bits, bound):
        answer = TRUE
        for i, bit in enumerate(bits):
            if bound & (1 << i):
                answer = self.conjunction(bit, answer)
            else:
                answer = self.disjunction(bit, answer)
        return answer

    def add_wrapped(self, bits, number):
        out = []
        carry = -TRUE
        for i, bit in enumerate(bits):
            pair = self.xor(bit, carry)
            if number & (1 << i):
                out.append(-pair)
                carry = self.disjunction(bit, carry)
            else:
                out.append(pair)
                carry = self.conjunction(bit, carry)
        return tuple(out)


THREE = (1, 2, 0)
THREE_INV = (2, 0, 1)
DOUBLE = (1, 0, 3, 2)


class Rows:
    def __init__(self, circuit, n, letters):
        self.c = circuit
        self.n, self.width = n, (n - 1).bit_length()
        self.kinds = {}
        self.pins = {}
        self.shifted = {}
        self.edges = {}
        self.hits = {}
        self.locates = {}
        self.active = {}
        self.transition_cache = {}
        for letter in sorted(set(letters) - {0}):
            triple = circuit.new() if n >= 3 else -TRUE
            double = circuit.new() if n >= 4 else -TRUE
            circuit.clause(-triple, -double)
            activity = circuit.disjunction(triple, double)
            pins = tuple(self.variable() for _ in range(4))
            for i, j in combinations(range(4), 2):
                active_pair = activity if j < 3 else double
                if i == 0 or (i, j) == (2, 3):
                    # Rotate a triple or relabel the two swaps to put the
                    # least moved site first. Order the second swap as well.
                    circuit.clause(-active_pair, circuit.less(pins[i], pins[j]))
                else:
                    circuit.clause(-active_pair, -circuit.equal(pins[i], pins[j]))
            zero = self.constant(0)
            for i, pin in enumerate(pins):
                circuit.equal_if(-(activity if i < 3 else double), pin, zero)
            self.kinds[letter] = triple, double
            self.pins[letter] = pins
            self.active[letter] = activity

    def constant(self, value):
        return tuple(TRUE if value & (1 << i) else -TRUE for i in range(self.width))

    def variable(self):
        bits = tuple(self.c.new() for _ in range(self.width))
        if self.n < 1 << self.width:
            self.c.clause(-self.c.at_least(bits, self.n))
        return bits

    def shift(self, bits, clock):
        if not clock:
            return bits
        c = self.c
        wrapped = c.at_least(bits, self.n - clock)
        out = tuple(c.new() for _ in bits)
        c.equal_if(wrapped, out, c.add_wrapped(bits, clock - self.n))
        c.equal_if(-wrapped, out, c.add_wrapped(bits, clock))
        return out

    def locate(self, letter, site):
        key = letter, site
        if key not in self.locates:
            pos = self.constant(site)
            self.locates[key] = tuple(self.c.equal(pin, pos) for pin in self.pins[letter])
        return self.locates[key]

    def hit(self, letter, site):
        if not letter:
            return -TRUE
        key = letter, site
        if key not in self.hits:
            c = self.c
            a, b, v, d = self.locate(letter, site)
            self.hits[key] = c.disjunction(c.conjunction(self.active[letter], c.disjunction(a, b, v)),
                                           c.conjunction(self.kinds[letter][1], d))
        return self.hits[key]

    def edge(self, letter, source, dest):
        if source == dest:
            return -self.hit(letter, source)
        if not letter:
            return -TRUE
        key = letter, source, dest
        if key not in self.edges:
            c = self.c
            start, finish = self.locate(letter, source), self.locate(letter, dest)
            self.edges[key] = c.disjunction(*(
                c.conjunction(kind, start[i], finish[j])
                for kind, mapping in zip(self.kinds[letter], (THREE, DOUBLE), strict=True)
                for i, j in enumerate(mapping)
            ))
        return self.edges[key]

    def bound_known_support(self):
        grouped = defaultdict(list)
        for (letter, _site), value in self.hits.items():
            grouped[letter].append(value)
        for literals in grouped.values():
            if len(literals) <= 4:
                continue
            cnf = CardEnc.atmost(lits=literals, bound=4, top_id=self.c.vars,
                                 encoding=EncType.seqcounter)
            self.c.vars = cnf.nv
            for clause in cnf.clauses:
                self.c.clause(*clause)

    def transition(self, pos, letter, clock, direction):
        if not letter:
            return pos
        key = pos, letter, clock % self.n, direction
        if key in self.transition_cache:
            return self.transition_cache[key]
        _, _, tick, _ = key
        c = self.c
        if (letter, tick) not in self.shifted:
            self.shifted[letter, tick] = tuple(self.shift(pin, tick) for pin in self.pins[letter])
        pins = self.shifted[letter, tick]
        if all(abs(bit) == TRUE for bit in pos):
            value = sum((bit == TRUE) << i for i, bit in enumerate(pos))
            equal = self.locate(letter, (value - tick) % self.n)
        else:
            equal = tuple(c.equal(pos, pin) for pin in pins)
        result = tuple(c.new() for _ in pos)
        cases = []
        for kind, mapping in zip(self.kinds[letter], (THREE if direction > 0 else THREE_INV, DOUBLE), strict=True):
            for i, j in enumerate(mapping):
                test = c.conjunction(kind, equal[i])
                c.equal_if(test, result, pins[j])
                cases.append(test)
        c.equal_if(-c.disjunction(*cases), result, pos)
        self.transition_cache[key] = result
        return result

    def physical_rows(self, model, alphabet):
        values = set(model)
        identity = list(range(self.n))
        forward = [identity.copy() for _ in range(alphabet)]
        for letter, kinds in self.kinds.items():
            for kind, mapping in zip(kinds, (THREE, DOUBLE), strict=True):
                if kind not in values:
                    continue
                locations = [sum((bit in values) << i for i, bit in enumerate(pin))
                             for pin in self.pins[letter]]
                for src, dst in enumerate(mapping):
                    forward[letter][locations[src]] = locations[dst]
        return [sorted(range(self.n), key=row.__getitem__) for row in forward]


class Histories:
    def __init__(self, packet):
        self.text = packet["crib"]
        self.cipher = packet["ciphertext"]
        self.obs = observations(packet)
        self.depth = [[shared_depth(left, right) for right in self.text] for left in self.text]

    def route(self, first, last):
        m, t, _, _ = first
        k, u, _, _ = last
        common = min(t, u, self.depth[m][k])
        back = [(self.text[m][i], i + 1, -1) for i in range(t - 1, common - 1, -1) if self.text[m][i]]
        fore = [(self.text[k][i], i + 1, 1) for i in range(common, u) if self.text[k][i]]
        return tuple(back + fore)

    def distance(self, first, last):
        m, t, _, _ = first
        k, u, _, _ = last
        return t + u - 2 * min(t, u, self.depth[m][k])

    def short_pairs(self, horizon):
        for first, last in combinations(self.obs, 2):
            if self.distance(first, last) <= horizon:
                yield first, last, self.route(first, last)


def complete_reset(history, physical, bank, n):
    """Infer reset labels by physical deck replay, independently of the SAT circuit."""
    position_of_glyph, glyph_at_position = {}, {}
    conflicts = set()
    for m, message in enumerate(history.text):
        deck = list(range(n))
        for t, (x, glyph) in enumerate(zip(message, history.cipher[m], strict=True)):
            spot = deck[bank[x]]
            obs = (m, t, x, glyph)
            for table, index, field in ((position_of_glyph, glyph, 0), (glyph_at_position, spot, 1)):
                previous = table.setdefault(index, (spot, glyph, obs))
                if previous[field] != (spot, glyph)[field]:
                    conflicts.add(tuple(sorted((previous[2], obs))))
            deck = [deck[(old + 1) % n] for old in physical[x]]
    if conflicts:
        return None, conflicts
    reset = [None] * n
    for spot, glyph, _ in position_of_glyph.values():
        reset[spot] = glyph
    remaining = iter(sorted(set(range(n)) - position_of_glyph.keys()))
    return [next(remaining) if g is None else g for g in reset], conflicts


def read_position(obs, bank, n):
    return (bank[obs[2]] + obs[1]) % n


def split_clauses(rows, first, last, hops, sites):
    """Necessary support and edge constraints at every possible single-hop cut."""
    n, c = rows.n, rows.c
    left, right = (read_position(obs, sites, n) for obs in (first, last))
    equal = first[3] == last[3]
    if not hops:
        if equal != (left == right):
            c.clause()
        return
    incoming = [rows.hit(k, (left - t) % n) for k, t, _ in hops]
    outgoing = [rows.hit(k, (right - t) % n) for k, t, _ in hops]
    if equal != (left == right):
        c.clause(*dict.fromkeys(incoming))
        if left != right:
            c.clause(*dict.fromkeys(outgoing))
    for i, (letter, clock, direction) in enumerate(hops):
        a, b = (left - clock) % n, (right - clock) % n
        edge = rows.edge(letter, a, b) if direction > 0 else rows.edge(letter, b, a)
        c.clause(*dict.fromkeys(incoming[:i] + outgoing[i + 1:] + [edge if equal else -edge]))


def exact_path(rows, first, last, hops, sites):
    """The two observations refer to one card iff the composed path joins them."""
    n = rows.n
    left, right = (rows.constant(read_position(obs, sites, n)) for obs in (first, last))
    middle = (len(hops) + 1) // 2
    for letter, tick, direction in hops[:middle]:
        left = rows.transition(left, letter, tick, direction)
    for letter, tick, direction in reversed(hops[middle:]):
        right = rows.transition(right, letter, tick, -direction)
    joined = rows.c.equal(left, right)
    rows.c.clause(joined if first[3] == last[3] else -joined)


def exact_prefix(rows, history, bank, window, deadline):
    """Link all supplied observations in the opening windows to one reset."""
    root = {}
    routes = {}
    for m, t, letter, glyph in history.obs:
        if t >= window:
            continue
        if process_time() >= deadline:
            raise Budget
        pos = rows.constant((bank[letter] + t) % rows.n)
        for i in range(t - 1, -1, -1):
            x = history.text[m][i]
            if x:
                pos = rows.transition(pos, x, i + 1, -1)
        if glyph not in root:
            root[glyph] = pos
        else:
            rows.c.clause(rows.c.equal(root[glyph], pos))
        routes[m, t] = pos
    for left, right in combinations(root.values(), 2):
        if process_time() >= deadline:
            raise Budget
        rows.c.clause(-rows.c.equal(left, right))
    return len(routes)


def limited(solver, deadline):
    while process_time() < deadline:
        solver.conf_budget(256)
        verdict = solver.solve_limited()
        if verdict is not None:
            return verdict
    raise Budget


def test_window(packet, bank, n, window, cpu):
    """Decide the opening windows, allowing a cap and a complete shared reset."""
    started = process_time()
    history = Histories(packet)
    with Cadical195() as sat:
        rows = Rows(Circuit(sat), n, (x for body in history.text for x in body))
        exact_prefix(rows, history, bank, window, started + cpu)
        result = limited(sat, started + cpu)
        return result, rows.physical_rows(sat.get_model(), len(bank)) if result else None


def support_possible(pairs, bank, n, deadline):
    """Fast relaxation using only the sites that each move can touch."""
    with Cadical195() as sat:
        c = Circuit(sat)
        sites = defaultdict(dict)

        def hit(letter, site):
            group = sites[letter]
            if site not in group:
                group[site] = c.new()
            return group[site]

        for left, right, hops in pairs:
            a = read_position(left, bank, n)
            b = read_position(right, bank, n)
            equal = left[3] == right[3]
            if not hops:
                if equal != (a == b):
                    return False
                continue
            if a != b and not equal:
                continue
            first = [hit(letter, (a - t) % n) for letter, t, _ in hops]
            if a == b:
                if not equal:
                    c.clause(*first)
                else:
                    for i, value in enumerate(first):
                        c.clause(-value, *first[:i], *first[i + 1:])
            else:
                last = [hit(letter, (b - t) % n) for letter, t, _ in hops]
                for i in range(len(hops) + 1):
                    c.clause(*first[:i], *last[i:])
            if process_time() >= deadline:
                raise Budget
        for group in sites.values():
            if len(group) > 4:
                cnf = CardEnc.atmost(list(group.values()), bound=4, top_id=c.vars,
                                     encoding=EncType.seqcounter)
                c.vars = cnf.nv
                for clause in cnf.clauses:
                    c.clause(*clause)
        return limited(sat, deadline)


def classify(packet, bank, *, window, horizon, cap, learned=12, exact_moves=4, short=None):
    """Use a window test and certify a whole-prefix witness when one is found."""
    started = process_time()
    result = solve_bank(packet, bank, window, horizon, started + cap, learned, exact_moves, short)
    return result | {"cpu_seconds": process_time() - started}


def solve_bank(packet, bank, window, horizon, deadline, learned, exact_moves, short):
    n = packet.get("n", 83)
    if len(bank) != packet["a"] or any(not 0 <= p < n for p in bank) or not separated(bank, n):
        return dict(status="REJECTED", phase="reader-geometry")
    if (contradiction := reset_contradiction(packet)) is not None:
        return dict(status="REJECTED", phase="common-reset", witness=contradiction)
    history = Histories(packet)
    short = tuple(history.short_pairs(horizon)) if short is None else short
    try:
        if not support_possible(short, bank, n, min(deadline, process_time() + .11)):
            return dict(status="REJECTED", phase="support")
    except Budget:
        pass
    full_cut = max(map(len, history.text))
    added = set()
    rounds = 0
    longest = 0
    phase = "short-path"
    window_sat = False
    with Cadical195() as sat:
        rows = Rows(Circuit(sat), n, (x for body in history.text for x in body))
        try:
            # The whole-prefix cut constraints are necessary, even outside the
            # exact opening windows. The interval set depends only on lengths.
            for first, last, hops in short:
                left, right = (read_position(o, bank, n) for o in (first, last))
                equal = first[3] == last[3]
                if len(hops) <= 1 or equal != (left == right):
                    split_clauses(rows, first, last, hops, bank)
                    if 1 < len(hops) <= exact_moves:
                        exact_path(rows, first, last, hops, bank)
                        added.add((first, last))
                if process_time() > deadline:
                    raise Budget
            rows.bound_known_support()
            phase = "window"
            exact_prefix(rows, history, bank, min(window, full_cut), deadline)
            while limited(sat, deadline):
                physical = rows.physical_rows(sat.get_model(), len(bank))
                reset, conflicts = complete_reset(history, physical, bank, n)
                if reset is not None:
                    return dict(status="CONSISTENT", phase=phase, rounds=rounds, rows=physical,
                                reset=reset, longest_learned_path=longest, window_sat=True)
                assert window < full_cut, "An exact whole-prefix model must replay"
                window_sat = True
                phase = "completion"
                routes = [(pair, history.route(*pair)) for pair in conflicts - added]
                ranked = sorted((len(route), pair, route) for pair, route in routes)
                assert ranked and len(routes) == len(conflicts), (
                    "A reported SAT model violates a previously encoded path"
                )
                for _, pair, route in ranked[:learned]:
                    exact_path(rows, *pair, route, bank)
                    added.add(pair)
                    longest = max(longest, history.distance(*pair))
                rounds += 1
            status = "REJECTED"
        except Budget:
            status = "CAPPED"
        return dict(status=status, phase=phase, rounds=rounds, window_sat=window_sat, paths=len(added),
                    variables=rows.c.vars, clauses=rows.c.clauses, longest_learned_path=longest)
