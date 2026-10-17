"""Explicit-packet exact CSP for an unknown deck and at-most-K prefix ranks.

Reverse positions 0..j inclusive, then emit the top. No implicit Eye access.
Public development only until a separate fresh complete-key gate passes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate(packet):
    n, k = packet['deck_size'], packet['class_limit']
    if type(n) is not int or not 2 <= n <= 101 or type(k) is not int or not 1 <= k <= n:
        raise ValueError('Invalid deck size or action capacity.')
    streams = packet['streams']
    if not isinstance(streams, list) or not streams:
        raise ValueError('Nonempty explicit streams required.')
    if any(not isinstance(s, list) or not s for s in streams):
        raise ValueError('Every stream must contain an observation.')
    if any(type(c) is not int or not 0 <= c < n for s in streams for c in s):
        raise ValueError('Labels must be integers in the declared deck.')
    return n, k, streams


def replay(positions, rank_bank, plaintext, streams):
    """Independent literal partial-deck replay; absent cards remain None."""
    n = len(positions)
    initial = [None] * n
    assigned = [p for p in positions if p is not None]
    if len(assigned) != len(set(assigned)) or any(not 0 <= p < n for p in assigned):
        raise ValueError('Invalid known-card positions.')
    for c, p in enumerate(positions):
        if p is not None:
            initial[p] = c
    events = 0
    for text, observed in zip(plaintext, streams, strict=True):
        if len(text) != len(observed):
            raise ValueError('Wrong plaintext length.')
        deck = initial.copy()
        for action, c in zip(text, observed, strict=True):
            j = rank_bank[action]
            deck[:j + 1] = reversed(deck[:j + 1])
            if deck[0] != c:
                raise ValueError('Literal deck disagrees with constraints.')
            events += 1
    return {'events': events, 'known_cards': len(assigned),
            'all_cards_supported': len(assigned) == n}


def solve(packet, timeout_ms=15000, seed=1701):
    import z3

    n, k, streams = validate(packet)
    width = max(1, (n - 1).bit_length())
    bv = lambda v: z3.BitVecVal(v, width)
    model = z3.SolverFor('QF_AUFBV')
    model.set(timeout=timeout_ms, random_seed=seed)
    x = [z3.BitVec('x_' + str(c), width) for c in range(n)]
    model.add(z3.Distinct(*x), *[z3.ULE(p, bv(n - 1)) for p in x])
    allowed = z3.Array('allowed_rank', z3.BitVecSort(width), z3.BoolSort())
    model.add(z3.AtMost(*[z3.Select(allowed, bv(j)) for j in range(n)], k))

    # This model's emitted rank uniquely determines its next state. Common
    # ciphertext prefixes can therefore share state, without assuming letters.
    states = [x]
    edges = [{}]
    held = [None]
    node_ranks = [None]
    paths = []
    for stream in streams:
        node, path = 0, []
        for c in stream:
            if c not in edges[node]:
                before = states[node]
                j = before[c]
                model.add(z3.Select(allowed, j))
                child = len(states)
                after = []
                for label, old in enumerate(before):
                    if label == c:
                        new = bv(0)
                    elif label == held[node]:
                        new = j  # The previous top moves to j.
                    else:
                        new = z3.BitVec('p_' + str(child) + '_' + str(label), width)
                        model.add(new == z3.If(z3.ULE(old, j), j - old, old))
                    after.append(new)
                edges[node][c] = child
                states.append(after)
                edges.append({})
                held.append(c)
                node_ranks.append(j)
            node = edges[node][c]
            path.append(node)
        paths.append(path)

    result = {'case_id': packet.get('case_id'), 'deck_size': n, 'class_limit': k,
              'timeout_ms': timeout_ms, 'random_seed': seed,
              'source_sha256': sha(__file__), 'z3_version': z3.get_version_string(),
              'training_events': sum(map(len, streams)),
              'distinct_prefix_events': len(states) - 1,
              'gauge': 'Physical positions unchanged; anonymous actions in training-first-occurrence order.'}
    start = time.monotonic()
    status = model.check()
    result['check_seconds'] = time.monotonic() - start
    if status == z3.unknown:
        result.update(status='UNKNOWN', reason=model.reason_unknown())
        return result
    if status == z3.unsat:
        result.update(status='UNSAT')
        return result

    answer = model.model()
    seen = {c for s in streams for c in s}
    positions = [answer.eval(p, model_completion=True).as_long() if c in seen else None
                 for c, p in enumerate(x)]
    bank, anonymous = [], []
    for path in paths:
        text = []
        for node in path:
            j = answer.eval(node_ranks[node], model_completion=True).as_long()
            if j not in bank:
                bank.append(j)
            text.append(bank.index(j))
        anonymous.append(text)
    if len(bank) > k:
        raise ValueError('Model exceeded action capacity.')
    evidence = replay(positions, bank, anonymous, streams)
    supported = evidence['all_cards_supported'] and len(bank) == k
    result.update(status='SAT_SUPPORTED' if supported else 'SAT_PARTIAL',
                  positions=positions, rank_bank=bank, plaintext=anonymous,
                  replay=evidence, unused_action_entries='UNIDENTIFIED',
                  uniqueness='NOT_TESTED', semantic_plaintext='NOT_ASSIGNED')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--deps', type=Path, required=True)
    parser.add_argument('--timeout-ms', type=int, default=15000)
    parser.add_argument('--seed', type=int, default=1701)
    args = parser.parse_args()
    if not args.deps.is_dir() or args.timeout_ms <= 0:
        raise ValueError('Explicit dependency directory and positive budget required.')
    if args.output.exists():
        raise FileExistsError('Preserve the first output; do not overwrite.')
    sys.path.insert(0, str(args.deps.resolve()))
    packet = json.loads(args.packet.read_text(encoding='utf-8'))
    result = solve(packet, args.timeout_ms, args.seed)
    result['packet_sha256'] = sha(args.packet)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')
    print(json.dumps({k: result[k] for k in ('case_id', 'status', 'check_seconds')}), flush=True)


if __name__ == '__main__':
    main()
