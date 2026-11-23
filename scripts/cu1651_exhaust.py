"""Classify every support cube of a synthetic 899-letter practice packet."""
from argparse import ArgumentParser
import ctypes
from itertools import count
from pathlib import Path
from shutil import disk_usage
from time import process_time

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cu1651_worker import CONFLICT_LEVELS, bounded, covered, eager_pool, lookahead, up_filter
from fm1577_common import GIB, awake, read, replay, write
from gp1581_pack import openings, root_key
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import key_projection, restrict_worker

SCALE_SEED = 16510033


def derive(source, stop):
    """Draw a separate open 33-card practice key for the supplied text."""
    assert source['n'] == 31 and len(source['crib']) == 9
    text, n = source['crib'], 33
    assert source['a'] == 27
    assert sum(map(len, text)) == 899 and all(None not in body for body in text)
    cipher, q, rows, readers, _ = root_key(
        'CUBE1651/EN-open', 'floor', n, text, {'opening_pairs': openings(text)},
        SCALE_SEED.to_bytes(32, 'big'), stop)
    packet = source | dict(n=n, sites=readers, ciphertext=cipher, names=[], moves=[])
    assert replay(packet, dict(q=q, T=rows, plaintext=text), 'W4') == 9
    return packet


def classify(packet, stop, output):
    begin, cpu_begin = awake(), process_time()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = eager_pool(solver, packet)
        solver.set_phases(pool.formula.phases)
        choices, _ = lookahead(solver, pool) if solver.propagate()[0] else ([], {})
        splits = [r['literal'] for r in choices]
        remaining, pruned, tested = up_filter(solver, splits)
        total = 1 << len(splits)
        refuted = covered(len(splits), pruned)
        dropped_by_propagation = refuted
        solved, first, levels = [], None, []
        values = ProjectedModel(FixedValues(solver))
        last = 0

        def publish():
            nonlocal last
            last = awake()
            opened = total-refuted-len(solved)
            status = 'EXHAUSTED' if opened == 0 else 'TIME_CAP' if last >= stop-.4 else 'RUNNING'
            write(output, dict(status=status, cards=packet['n'], split_variables=choices, cubes=total,
                               refuted=refuted, solved=len(solved), open=opened,
                               solved_cubes=solved, first_certificate=first, levels=levels,
                               unit_pruned=dropped_by_propagation, unit_probes=tested,
                               sat=solver.accum_stats(), peak_rss_bytes=peak_rss(),
                               awake_seconds=last-begin, cpu_seconds=process_time()-cpu_begin))

        publish()
        for round_index in count():
            if not remaining or awake() >= stop-.4:
                break
            budget = CONFLICT_LEVELS[min(round_index, len(CONFLICT_LEVELS)-1)]
            row = dict(conflict_budget=budget, entering=len(remaining), tried=0, refuted=0, solved=0)
            levels.append(row)
            next_round = []
            for cube in remaining:
                if awake() >= stop-.4:
                    break
                found = bounded(solver, pool, cube, budget)
                row['tried'] += 1
                if found is False:
                    refuted += 1
                    row['refuted'] += 1
                elif found is True:
                    assert all(lit in values for lit in cube)
                    certificate = key_projection(pool, values) | dict(plaintext=packet['crib'], sites=packet['sites'])
                    assert replay(packet, certificate, 'W4') == len(packet['crib'])
                    solved.append(cube)
                    first = first or certificate
                    row['solved'] += 1
                else:
                    next_round.append(cube)
                if awake() - last >= 4:
                    publish()
            remaining = next_round
        publish()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('deadline_awake', type=float)
    parser.add_argument('input', type=Path)
    parser.add_argument('--derive33', action='store_true')
    args = parser.parse_args()
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    assert not args.output.exists() and disk_usage(args.output.parent).free >= 6*GIB
    assert awake() < args.deadline_awake
    restrict_worker([args.input, args.output, args.output.with_suffix(args.output.suffix+'.tmp')])
    packet = read(args.input)
    if args.derive33:
        write(args.output, derive(packet, args.deadline_awake))
    else:
        classify(packet, args.deadline_awake, args.output)


if __name__ == '__main__':
    main()
