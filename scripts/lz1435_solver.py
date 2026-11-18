"""Catalogue-free exact SAT for synthetic L1249 practice messages."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import resource
import sys
import time

from pysat.solvers import Cadical300

from cn1420_pool import MeteredFormula, NativeCounts, ProjectedModel
from nm1399_run import legal_row, physical
from sc1409_replay_io import parse, read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, Permutation
from sc1409_sat import FixedValues

# Each pair is (destination endpoint, source endpoint) after the cyclic advance.
ROUTES = ((), ((0, 1), (1, 2), (2, 0)), ((0, 1), (1, 0), (2, 3), (3, 2)))
ACTIVE = (0, 3, 4)
SEED = 1435


def now():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def bits_of(index, width):
    return tuple(TRUE if index & (1 << bit) else FALSE for bit in range(width))


def select(literals, model):
    return next(index for index, lit in enumerate(literals) if lit in model)


def equal(formula, guard, left, right):
    for a, b in zip(left, right, strict=True):
        formula.equality(guard, a, b)


@dataclass
class Slots:
    types: tuple
    endpoints: tuple

    @classmethod
    def fixed(cls, row):
        n = len(row)
        changed = [site for site, old in enumerate(row) if old != site]
        if len(changed) == 3:
            a = changed[0]
            b = row[a]
            values = [a, b, row[b], n]
            kind = 1
        elif len(changed) == 4:
            a = changed[0]
            b = row[a]
            c = min(set(changed) - {a, b})
            values = [a, b, c, row[c]]
            kind = 2
        else:
            assert not changed
            kind, values = 0, [n] * 4
        return cls(tuple(TRUE if i == kind else FALSE for i in range(3)),
                   tuple(tuple(TRUE if p == value else FALSE for p in range(n + 1))
                         for value in values))

    @classmethod
    def variable(cls, formula, n):
        types = tuple(formula.fresh() for _ in ACTIVE)
        formula.exactly_one(types)
        endpoints = tuple(tuple(formula.fresh() for _ in range(n + 1)) for _ in range(4))
        for i, slot in enumerate(endpoints):
            formula.exactly_one(slot)
            for literal, active in zip(types, ACTIVE, strict=True):
                formula.add(-literal, -slot[n] if i < active else slot[n])
        return cls(types, endpoints)

    def impose_legal(self, formula, case, letter, masks=None):
        n = case.n
        for left, right in combinations(self.endpoints, 2):
            for a, b in zip(left[:n], right[:n], strict=True):
                formula.add(-a, -b)

        # Both active forms start at their least site. Two swaps additionally
        # put the smaller endpoint first within the second pair.
        for kind, pairs in ((1, ((0, 1), (0, 2))), (2, ((0, 1), (0, 2), (2, 3)))):
            for i, j in pairs:
                left, right = self.endpoints[i], self.endpoints[j]
                for p in range(1, n):
                    for q in range(p):
                        formula.add(-self.types[kind], -left[p], -right[q])

        # Require each row's observed-reader destination to remain outside
        # every reader, as in the frozen physical legality check.
        repeat_site = (case.readers[letter] - 1) % n
        if masks is None:
            masks = [(1 << n) - 1] * n
        masks = list(masks)
        for site in case.readers:
            masks[site] &= ~(1 << repeat_site)
        for site, allowed in enumerate(masks):
            if not allowed & (1 << site):
                formula.add(*(slot[site] for slot in self.endpoints))
        for mode, pairs in enumerate(ROUTES):
            for dst, src in pairs:
                for site, allowed in enumerate(masks):
                    forbidden = ((1 << n) - 1) ^ allowed
                    while forbidden:
                        bit = forbidden & -forbidden
                        forbidden -= bit
                        formula.add(-self.types[mode], -self.endpoints[dst][site],
                                    -self.endpoints[src][bit.bit_length() - 1])

    def decode(self, model, n):
        kind = select(self.types, model)
        positions = [select(slot, model) for slot in self.endpoints[:ACTIVE[kind]]]
        row = list(range(n))
        for dst, src in ROUTES[kind]:
            row[positions[dst]] = positions[src]
        return row


class Puzzle:
    def __init__(self, formula, case, root=None):
        self.f, self.case = formula, case
        self.n = n = case.n
        self.width = (n - 1).bit_length()
        self.glyph_bits = [bits_of(g, self.width) for g in range(n)]
        self.paths = []
        self.known = {}
        self.letters = {}
        self.decks = {}
        self.topology = Counter()
        masks = root["root_domains"] if root else None
        names = (masks[case.a*n:(case.a+1)*n] if masks else [(1 << n) - 1] * n)
        for site, glyph in case.names.items():
            names[site] &= 1 << glyph
        self.options = {(): names}
        self.moves = []
        self.active = {}
        self.fixed_rows = []
        self.slot_bits = {}
        with self.f.section("key"):
            self.names = Permutation(self.f, names)
            for x in range(case.a):
                # Root exports index the pre-advance source site. Slot
                # variables index the already advanced deck.
                row_domain = [(mask >> 1) | ((mask & 1) << (n-1))
                              for mask in masks[x*n:(x+1)*n]] if masks else None
                row = case.moves.get(x)
                if x == 0 and row is None:
                    row = list(range(n))
                if row is None and row_domain and all(m.bit_count() == 1 for m in row_domain):
                    row = [m.bit_length() - 1 for m in row_domain]
                if row is not None:
                    legal = legal_row(row, n, case.readers, x)
                    if row_domain:
                        legal &= all(mask & (1 << p) != 0 for mask, p in zip(row_domain, row, strict=True))
                    if not legal:
                        self.f.add()
                        row = list(range(n))
                    slots = Slots.fixed(row)
                else:
                    slots = Slots.variable(self.f, n)
                    slots.impose_legal(self.f, case, x, row_domain)
                    self.f.phases.append(slots.types[0])
                self.moves.append(slots)
                self.fixed_rows.append(row)
            self.decks[()] = [self.names.bits(False, p) for p in range(n)]
        self.set_up_paths(masks)
        with self.f.section("anchored_intervals"):
            self.add_anchors()

    def set_up_paths(self, masks):
        seen = {(): ()}
        state = 1
        for cipher, crib in zip(self.case.ciphertext, self.case.crib, strict=True):
            path = [()]
            for glyph, letter in zip(cipher, crib, strict=True):
                path.append(path[-1] + (glyph,))
                if letter is not None:
                    known = self.known.setdefault(path[-1], letter)
                    if known != letter:
                        self.f.add()
            self.paths.append(path)
            # Match the frozen root export's pre-deduplicated known-text order.
            if masks:
                length = next((i for i, x in enumerate(crib) if x is None), len(crib))
                text = ()
                for i, letter in enumerate(crib[:max(0, length-1)]):
                    text += (letter,)
                    old = seen.get(text)
                    edge = path[i+1]
                    if old is not None:
                        if old != edge:
                            self.f.add()
                        continue
                    seen[text] = edge
                    at = (self.case.a + state) * self.n
                    domain = masks[at:at+self.n]
                    assert len(domain) == self.n
                    if edge in self.options:
                        domain = [l & r for l, r in zip(domain, self.options[edge], strict=True)]
                    self.options[edge] = domain
                    state += 1
        if masks:
            assert len(masks) == (self.case.a + state) * self.n
        # These singleton domains also work without a frozen root export.
        for edge, x in self.known.items():
            site, glyph = self.case.readers[x], edge[-1]
            domain = self.options.setdefault(edge[:-1], [(1 << self.n) - 1] * self.n)
            domain[site] &= 1 << glyph

    def add_anchors(self):
        """A path differing from pure advance must touch an active endpoint."""
        n, readers = self.n, self.case.readers
        for cipher, crib in zip(self.case.ciphertext, self.case.crib, strict=True):
            last = {}
            for i, (glyph, x) in enumerate(zip(cipher, crib, strict=True)):
                if x is None:
                    last.clear()
                    continue
                if glyph in last:
                    j = last[glyph]
                    distance = i-j
                    start, finish = readers[crib[j]], readers[x]
                    if (start - distance) % n != finish:
                        for origin in (start, finish + distance):
                            choices = {}
                            for t in range(j, i):
                                site = (origin - (t-j) - 1) % n
                                x = crib[t]
                                choices[self.active_sites(self.moves[x], x)[site]] = None
                            self.f.add(*choices)
                last[glyph] = i

    def emit(self, edge):
        source = self.decks[edge[:-1]]
        glyph = self.glyph_bits[edge[-1]]
        if edge in self.known:
            choices = {self.known[edge]: TRUE}
        else:
            available = self.options.get(edge[:-1])
            options = [x for x, p in enumerate(self.case.readers)
                       if not available or available[p] & (1 << edge[-1])]
            choices = {x: TRUE if len(options) == 1 else self.f.fresh() for x in options}
            self.f.exactly_one(tuple(choices.values()))
        for x, guard in choices.items():
            equal(self.f, guard, source[self.case.readers[x]], glyph)
        self.letters[edge] = choices
        self.topology["emissions"] += 1

    def next_bits(self, edge):
        f = self.f
        deck = []
        for mask in self.options.get(edge, [(1 << self.n)-1] * self.n):
            if not mask:
                f.add()
                deck.append(self.glyph_bits[0])
                continue
            if mask.bit_count() == 1:
                deck.append(self.glyph_bits[mask.bit_length()-1])
                continue
            cell = tuple(f.fresh() for _ in range(self.width))
            # Transition preserves glyph bijectivity and therefore range.
            for g, bits in enumerate(self.glyph_bits):
                if not mask & (1 << g):
                    f.add(*(lit if check == FALSE else -lit for lit, check in zip(cell, bits, strict=True)))
            deck.append(cell)
        return deck

    def narrow_existing(self, edge, deck):
        # Fixed routes alias input wires. Preserve any supplied unary masks.
        for mask, cell in zip(self.options.get(edge, []), deck):
            for g, bits in enumerate(self.glyph_bits):
                if not mask & (1 << g):
                    self.f.add(*(lit if check == FALSE else -lit for lit, check in zip(cell, bits, strict=True)))

    def binary_slots(self, x):
        if x not in self.slot_bits:
            self.slot_bits[x] = [self.f.bits(dict(enumerate(row)), self.n.bit_length())
                                 for row in self.moves[x].endpoints]
        return self.slot_bits[x]

    def mux(self, choices):
        f = self.f
        n = self.n
        result = Slots.variable(f, n)
        for x, guard in choices.items():
            equal(f, guard, result.types, self.moves[x].types)
        for index, local in enumerate(result.endpoints):
            code = f.bits(dict(enumerate(local)), n.bit_length())
            for x, guard in choices.items():
                equal(f, guard, code, self.binary_slots(x)[index])
        self.topology["suffix_muxes"] += 1
        return result

    def active_sites(self, slots, letter=None):
        if letter is not None and letter in self.active:
            return self.active[letter]
        result = []
        for p in range(self.n):
            guards = [slot[p] for slot in slots.endpoints]
            if TRUE in guards:
                active = TRUE
            elif all(g == FALSE for g in guards):
                active = FALSE
            else:
                active = self.f.fresh()
                self.f.add(-active, *guards)
                for guard in guards:
                    self.f.add(-guard, active)
            result.append(active)
        if letter is not None:
            self.active[letter] = result
        return result

    def transport(self, edge):
        f, n = self.f, self.n
        before = self.decks[edge[:-1]]
        advanced = [before[(p+1) % n] for p in range(n)]
        choices = self.letters[edge]
        if len(choices) == 1:
            x = next(iter(choices))
            row = self.fixed_rows[x]
            if row is not None:
                result = [advanced[old] for old in row]
                self.narrow_existing(edge, result)
                self.decks[edge] = result
                self.topology["fixed_links"] += 1
                return
            slots = self.moves[x]
            active = self.active_sites(slots, x)
        else:
            slots = self.mux(choices)
            active = self.active_sites(slots)
        after = self.next_bits(edge)
        old = [tuple(f.fresh() for _ in range(self.width)) for _ in range(4)]
        new = [tuple(f.fresh() for _ in range(self.width)) for _ in range(4)]
        for mode, pairs in enumerate(ROUTES):
            for dst, src in pairs:
                equal(f, slots.types[mode], new[dst], old[src])
        for p, (left, right) in enumerate(zip(advanced, after, strict=True)):
            guards = [slot[p] for slot in slots.endpoints]
            equal(f, -active[p], left, right)
            for i, guard in enumerate(guards):
                equal(f, guard, left, old[i])
                equal(f, guard, right, new[i])
        self.decks[edge] = after
        self.topology["factored_links"] += 1

    def extend(self, path, count):
        for edge in path[1:count+1]:
            if edge in self.letters:
                continue
            parent = edge[:-1]
            if parent not in self.decks:
                with self.f.section("known_transport" if parent in self.known else "suffix_transport"):
                    self.transport(parent)
            with self.f.section("emissions"):
                self.emit(edge)

    def prepare(self, mode):
        for path, crib in zip(self.paths, self.case.crib, strict=True):
            count = len(crib)
            if mode == "demand":
                count = min(count, 1 + max((i+1 for i, x in enumerate(crib) if x is not None), default=0))
            self.extend(path, count)

    def candidate(self, model):
        n = self.n
        names = self.names.selected(model)
        rows = [fixed if fixed is not None else slot.decode(model, n)
                for slot, fixed in zip(self.moves, self.fixed_rows, strict=True)]
        return dict(q=names, T=rows)

    def trace(self, key, model):
        n, case = self.n, self.case
        read_at = dict(zip(case.readers, range(case.a), strict=True))
        text, failures = [], []
        for path, crib in zip(self.paths, case.crib, strict=True):
            deck, line = key["q"], []
            for i, edge in enumerate(path[1:]):
                x = next((r for p, r in read_at.items() if deck[p] == edge[-1]), None)
                if x is None or (crib[i] is not None and x != crib[i]):
                    assert edge not in self.letters, "encoded emission disagrees with replay"
                    failures.append((path, i+1))
                    break
                if edge in self.letters:
                    assert self.letters[edge][x] in model
                line.append(x)
                deck = [deck[(site+1) % n] for site in key["T"][x]]
            text.append(line)
        return text, failures

    def block_text(self, text):
        guards = set()
        for path, line in zip(self.paths, text, strict=True):
            guards.update(self.letters[edge][x] for edge, x in zip(path[1:], line, strict=True))
        self.f.add(*(-lit for lit in sorted(guards) if lit != TRUE))

    def key_block(self, key, model):
        lits = [self.names.forward[p][g] for p, g in enumerate(key["q"])]
        for x, slots in enumerate(self.moves):
            if self.fixed_rows[x] is None:
                lits.append(slots.types[select(slots.types, model)])
                lits.extend(slot[select(slot, model)] for slot in slots.endpoints)
        return [-lit for lit in lits if lit != TRUE]


def solve(case, output, seconds, limit, mode, root=None):
    start = now()
    deadline = start + seconds
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        f = MeteredFormula(solver)
        puzzle = Puzzle(f, case, root)
        puzzle.prepare(mode)
        solver.set_phases(f.phases)
        fixed = FixedValues(solver)
        model, native = ProjectedModel(fixed), NativeCounts(fixed)
        initial = f.counts()
        build_elapsed = now() - start
        status, rounds, models = "CAPPED", 0, 0
        certificate_pool = []
        deepest = [0] * len(case.ciphertext)

        def snapshot():
            write(output, dict(status=status, initial_cnf=initial, current_cnf=f.counts(),
                               families=f.family_counts(), topology=dict(puzzle.topology),
                               native_clauses=native.counts(), build_and_root_seconds=build_elapsed,
                               solver_startup_seconds=0, lazy_rounds=rounds, complete_sat_models=models,
                               deepest_model_replay_by_message=deepest, sat=solver.accum_stats(),
                               certificates=certificate_pool, elapsed=now()-start,
                               peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
            return now()

        last = snapshot()
        while now() < deadline:
            solver.conf_budget(160)
            solver.dec_budget(max(12000, f.variables * 2))
            result = solver.solve_limited()
            if result is False:
                status = "EXHAUSTED" if certificate_pool else "UNSAT"
                break
            if result is True:
                models += 1
                key = puzzle.candidate(model)
                text, failures = puzzle.trace(key, model)
                deepest[:] = [max(a, len(b)) for a, b in zip(deepest, text, strict=True)]
                if failures:
                    assert mode == "demand"
                    rounds += 1
                    for path, count in failures:
                        puzzle.extend(path, count)
                else:
                    physical(case.packet(), key, text, case.names, case.moves)
                    key["plaintext"] = text
                    if now() > deadline:
                        break
                    certificate_pool.append(dict(witness=key, text_sha256=text_hash(text),
                                                 seconds=now()-start, peak_rss_bytes=resource.getrusage(
                                                     resource.RUSAGE_SELF).ru_maxrss))
                    last = snapshot()
                    if limit and len(certificate_pool) >= limit:
                        status = "TEXT_LIMIT"
                        break
                    if mode == "keys":
                        f.add(*puzzle.key_block(key, model))
                    else:
                        # Full paths make text blocking independent of key choice.
                        for path in puzzle.paths:
                            puzzle.extend(path, len(path)-1)
                        puzzle.block_text(text)
            if now() - last >= 4:
                last = snapshot()
        snapshot()


if __name__ == "__main__":
    method, source, output, cap, limit, mode, *root_path = sys.argv[1:]
    assert method == "solve" and mode in {"full", "demand", "keys"}
    root = read(root_path[0]) if root_path else None
    assert root is None or root["status"] == "ROOT_COMPLETE"
    solve(parse(source), Path(output), float(cap), int(limit), mode, root)
