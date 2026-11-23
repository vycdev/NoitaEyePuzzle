"""Run one bounded native permutation practice worker."""
import ctypes
from itertools import combinations
from pathlib import Path
import sys
from time import process_time

from fm1577_common import awake, encrypt, read, replay, write
from np1671_model import PrefixModel, cp_model, first_use, new_solver


def solve(prefix, stop, **options):
    return new_solver(stop-awake()-2, **options)


def stats(solver, status):
    response = solver.response_proto
    return dict(cp_status=solver.status_name(status), branches=response.num_branches,
                conflicts=response.num_conflicts, binary_propagations=response.num_binary_propagations,
                integer_propagations=response.num_integer_propagations,
                cp_wall_seconds=response.wall_time, cp_deterministic_seconds=response.deterministic_time)


def model_counts(prefix):
    proto = prefix.model.proto
    return dict(integer_and_boolean_variables=len(proto.variables), constraints=len(proto.constraints))


def recover(output, stop, packet_path, prior_path=None):
    began, cpu = awake(), process_time()
    packet = read(packet_path)
    assert len(packet['crib']) == 9 and sum(map(len, packet['crib'])) == 899
    assert all(x is not None for body in packet['crib'] for x in body)
    prefix = PrefixModel(packet)
    if prior_path is not None:
        prior = read(prior_path)['certificate']
        assert replay(packet, prior, 'W4') == 9
        prefix.exclude_used_rows(prior)
    details = dict(model=model_counts(prefix), first_use_order=prefix.used,
                   build_seconds=awake()-began, certificate=None)
    write(output, details | dict(status='RUNNING'))
    if awake() >= stop-2:
        write(output, details | dict(status='TIME_CAP', awake_seconds=awake()-began,
                                    cpu_seconds=process_time()-cpu, branches=0, conflicts=0))
        return

    solver = solve(prefix, stop, verbose=True)
    status = solver.solve(prefix.model)
    details.update(stats(solver, status))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        key = prefix.key(solver)
        assert replay(packet, key, 'W4') == 9
        if prior_path is not None:
            differences = [x for x in prefix.used if key['T'][x] != prior['T'][x]]
            assert differences
            details['different_used_rows'] = differences
        details.update(certificate=key, replayed_messages=9, verified_seconds=awake()-began)
        label = 'SAT'
    elif status == cp_model.INFEASIBLE:
        label = 'UNSAT'
    elif status == cp_model.UNKNOWN:
        label = 'TIME_CAP'
    else:
        raise RuntimeError(solver.response_stats())
    write(output, details | dict(status=label, awake_seconds=awake()-began,
                                cpu_seconds=process_time()-cpu))


class CompleteKeys(cp_model.CpSolverSolutionCallback):
    def __init__(self, prefix):
        super().__init__()
        self.prefix = prefix
        self.keys = {}

    def on_solution_callback(self):
        candidate = self.prefix.key(self)
        assert replay(self.prefix.packet, candidate, 'W4') == len(candidate['plaintext'])
        identity = (tuple(candidate['q']), tuple(map(tuple, candidate['T'])))
        assert identity not in self.keys
        self.keys[identity] = tuple(map(tuple, candidate['plaintext']))


def tiny_cases():
    from jf1667_checks import tiny_panel
    from sm1645_checks import packet

    yield from tiny_panel()
    yield 'four_sites_two_swaps', packet([1, 4, 2, 0, 3], [[4, 3, 2, 1, 0]], [[0]*14, [0]*11])
    yield 'unused_row_and_last_letter', packet([2, 0, 1], [[1, 0, 2], [0, 2, 1], [0, 1, 2]], [[0, 0, 2], [2]])
    plant = packet([0, 1, 2], [[0, 1, 2]], [[0]*7])
    source = plant['ciphertext'][0]
    shuffled = source[:3] + [source[t] for t in (4, 3, 5, 6)]
    yield 'fully_supplied_impossible_shuffle', plant | dict(ciphertext=[shuffled])


