"""Extend all active practice crops in one physical-route SAT instance."""
from dataclasses import replace
from pathlib import Path
import ctypes
import sys

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, read, replay, write
from fm1577_encoding import build, opening_root
from sc1409_replay_sat import FALSE, members
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import checked_rup, crop_agreement, key_projection, narrow_deck, restrict_worker, solve_slice
from w4r1482_paths import add_prefix_paths

INITIAL = 24
MARGIN = 8


def trim(case, frontiers):
    return replace(case, crib=[row[:k] for row, k in zip(case.crib, frontiers, strict=True)],
                   ciphertext=[row[:k] for row, k in zip(case.ciphertext, frontiers, strict=True)])


def crop_paths(case):
    return [[tuple(body[:i]) for i in range(len(body) + 1)] for body in case.ciphertext]


def deck_domains(paths, root, n, a):
    # Opening-root indices follow first occurrence in the current crop order.
    # A longer early crop can move a later body's node to a different index.
    nodes = dict.fromkeys([()] + [node for path in paths for node in path[1:-1]])
    masks = root['root_domains']
    assert len(masks) == (a + len(nodes)) * n
    return {node: masks[i*n:(i+1)*n] for i, node in enumerate(nodes, a)}


class FrontierPool:
    def __init__(self, solver, case, frontiers):
        self.case = case
        self.frontiers = list(frontiers)
        current = trim(case, frontiers)
        self.root = opening_root(current, 'W4')
        self.pool = build(solver, current, 'W4', self.root)

    def grow(self, mismatches):
        next_frontiers = self.frontiers[:]
        for i, (mismatch, old, text) in enumerate(zip(mismatches, self.frontiers, self.case.crib, strict=True)):
            if mismatch is not None:
                assert old <= mismatch < len(text)
                next_frontiers[i] = min(len(text), mismatch + 1 + MARGIN)
        assert next_frontiers != self.frontiers
        self.install(next_frontiers)

    def install(self, frontiers):
        pool = self.pool
        old_paths = pool.paths
        self.frontiers = frontiers
        current = trim(self.case, frontiers)
        root = opening_root(current, 'W4')
        formula, n, a = pool.formula, pool.n, pool.a
        paths = crop_paths(current)
        for path, crib in zip(paths, current.crib, strict=True):
            for edge, letter in zip(path[1:], crib, strict=True):
                if pool.known.setdefault(edge, letter) != letter:
                    formula.add()
                    return
        if root['status'] == 'UNSAT':
            formula.add()
            return

        previous = deck_domains(old_paths, self.root, n, a)
        domains = deck_domains(paths, root, n, a)
        before = self.root['root_domains']
        after = root['root_domains']
        with formula.section('activated_domains'):
            for letter, move in enumerate(pool.moves):
                for slot, arcs in enumerate(move.inverse):
                    k = letter * n + slot
                    assert after[k] & ~before[k] == 0
                    for old in members(before[k] & ~after[k]):
                        formula.add(-arcs.get(old, FALSE))
            for path, masks in previous.items():
                narrow_deck(pool, pool.decks[path], masks, domains[path])

        for path, crib in zip(paths, current.crib, strict=True):
            for parent, child, letter in zip(path[:-2], path[1:-1], crib[:-1], strict=True):
                if child in pool.decks:
                    continue
                source = pool.decks[parent]
                route = pool.constant_route[letter]
                with formula.section('prefix_deck'):
                    if route is None:
                        target = pool.masked_deck(domains[child])
                    else:
                        target = source.permuted(route)
                        narrow_deck(pool, target, [(1 << n) - 1] * n, domains[child])
                pool.decks[child] = target
                if route is None:
                    with formula.section('prefix_transport'):
                        pool.move_deck(source, target, pool.moves[letter])

        self.root, pool.case, pool.paths = root, current, paths
        pool.prepare('A')
        add_prefix_paths(pool, root)


def search(packet, arm, stop, publish, trace_path):
    began = awake()
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ('names', 'moves')}))
    lengths = [len(body) for body in case.crib]
    assert all(len(body) and all(x is not None for x in body) for body in case.crib)
    start = lengths if arm == 'eager' else [min(INITIAL, count) for count in lengths]
    status, certificate, verification = 'SEARCHING', None, None
    solves, extensions = [], []
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        staged = FrontierPool(solver, case, start)
        pool = staged.pool
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        initial, built = pool.formula.counts(), awake() - began
        last = began
        calls = 0

        def snapshot():
            nonlocal last
            last = awake()
            row = dict(status=status, elapsed_seconds=last-began, build_seconds=built,
                       initial_cnf=initial, current_cnf=pool.formula.counts(),
                       sat=solver.accum_stats(), active_by_body=staged.frontiers[:],
                       active_letters=sum(staged.frontiers), calls_since_solve=calls,
                       solves=solves, extensions=extensions, verified_at_awake=verification,
                       refutation=None, peak_rss_bytes=peak_rss(), certificate=certificate)
            publish(row)
            return row

        snapshot()
        while awake() < stop - .4:
            found = solve_slice(solver, pool, stop)
            calls += 1
            if found is None:
                if awake() - last >= 4:
                    snapshot()
                continue
            detail = dict(active_by_body=staged.frontiers[:], active_letters=sum(staged.frontiers),
                          solver_calls=calls, seconds=awake()-began, sat=solver.accum_stats(),
                          peak_rss_bytes=peak_rss())
            calls = 0
            if not found:
                solves.append(detail | dict(outcome='UNSAT'))
                status = 'CHECKING_REFUTATION'
                pending = snapshot()
                break
            key = key_projection(pool, values)
            mismatches = crop_agreement(packet, key)
            assert all(t is None or t >= k for t, k in zip(mismatches, staged.frontiers, strict=True))
            solves.append(detail | dict(outcome='SAT',
                                        first_mismatch=[None if t is None else t+1 for t in mismatches]))
            if all(t is None for t in mismatches):
                certificate = key | dict(plaintext=packet['crib'], sites=packet['sites'])
                assert replay(packet, certificate, 'W4') == len(case.crib)
                verification = awake()
                status = 'SAT'
                return snapshot()
            snapshot()
            stamp, clauses = awake(), pool.formula.clauses
            staged.grow(mismatches)
            extensions.append(dict(frontiers=staged.frontiers[:], seconds=awake()-stamp,
                                   clauses_added=pool.formula.clauses-clauses))
            snapshot()
        if status == 'SEARCHING':
            status = 'TIME_CAP'
            return snapshot()

    refutation = checked_rup(trim(case, staged.frontiers), trace_path, stop)
    row = pending | dict(status='UNSAT_CHECKED' if refutation else 'UNRESOLVED_REFUTATION',
                         refutation=refutation, elapsed_seconds=awake()-began, peak_rss_bytes=peak_rss())
    publish(row)
    return row


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, packet, arm, trace = sys.argv[1:]
    output, packet, trace = map(Path, (output, packet, trace))
    assert arm in {'eager', 'length'}
    restrict_worker([packet, output, output.with_suffix('.json.tmp'), trace])
    search(read(packet), arm, float(stop), lambda row: write(output, row), trace)
