"""Visible controls for the block-deck potential reduction; no Eye inputs."""
import argparse
import hashlib
import itertools as it
import json
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / 'results/deck_block_potential_v1/PROTOCOL.json'


def compose(q, t):
    return tuple(q[t[j]] for j in range(len(q)))


def partitions(n):
    def visit(j, blocks):
        if j == n:
            yield tuple(tuple(b) for b in blocks)
            return
        for i in range(len(blocks)):
            yield from visit(j + 1, blocks[:i] + [blocks[i] + [j]] + blocks[i+1:])
        yield from visit(j + 1, blocks + [[j]])
    yield from visit(0, [])


def decks(blocks):
    n = sum(map(len, blocks))
    for choices in it.product(*(it.permutations(b) for b in blocks)):
        q = list(range(n))
        for b, values in zip(blocks, choices):
            for j, v in zip(b, values):
                q[j] = v
        yield tuple(q)


def has_potential(states, actions, p, bias):
    # Direct edge integration on every component, no linear-potential ansatz.
    values = {}
    for start in states:
        if start in values:
            continue
        values[start] = 0
        queue = [start]
        for q in queue:
            for t, r in actions:
                nxt = compose(q, t)
                want = (values[q] + q[r] - bias) % p
                if nxt in values:
                    if values[nxt] != want:
                        return False
                else:
                    values[nxt] = want
                    queue.append(nxt)
    return True


def pool_form(blocks, actions):
    block_of = {j: b for b in blocks for j in b}
    active = {block_of[r] for _, r in actions}
    chosen = {}
    for t, r in actions:
        b = block_of[r]
        if len(b) < 2:
            return False
        path, j = [], r
        while j not in path:
            path.append(j)
            j = t[j]
        if j != r or set(path) != set(b):
            return False
        signature = (r, tuple(t[j] for j in b))
        if b in chosen and chosen[b] != signature:
            return False
        chosen[b] = signature
        if any(t[j] != j for other in active - {b} for j in other):
            return False
    return True


def exhaustive(deadline):
    rows = []
    for n, p in it.product((3, 4), (5, 7)):
        counts = Counter({k: 0 for k in ('partitions', 'action_pairs',
                         'repeat_free_pairs', 'potential_tests', 'potentials_exist')})
        accepted = hashlib.sha256()
        for blocks in partitions(n):
            states = list(decks(blocks))
            counts['partitions'] += 1
            for r, s in it.combinations(range(n), 2):
                for t, u in it.product(states, repeat=2):
                    counts['action_pairs'] += 1
                    if r in (t[r], t[s]) or s in (u[r], u[s]):
                        continue
                    counts['repeat_free_pairs'] += 1
                    actions = ((t, r), (u, s))
                    for bias in range(p):
                        counts['potential_tests'] += 1
                        if has_potential(states, actions, p, bias):
                            counts['potentials_exist'] += 1
                            assert pool_form(blocks, actions), (n, p, blocks, actions, bias)
                            row = [blocks, actions, bias]
                            accepted.update((json.dumps(row, separators=(',', ':')) + '\n').encode())
            if time.monotonic() > deadline:
                raise TimeoutError('Frozen 60-second control budget exceeded')
        rows.append({'n': n, 'p': p, **dict(counts),
                     'accepted_sha256': accepted.hexdigest()})
    return rows


def cycle_action(n, block):
    t = list(range(n))
    for a, b in zip(block, block[1:] + block[:1]):
        t[a] = b
    return tuple(t), block[0]


def boundary_83():
    blocks = [(0, 41, 82)] + [(i, 82-i) for i in range(1, 41)]
    actions = [cycle_action(83, b) for b in blocks]
    weights = [0] * 83
    for b in blocks:
        for k, j in enumerate(b):
            weights[j] = k * pow(len(b), -1, 101) % 101
    potential = lambda q: sum(a*b for a, b in zip(weights, q)) % 101
    local_checks = 0
    for b, (t, r) in zip(blocks, actions):
        for labels in it.permutations(b):
            q = list(range(83))
            for j, label in zip(b, labels):
                q[j] = label
            assert (potential(compose(q, t)) - potential(q) - q[r] + 41) % 101 == 0
            local_checks += 1
    word = [a for _ in range(2) for a, b in enumerate(blocks) for _ in b]
    q = tuple(range(83))
    outputs = []
    for a in word:
        t, r = actions[a]
        outputs.append(q[r])
        q = compose(q, t)
    decoder = {label: a for a, b in enumerate(blocks) for label in b}
    q = tuple(range(83))
    decoded = []
    for c in outputs:
        a = decoder[c]
        t, r = actions[a]
        assert q[r] == c
        decoded.append(a)
        q = compose(q, t)
    assert decoded == word and all(a != b for a, b in zip(outputs, outputs[1:]))
    assert Counter(outputs) == Counter({i: 2 for i in range(83)})
    return {'pools': len(blocks), 'local_equations_checked': local_checks,
            'roundtrip_events': len(word), 'distinct_labels': len(set(outputs)),
            'each_label_count': 2, 'one_tour_raw_sum_mod101': sum(outputs[:83]) % 101,
            'one_tour_centered_sum_mod101': sum(c-41 for c in outputs[:83]) % 101,
            'generates_full_block_symmetric_group': False,
            'output_sha256': hashlib.sha256(bytes(outputs)).hexdigest()}


def unread_block():
    # Both read-pools have mean 3. The unread triple really moves.
    blocks = ((0, 6), (1, 5), (2, 3, 4))
    t, r = cycle_action(7, blocks[0])
    t = list(t)
    t[2], t[3], t[4] = 3, 4, 2
    u, s = cycle_action(7, blocks[1])
    states = list(decks(blocks))
    actions = ((tuple(t), r), (u, s))
    assert has_potential(states, actions, 11, 3)
    assert pool_form(blocks, actions)
    return {'states': len(states), 'p': 11, 'bias': 3,
            'unread_block_moved': True, 'potential_exists': True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    protocol_bytes = PROTOCOL.read_bytes()
    protocol = json.loads(protocol_bytes)
    for name, digest in protocol['frozen_files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    if args.output.exists():
        raise FileExistsError(args.output)
    start = time.monotonic()
    result = {'status': 'PASS', 'controls_only': True, 'eye_packet_reads': 0,
              'protocol_sha256': hashlib.sha256(protocol_bytes).hexdigest(),
              'exhaustive': exhaustive(start + 60), 'boundary_83': boundary_83(),
              'unread_block': unread_block()}
    if time.monotonic() - start > 60:
        raise TimeoutError('Frozen 60-second control budget exceeded')
    with args.output.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write('\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
