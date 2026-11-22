"""Exact W4 prefix search through individual card positions in a shared tree."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys

from cg1426_pool import MeteredFormula, ProjectedModel
from fm1577_common import awake, legal, read, replay, write
from fm1577_encoding import assumptions, keys
from lg1603_worker import restrict
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE, members
from sc1409_sat import FixedValues, SEED

INITIAL_GLYPHS = 16
DIRECT_WIDTH = 8


class PrefixTree:
    """A node denotes the state before the next known letter is emitted."""
    def __init__(self, packet):
        self.n, self.a, self.readers = packet['n'], packet['a'], packet['sites']
        assert len(self.readers) == self.a == len(set(self.readers))
        self.parents = [None]
        self.sights = [{}]
        self.by_glyph = defaultdict(dict)
        self.conflict = None
        branches = {}
        for body, (text, cipher) in enumerate(zip(packet['crib'], packet['ciphertext'], strict=True)):
            node = 0
            for t, (letter, glyph) in enumerate(zip(text, cipher, strict=True)):
                slot = self.readers[letter]
                previous = self.sights[node].setdefault(slot, glyph)
                previous_slot = self.by_glyph[glyph].setdefault(node, slot)
                if previous != glyph or previous_slot != slot:
                    self.conflict = dict(body=body, offset=t, state=node, reader=slot,
                                         glyph=glyph, previous_glyph=previous,
                                         previous_reader_of_glyph=previous_slot)
                if t + 1 < len(text):
                    edge = (node, letter)
                    if edge not in branches:
                        branches[edge] = len(self.parents)
                        self.parents.append(edge)
                        self.sights.append({})
                    node = branches[edge]
        self.paths = {}
        for glyph, sightings in self.by_glyph.items():
            reached = {0}
            for node in sightings:
                while node not in reached:
                    reached.add(node)
                    node = self.parents[node][0]
            self.paths[glyph] = sorted(reached)
        self.rank = sorted(self.paths, key=self.priority)

    def priority(self, glyph):
        sightings = self.by_glyph[glyph]
        short = 0
        for node, finish in sightings.items():
            for gap in range(1, 5):
                if not node:
                    break
                node = self.parents[node][0]
                if node in sightings:
                    short += (sightings[node] - gap) % self.n != finish
                    break
        return -short, -len(sightings), len(self.paths[glyph]), glyph

    def key_domains(self, packet):
        """Only use implications true of every legal prefix key."""
        n, full = self.n, (1 << self.n) - 1
        root = [full] * n
        rows = [[full] * n for _ in self.readers]  # indexed by new site, masks of old sites
        for slot, glyph in [*packet['names'], *self.sights[0].items()]:
            for other in range(n):
                root[other] &= (1 << glyph) if other == slot else ~(1 << glyph)
        for letter, row in packet['moves']:
            assert legal(row, letter, self.readers, 'W4', n)
            rows[letter] = [1 << ((old + 1) % n) for old in row]
        for child, (parent, letter) in enumerate(self.parents[1:], 1):
            row = rows[letter]
            for origin, glyph in self.sights[parent].items():
                for dest, after in self.sights[child].items():
                    row[dest] &= (1 << origin) if glyph == after else ~(1 << origin)
        return [domain for row in rows for domain in row] + root


@dataclass
class Position:
    choices: dict


class DisplacedSites:
    """Canonical source slots and their images in the unadvanced row."""

    def __init__(self, formula, move):
        n = len(move.forward)
        self.diagonal = [move.forward[(s + 1) % n].get(s, FALSE) for s in range(n)]
        possible = [s for s, diagonal in enumerate(self.diagonal) if diagonal != TRUE]
        self.slots = []
        count = min(4, len(possible))
        for k in range(count):
            unused = formula.fresh()
            # Slot k needs k smaller displaced sites if it is occupied.
            sources = {s: formula.fresh() for s in possible[k:]}
            destinations = {s: formula.fresh() for s in possible}
            formula.exactly_one([unused, *sources.values()])
            formula.exactly_one([unused, *destinations.values()])
            if k:
                previous, _, empty = self.slots[-1]
                formula.add(-empty, unused)
                for s, source in previous.items():
                    for t, following in sources.items():
                        if t <= s:
                            formula.add(-source, -following)
            self.slots.append((sources, destinations, unused))
        for s in possible:
            diagonal = self.diagonal[s]
            formula.add(diagonal, *(sources[s] for sources, _, _ in self.slots if s in sources))
            for sources, destinations, _ in self.slots:
                formula.add(-sources.get(s, FALSE), -diagonal)
                formula.add(-destinations[s], -diagonal)
        for sources, destinations, _ in self.slots:
            for s, source in sources.items():
                for t, arc in move.forward[(s + 1) % n].items():
                    formula.add(-source, -arc, destinations.get(t, FALSE))
            for t, destination in destinations.items():
                for old, arc in move.inverse[t].items():
                    formula.add(-destination, -arc, sources.get((old - 1) % n, FALSE))


def wide_link(formula, left, right, move, shared):
    """Advance p to s=p-1, then push through the inverse of the row's pull."""
    if move not in shared:
        with formula.section('wide_shared'):
            shared[move] = DisplacedSites(formula, move)
    row = shared[move]
    n = len(row.diagonal)
    with formula.section('wide_local'):
        hits = [formula.fresh() for _ in row.slots]
        formula.amo(hits)
        for hit, (_, _, unused) in zip(hits, row.slots, strict=True):
            formula.add(-hit, -unused)
        for before, after, reverse in ((left, right, False), (right, left, True)):
            for site, position in before.choices.items():
                s = site if reverse else (site - 1) % n
                other = (s + 1) % n if reverse else s
                diagonal = row.diagonal[s]
                formula.add(-position, -diagonal, after.choices.get(other, FALSE))
                formula.add(-position, diagonal, *hits)
                for hit, slot in zip(hits, row.slots, strict=True):
                    selected = slot[reverse].get(s, FALSE)
                    formula.equality(position, hit, selected)


