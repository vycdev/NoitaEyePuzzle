"""Refine the stock physical-route SAT instance with whole practice prefixes."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import ctypes
import sys

import pysolvers
from pysat.solvers import Glucose4, Minisat22

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import ROOT, awake, encrypt, legal, read, replay, write
from fm1577_encoding import assumptions, build, opening_root
from lg1603_worker import restrict
from sc1409_replay_sat import FALSE, TRUE, members
from sc1409_sat import FixedValues, SEED
from w4r1482_paths import add_prefix_paths


def subset(case, active):
    return replace(case, crib=[case.crib[i] for i in active],
                   ciphertext=[case.ciphertext[i] for i in active])


def longest(case):
    return sorted(range(len(case.crib)), key=lambda i: (-len(case.crib[i]), i))[:3]


def restrict_worker(paths):
    restrict(paths)
    allowed = {path.resolve() for path in paths}

    def audit(event, args):
        if event != 'open' or not isinstance(args[0], (str, bytes, Path)):
            return
        path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
        if path.is_relative_to(ROOT.parent) and not path.is_relative_to(ROOT):
            clone = path.relative_to(ROOT.parent).parts[0]
            if (clone == 'NoitaEyePuzzle' or clone.startswith('NoitaEyePuzzle-lane')) and path not in allowed:
                raise PermissionError('Other puzzle clone outside the worker allowlist')

    sys.addaudithook(audit)


def crop_agreement(packet, key):
    """Compare every known crop with the literal deck update, outside SAT."""
    n, readers = packet['n'], packet['sites']
    assert sorted(key['q']) == list(range(n)) and len(key['T']) == len(readers)
    assert all(legal(row, x, readers, 'W4', n) for x, row in enumerate(key['T']))
    assert all(key['q'][slot] == glyph for slot, glyph in packet['names'])
    assert all(key['T'][x] == row for x, row in packet['moves'])
    return [next((t for t, (a, b) in enumerate(zip(actual, expected, strict=True)) if a != b), None)
            for actual, expected in zip(encrypt(packet['crib'], key['q'], key['T'], readers),
                                        packet['ciphertext'], strict=True)]


def narrow_deck(pool, deck, before, after):
    for slot, (old, new) in enumerate(zip(before, after, strict=True)):
        assert new & ~old == 0
        for glyph in members(old & ~new):
            if deck.permutation is not None:
                pool.formula.add(-deck.permutation.forward[deck.slots[slot]].get(glyph, FALSE))
            else:
                pool.formula.add(*(-bit if glyph >> k & 1 else bit
                                   for k, bit in enumerate(deck.bits(slot))))


class PrefixPool:
    """Keep the reset, row matrices, shared physical decks and learned clauses."""

    def __init__(self, solver, case, active):
        self.case = case
        self.active = list(active)
        first = subset(case, self.active)
        self.root = opening_root(first, 'W4')
        self.pool = build(solver, first, 'W4', self.root)
        self.states = list(self.pool.decks)

    def activate(self, index):
        assert index not in self.active
        self.active.append(index)
        pool = self.pool
        formula, n, a = pool.formula, pool.n, pool.a
        current = subset(self.case, self.active)
        root = opening_root(current, 'W4')
        if root['status'] == 'UNSAT':
            formula.add()
            return
        old, new = self.root['root_domains'], root['root_domains']
        self.root = root
        pool.case = current
        with formula.section('activated_domains'):
            for letter, move in enumerate(pool.moves):
                for slot, arcs in enumerate(move.inverse):
                    k = letter * n + slot
                    assert new[k] & ~old[k] == 0
                    for source in members(old[k] & ~new[k]):
                        formula.add(-arcs.get(source, FALSE))
            for i, path in enumerate(self.states, a):
                k = i * n
                narrow_deck(pool, pool.decks[path], old[k:k+n], new[k:k+n])

        path = [()]
        for letter, glyph in zip(self.case.crib[index], self.case.ciphertext[index], strict=True):
            path.append(path[-1] + (glyph,))
            if pool.known.setdefault(path[-1], letter) != letter:
                formula.add()
                return
        pool.paths.append(path)
        for parent, child, letter in zip(path[:-2], path[1:-1], self.case.crib[index][:-1], strict=True):
            if child in pool.decks:
                continue
            k = (a + len(self.states)) * n
            masks = new[k:k+n]
            assert len(masks) == n
            self.states.append(child)
            before = pool.decks[parent]
            route = pool.constant_route[letter]
            with formula.section('prefix_deck'):
                if route is None:
                    after = pool.masked_deck(masks)
                else:
                    after = before.permuted(route)
                    narrow_deck(pool, after, [(1 << n) - 1] * n, masks)
            pool.decks[child] = after
            if route is None:
                with formula.section('prefix_transport'):
                    pool.move_deck(before, after, pool.moves[letter])
        assert (a + len(self.states)) * n == len(new)
        pool.prepare('A')
        add_prefix_paths(pool, root)


def checked_rup(case, trace_path, stop):
    """Re-encode the active crop and verify a Glucose refutation in MiniSAT."""
    class Both:
        def add_clause(self, clause):
            prover.add_clause(clause)
            checker.add_clause(clause)

        def attach(self, encoding):
            self.variables = encoding.formula.variables

    if awake() >= stop - .4:
        return None
    with Glucose4() as prover, Minisat22() as checker:
        prover.prfile = trace_path.open('w+b')
        prover.prfp = pysolvers.glucose41_tracepr(prover.glucose, prover.prfile)
        both = Both()
        build(both, case, 'W4')
        while awake() < stop - .4:
            prover.conf_budget(240)
            result = prover.solve_limited()
            if result is not None:
                break
        else:
            return None
        assert result is False, 'Independent eager check found an active-set model'
        pysolvers.flushpr(prover.prfp)
        prover.prfile.seek(0)
        digest = sha256()
        steps = 0
        for line in prover.prfile:
            if awake() >= stop - .4:
                return None
            digest.update(line)
            tokens = line.split()
            if tokens[0] == b'd':
                continue  # Keeping already verified clauses preserves RUP soundness.
            assert tokens[-1] == b'0'
            clause = list(map(int, tokens[:-1]))
            if not all(0 < abs(lit) <= both.variables for lit in clause):
                return None
            if checker.propagate(assumptions=[-lit for lit in clause])[0]:
                return None
            checker.add_clause(clause)
            steps += 1
        if checker.propagate()[0]:
            return None
    return dict(method='eager active subset, Glucose trace checked by MiniSAT RUP',
                additions=steps, trace_sha256=digest.hexdigest())


def solve_slice(solver, pool, deadline, pins=()):
    if deadline is None:
        return solver.solve(assumptions=pins)
    solver.conf_budget(240)
    solver.dec_budget(max(12_000, 2 * pool.formula.variables))
    return solver.solve_limited(assumptions=list(pins))


def key_projection(pool, values):
    """Project one assigned one-hot edge per row. No missing bits get defaults."""
    key = pool.candidate(values)[0]
    selected = assumptions(pool, key['q'], key['T'])
    assert all(lit == TRUE or (lit != FALSE and lit in values) for lit in selected)
    return key


def search(packet, arm, stop, publish, trace_path):
    began = awake()
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ('names', 'moves')}))
    assert all(x is not None for body in case.crib for x in body)
    active = longest(case) if arm == 'staged' else list(range(len(case.crib)))
    status, certificate, verification, refutation = 'SEARCHING', None, None, None
    solves, activations = [], []
    initial, built = None, None
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        staged = PrefixPool(solver, case, active)
        pool, active = staged.pool, staged.active
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        initial, built = pool.formula.counts(), awake() - began
        last = 0

        def snapshot():
            nonlocal last
            last = awake()
            row = dict(status=status, elapsed_seconds=last-began, build_seconds=built,
                       initial_cnf=initial, current_cnf=pool.formula.counts(),
                       sat=solver.accum_stats(), active=[i+1 for i in active],
                       solves=solves, activations=activations, verified_at_awake=verification,
                       refutation=refutation, peak_rss_bytes=peak_rss(), certificate=certificate)
            publish(row)
            return row

        snapshot()
        calls = 0
        while awake() < stop - .4:
            found = solve_slice(solver, pool, stop)
            calls += 1
            if found is None:
                if awake() - last >= 4:
                    snapshot()
                continue
            detail = dict(active=[i+1 for i in active], active_count=len(active),
                          solver_calls=calls, seconds=awake()-began)
            calls = 0
            if found is False:
                solves.append(detail | dict(outcome='UNSAT', first_mismatch=None))
                status = 'CHECKING_REFUTATION'
                pending = snapshot()
                break
            key = key_projection(pool, values)
            mismatches = crop_agreement(packet, key)
            assert all(mismatches[i] is None for i in active)
            rejected = next((i for i, mismatch in enumerate(mismatches) if mismatch is not None), None)
            solves.append(detail | dict(outcome='SAT', first_mismatch=[None if t is None else t+1 for t in mismatches],
                                        next_activation=None if rejected is None else rejected+1))
            if rejected is None:
                certificate = key | dict(plaintext=packet['crib'], sites=packet['sites'])
                assert replay(packet, certificate, 'W4') == len(case.crib)
                verification = awake()
                status = 'SAT'
                return snapshot()
            snapshot()
            checkpoint = awake()
            clauses = pool.formula.clauses
            staged.activate(rejected)
            activations.append(dict(body=rejected+1, seconds=awake()-checkpoint,
                                    clauses_added=pool.formula.clauses-clauses))
            snapshot()
        if status == 'SEARCHING':
            status = 'TIME_CAP'
            return snapshot()

    # Only an independently checked refutation may reject the full crop.
    refutation = checked_rup(subset(case, active), trace_path, stop)
    status = 'UNSAT_CHECKED' if refutation else 'UNRESOLVED_REFUTATION'
    # The main instance has already been freed before the checking build.
    row = pending | dict(status=status, refutation=refutation, elapsed_seconds=awake()-began,
                         peak_rss_bytes=peak_rss())
    publish(row)
    return row


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, packet, arm, trace = sys.argv[1:]
    output, packet, trace = map(Path, (output, packet, trace))
    assert arm in {'eager', 'staged'}
    restrict_worker([packet, output, output.with_suffix('.json.tmp'), trace])
    search(read(packet), arm, float(stop), lambda row: write(output, row), trace)


if __name__ == '__main__':
    main()
