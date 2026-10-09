"""One exact occurrence-interval recovery formulation; synthetic gate only."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import time


def packets(n, k, inverse=False):
    rows = []
    for p in range(k):
        lo, width = 0, p + 1
        while lo < n:
            hi = min(n, lo + width)
            delta = n - hi - lo
            rows.append((p, n - hi, n - lo, -delta) if inverse else (p, lo, hi, delta))
            lo, width = hi, width + 1
    return rows


def permutation(n, p):
    blocks, lo, width = [], 0, p + 1
    while lo < n:
        hi = min(n, lo + width)
        blocks.append(list(range(lo, hi)))
        lo, width = hi, width + 1
    return [x for block in reversed(blocks) for x in block]


def common_prefix(bodies):
    h = 0
    while h < min(map(len, bodies)) and len({body[h] for body in bodies}) == 1:
        h += 1
    assert h > 0
    return h


def decode(deck, cipher, k):
    deck, ranks = list(deck), []
    for c in cipher:
        p = deck.index(c)
        if p >= k:
            return None
        ranks.append(p)
        deck = [deck[x] for x in permutation(len(deck), p)]
    return ranks, deck


def model_for(packet, cp, build_seconds):
    deadline = time.monotonic() + build_seconds
    n, k, bodies = packet['n'], packet['k'], packet['bodies']
    assert 1 <= k < n and all(body and all(0 <= c < n for c in body) for body in bodies)
    h = common_prefix(bodies)
    model = cp.CpModel()
    positions = [model.NewIntVar(0, n - 1, 'x%d' % c) for c in range(n)]
    model.AddAllDifferent(positions)
    model.Add(positions[bodies[0][h - 1]] == n - 1)
    forward, backward = packets(n, k), packets(n, k, True)
    transitions = 0

    def step(p, x, reverse=False):
        nonlocal transitions
        transitions += 1
        assert time.monotonic() < deadline, 'BUILD_CAP'
        lo = model.NewIntVar(0, n - 1, '')
        hi = model.NewIntVar(1, n, '')
        delta = model.NewIntVar(1 - n, n - 1, '')
        y = model.NewIntVar(0, n - 1, '')
        model.AddAllowedAssignments([p, lo, hi, delta], backward if reverse else forward)
        model.Add(x >= lo)
        model.Add(x < hi)
        model.Add(y == x + delta)
        return y

    # Certify that the candidate common state can follow the observed header.
    prefix = bodies[0][:h]
    tracked = {c: positions[c] for c in set(prefix)}
    reverse_ranks = {}
    for i in range(h - 1, 0, -1):
        model.Add(tracked[prefix[i]] == n - 1)
        p = model.NewIntVar(0, k - 1, 'header%d' % i)
        reverse_ranks[i] = p
        tracked = {c: step(p, tracked[c], True) for c in set(prefix[:i])}
    model.Add(tracked[prefix[0]] == n - 1)

    selector_trie, suffix_selectors = {}, []
    for body in bodies:
        tail, rank_vars = body[h:], []
        for i in range(len(tail)):
            key = tuple(tail[:i + 1])
            if key not in selector_trie:
                selector_trie[key] = model.NewIntVar(0, k - 1, 'p%d' % len(selector_trie))
            rank_vars.append(selector_trie[key])
        suffix_selectors.append(rank_vars)
        for c in sorted(set(tail)):
            x, start = positions[c], 0
            for end in [i for i, label in enumerate(tail) if label == c]:
                for i in range(start, end):
                    model.Add(x != rank_vars[i])
                    x = step(rank_vars[i], x)
                model.Add(x == rank_vars[end])
                x, start = n - 1, end + 1
    proto_bytes = model.Proto().ByteSize()
    assert proto_bytes <= packet.get('max_proto_bytes', 134217728), 'MODEL_SIZE_CAP'
    assert time.monotonic() < deadline, 'BUILD_CAP'
    metadata = {'n': n, 'k': k, 'events': sum(map(len, bodies)), 'bodies': len(bodies),
                'common_prefix_length': h, 'packet_rows': len(forward),
                'tracked_transition_steps': transitions, 'selector_variables': len(selector_trie),
                'variables': len(model.Proto().variables), 'constraints': len(model.Proto().constraints),
                'proto_bytes': proto_bytes}
    return model, positions, reverse_ranks, metadata


def solver_for(cp, seconds, protocol):
    solver = cp.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = protocol['solver_seed']
    solver.parameters.max_memory_in_mb = protocol['memory_mb']
    return solver


def solve(packet, protocol, cp):
    model, positions, reverse_ranks, metadata = model_for(packet, cp, protocol['build_seconds'])
    solver = solver_for(cp, protocol['solve_seconds'], protocol)
    status = solver.Solve(model)
    result = {'status': solver.StatusName(status), 'model': metadata}
    if status not in (cp.OPTIMAL, cp.FEASIBLE):
        return result
    values = [solver.Value(x) for x in positions]
    deck = [values.index(i) for i in range(packet['n'])]
    header_ranks = [0] + [solver.Value(reverse_ranks[i]) for i in sorted(reverse_ranks)]
    initial = list(deck)
    for p in reversed(header_ranks):
        perm = permutation(packet['n'], p)
        old = [None] * packet['n']
        for new, original in enumerate(perm):
            old[original] = initial[new]
        initial = old
    decoded = [decode(initial, body, packet['k']) for body in packet['bodies']]
    assert all(row is not None for row in decoded)
    h = metadata['common_prefix_length']
    assert all(decode(initial, body[:h], packet['k'])[1] == deck for body in packet['bodies'])
    result.update(post_prefix_deck=deck, initial_key=initial,
                  selected_plaintext=[row[0] for row in decoded], header_ranks=header_ranks)
    model.AddForbiddenAssignments(positions, [values])
    unique_solver = solver_for(cp, protocol['uniqueness_seconds'], protocol)
    second = unique_solver.Solve(model)
    result['uniqueness_status'] = unique_solver.StatusName(second)
    result['unique_post_prefix_deck'] = second == cp.INFEASIBLE
    return result


def literal_decode(key, body, k):
    def shuffle(deck, width):
        if len(deck) <= width:
            return deck
        return shuffle(deck[width:], width + 1) + deck[:width]
    deck, ranks, states = list(key), [], []
    for c in body:
        p = deck.index(c)
        if p >= k:
            return None
        ranks.append(p)
        deck = shuffle(deck, p + 1)
        states.append(tuple(deck))
    return ranks, states


def controls(protocol, cp):
    deadline = time.monotonic() + protocol['control_seconds']
    tested = literal_keys = 0
    cases = []
    for n in (2, 3):
        words = [(0,)]
        for _ in range(3):
            words = [word + (x,) for word in words for x in range(n) if x != word[-1]]
        cases.extend((n, [list(a), list(b)]) for a in words for b in words)
    rng = random.Random(protocol['control_seed'])
    for n in (4, 5):
        for _ in range(4):
            bodies = [[0], [0]]
            for body in bodies:
                for _ in range(6):
                    body.append(rng.choice([x for x in range(n) if x != body[-1]]))
            cases.append((n, bodies))
    for n, bodies in cases:
        k, h = (n + 1) // 2, common_prefix(bodies)
        expected = set()
        for key in itertools.permutations(range(n)):
            rows = [literal_decode(key, body, k) for body in bodies]
            literal_keys += 1
            if all(row is not None for row in rows):
                expected.add(rows[0][1][h - 1])
        model, positions, _, _ = model_for({'n': n, 'k': k, 'bodies': bodies}, cp, 10)
        actual = set()
        while True:
            assert time.monotonic() < deadline, 'CONTROL_CAP'
            solver = solver_for(cp, min(3, deadline - time.monotonic()), protocol)
            status = solver.Solve(model)
            assert status != cp.UNKNOWN, 'CONTROL_CAP'
            if status == cp.INFEASIBLE:
                break
            assert status in (cp.OPTIMAL, cp.FEASIBLE)
            values = [solver.Value(x) for x in positions]
            actual.add(tuple(values.index(i) for i in range(n)))
            model.AddForbiddenAssignments(positions, [values])
        assert actual == expected, (n, bodies, actual, expected)
        tested += 1
    return {'status': 'PASS_EXACT_KEY_SET_ORACLE', 'packets': tested,
            'literal_initial_keys': literal_keys}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('controls', 'solve'))
    parser.add_argument('--deps', required=True)
    parser.add_argument('--protocol', required=True)
    parser.add_argument('--packet')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(args.deps).resolve()))
    import ortools
    from ortools.sat.python import cp_model
    protocol = json.loads(Path(args.protocol).read_text())
    assert ortools.__version__ == protocol['ortools_version']
    try:
        result = controls(protocol, cp_model) if args.mode == 'controls' else solve(
            json.loads(Path(args.packet).read_text()), protocol, cp_model)
    except AssertionError as error:
        result = {'status': 'ERROR_OR_CAP', 'message': str(error)}
    result['protocol_sha256'] = hashlib.sha256(Path(args.protocol).read_bytes()).hexdigest()
    with Path(args.output).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ('post_prefix_deck', 'initial_key', 'selected_plaintext', 'header_ranks')}, indent=2))


if __name__ == '__main__':
    main()