def link(formula, left, right, move, shared, metrics):
    """Transport one card. The reverse clauses are redundant for complete keys."""
    if min(len(left.choices), len(right.choices)) <= DIRECT_WIDTH:
        metrics['direct_edges'] += 1
        for before, after, arcs in ((left, right, move.forward), (right, left, move.inverse)):
            for site, position in before.choices.items():
                support = []
                for other, edge in arcs[site].items():
                    if other in after.choices:
                        support.append(edge)
                        formula.add(-position, -edge, after.choices[other])
                formula.add(-position, *support)
        return
    metrics['sparse_edges'] += 1
    wide_link(formula, left, right, move, shared)


class Trajectories:
    def __init__(self, solver, packet):
        self.packet = packet
        tree = self.tree = PrefixTree(packet)
        self.n, self.a, self.readers = tree.n, tree.a, tree.readers
        self.displaced = {}
        self.formula = MeteredFormula(solver)
        self.tracked = {}
        domains = tree.key_domains(packet)
        self.root_empty = tree.conflict is not None or not all(domains)
        if self.root_empty:
            self.formula.add()
            return
        self.names, self.moves = keys(self.formula, self, domains, 'W4')
        self.out_masks = [[sum(1 << s for s in arcs) for arcs in move.forward] for move in self.moves]
        self.in_masks = [[sum(1 << s for s in arcs) for arcs in move.inverse] for move in self.moves]

    def domains(self, glyph):
        tree, nodes = self.tree, self.tree.paths[glyph]
        sightings = tree.by_glyph[glyph]
        masks = {node: (1 << sightings[node]) if node in sightings else
                 ((1 << self.n) - 1) ^ sum(1 << slot for slot in tree.sights[node]) for node in nodes}
        masks[0] &= sum(1 << slot for slot in self.names.inverse[glyph])
        for node in reversed(nodes[1:]):
            parent, letter = tree.parents[node]
            masks[parent] &= sum(1 << slot for slot in members(masks[parent])
                                 if self.out_masks[letter][slot] & masks[node])
        for node in nodes[1:]:
            parent, letter = tree.parents[node]
            masks[node] &= sum(1 << slot for slot in members(masks[node])
                               if self.in_masks[letter][slot] & masks[parent])
        return masks

    def add(self, glyph):
        assert glyph not in self.tracked
        formula, tree = self.formula, self.tree
        before = formula.counts()
        domains = self.domains(glyph)
        count = Counter(positions=len(domains), fixed=sum(d.bit_count() == 1 for d in domains.values()),
                        sightings=len(tree.by_glyph[glyph]))
        if not all(domains.values()):
            formula.add()
        else:
            root = self.names.inverse[glyph]
            for slot, literal in root.items():
                if not (1 << slot) & domains[0]:
                    formula.add(-literal)
            positions = {0: Position({slot: root[slot] for slot in members(domains[0])})}
            for node, domain in domains.items():
                if not node:
                    continue
                slots = list(members(domain))
                lits = {slot: TRUE if len(slots) == 1 else formula.fresh() for slot in slots}
                if len(slots) > 1:
                    formula.exactly_one(list(lits.values()))
                positions[node] = Position(lits)
                parent, letter = tree.parents[node]
                link(formula, positions[parent], positions[node], self.moves[letter], self.displaced, count)
        self.tracked[glyph] = dict(count) | {k: v - before[k] for k, v in formula.counts().items()}

    def candidate(self, values):
        return dict(q=self.names.selected(values),
                    T=[[(old - 1) % self.n for old in move.selected(values, inverse=True)]
                       for move in self.moves], plaintext=self.packet['crib'])

    def key_literals(self, key):
        return list(dict.fromkeys(lit for lit in assumptions(self, key['q'], key['T']) if lit != TRUE))