def wrong_row(packet, planted):
    n = packet['n']
    for letter in first_use(packet):
        for row in [list(range(n)), *[transposition(n, i, j) for i, j in combinations(range(n), 2)]]:
            if row == planted['T'][letter]:
                continue
            rows = planted['T'][:]
            rows[letter] = row
            cipher = encrypt(packet['crib'], planted['q'], rows, packet['sites'])
            if cipher != packet['ciphertext']:
                body, position = next(
                    (body, t)
                    for body, (actual, expected) in enumerate(zip(cipher, packet['ciphertext'], strict=True))
                    for t, (left, right) in enumerate(zip(actual, expected, strict=True)) if left != right
                )
                return planted | dict(T=rows), (letter, body, position)
    raise AssertionError('No legal single-row wrong-key control')


def transposition(n, i, j):
    row = list(range(n))
    row[i], row[j] = j, i
    return row


def exactness(output, stop, packet_path, answer_path):
    from ef1662_checks import literal_keys

    cases = {}
    for name, query in tiny_cases():
        began = awake()
        assert began < stop-2
        expected, count = literal_keys(query)
        prefix = PrefixModel(query)
        hits = CompleteKeys(prefix)
        solver = solve(prefix, stop, enumerate_all=True)
        status = solver.solve(prefix.model, hits)
        assert status == (cp_model.OPTIMAL if expected else cp_model.INFEASIBLE), (name, solver.status_name(status))
        assert hits.keys == expected, (name, len(hits.keys), len(expected))
        cases[name] = dict(literal_key_tuples=count, matching_keys=len(expected), **stats(solver, status),
                           elapsed_seconds=awake()-began)
        write(output, dict(status='RUNNING', cases=cases))
    for name in ('shuffle_empty', 'fully_supplied_impossible_shuffle'):
        assert cases[name]['matching_keys'] == 0

    packet, answer = read(packet_path), read(answer_path)
    planted = dict(q=answer['q'], T=answer['T'], plaintext=packet['crib'], sites=packet['sites'])
    assert all(plain[:len(known)] == known for plain, known in zip(answer['plaintext'], packet['crib'], strict=True))
    assert replay(packet, planted, 'W4') == 9
    incorrect, (letter, body, position) = wrong_row(packet, planted)
    assert [x for x, (left, right) in enumerate(zip(planted['T'], incorrect['T'], strict=True))
            if left != right] == [letter]

    known_checks = {}
    for label, key, target in (('planted', planted, cp_model.OPTIMAL), ('single_wrong_row', incorrect, cp_model.INFEASIBLE)):
        began = awake()
        assert began < stop-2
        prefix = PrefixModel(packet)
        prefix.pin_key(key)
        solver = solve(prefix, stop)
        status = solver.solve(prefix.model)
        assert status == target, (label, solver.status_name(status))
        if label == 'planted':
            recovered = prefix.key(solver)
            assert recovered == planted and replay(packet, recovered, 'W4') == 9
        known_checks[label] = dict(elapsed_seconds=awake()-began, **stats(solver, status))
        write(output, dict(status='RUNNING', cases=cases, known_checks=known_checks))
    write(output, dict(status='PASS', cases=cases, known_checks=known_checks,
                       planted_replayed_messages=9, wrong_row=letter, first_failed_body=body+1,
                       first_failed_emission=position+1, wrong_row_legal_width_four=True))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, deadline, mode, *paths = sys.argv[1:]
    output = Path(output)
    inputs = list(map(Path, paths))
    # Install the existing allowlist after importing the fixed software.
    from sm1645_prefix import restrict_worker
    restrict_worker([*inputs, output, output.with_suffix('.json.tmp')])
    if mode == 'exactness':
        exactness(output, float(deadline), *inputs)
    else:
        assert mode == 'recover'
        recover(output, float(deadline), *inputs)