def mismatches(packet, key):
    """Pull full decks independently of the position model, through every body."""
    q, rows, n, readers = key['q'], key['T'], packet['n'], packet['sites']
    assert sorted(q) == list(range(n)) and len(rows) == packet['a']
    assert all(sorted(row) == list(range(n)) and sum(old != pos for pos, old in enumerate(row)) <= 4
               for row in rows)
    assert all(q[slot] == glyph for slot, glyph in packet['names'])
    assert all(rows[letter] == row for letter, row in packet['moves'])
    result = []
    for body, (text, cipher) in enumerate(zip(packet['crib'], packet['ciphertext'], strict=True)):
        deck = q
        for t, (letter, expected) in enumerate(zip(text, cipher, strict=True)):
            site = readers[letter]
            actual = deck[site]
            if actual != expected:
                result.append(dict(body=body, offset=t, letter=letter, reader=site,
                                   expected=expected, actual=actual, expected_position=deck.index(expected)))
            deck = [deck[(old + 1) % n] for old in rows[letter]]
    return result


def enumerate_keys(packet, *, start_count=INITIAL_GLYPHS, exhaust=False, stop=None,
                   publish=lambda _: None, on_refinement=lambda *_: None):
    started = awake()
    history = []
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        pool = Trajectories(solver, packet)
        formula = pool.formula
        observed = pool.tree.rank
        if not pool.root_empty:
            for glyph in observed[:start_count]:
                pool.add(glyph)
        solver.set_phases(formula.phases)
        values = ProjectedModel(FixedValues(solver))
        initial = list(pool.tracked)
        initial_cnf = formula.counts()
        built = awake() - started
        verified_seconds, candidate_seconds, last = None, None, 0
        proposals, verified = 0, 0

        def snapshot(status, certificate=None):
            nonlocal last
            last = awake()
            totals = Counter()
            for entry in pool.tracked.values():
                totals.update(entry)
            publish(dict(status=status, certificate=certificate, sat=solver.accum_stats(),
                         build_seconds=built, elapsed_seconds=last-started, initial_cnf=initial_cnf,
                         current_cnf=formula.counts(), formula_families=formula.family_counts(),
                         rank=observed, initial_glyphs=initial,
                         tracked=list(pool.tracked), per_glyph=pool.tracked, totals=totals,
                         tree_nodes=len(pool.tree.parents), conflict=pool.tree.conflict,
                         proposals=proposals, verified=verified, refinements=history,
                         first_candidate_seconds=candidate_seconds, first_verified_seconds=verified_seconds))

        if pool.root_empty:
            assert solver.solve() is False
            snapshot('UNSAT_ROOT')
            return
        snapshot('SEARCHING')
        while stop is None or awake() < stop - .4:
            if stop is None:
                found = solver.solve()
            else:
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2 * formula.variables))
                found = solver.solve_limited()
            if found is False:
                snapshot('UNSAT')
                return
            if found is True:
                proposals += 1
                if candidate_seconds is None:
                    candidate_seconds = awake() - started
                key = pool.candidate(values)
                bad = mismatches(packet, key)
                if not bad:
                    assert replay(packet, key, 'W4') == len(packet['crib'])
                    verified += 1
                    if verified_seconds is None:
                        verified_seconds = awake() - started
                    snapshot('SAT', key)
                    yield key
                    if not exhaust:
                        return
                    formula.add(*(-lit for lit in pool.key_literals(key)))
                    continue
                if any(row['expected'] in pool.tracked for row in bad):
                    snapshot('TRACKED_MISMATCH')
                    raise AssertionError('replay contradicted a fully constrained trajectory')
                first = bad[0]
                glyph = first['expected']
                pool.add(glyph)
                literals = pool.key_literals(key)
                assert solver.solve(assumptions=literals) is False, 'new trajectory accepted the failed key'
                exact_key = json.dumps([key['q'], key['T']], separators=(',', ':')).encode()
                history.append(dict(glyph=glyph, mismatch=first, mismatches=len(bad),
                                    key_sha256=sha256(exact_key).hexdigest(), fixed_key='UNSAT',
                                    elapsed_seconds=awake()-started))
                on_refinement(pool, key, glyph)
                snapshot('SEARCHING')
            elif awake() - last >= 4:
                snapshot('SEARCHING')
        snapshot('TIME_CAP')


def main(output, stop, packet_path):
    began = awake()
    restrict([output, output.with_suffix('.json.tmp'), packet_path])
    stream = enumerate_keys(read(packet_path), stop=stop,
                            publish=lambda row: write(output, row | {'worker_elapsed_seconds': awake()-began}))
    try:
        next(stream, None)
    finally:
        stream.close()


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, deadline, input_path = sys.argv[1:]
    main(Path(output), float(deadline), Path(input_path))
