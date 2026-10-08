"""Exact synthetic controls for the deck checksum potential theorem.

Reads only its named protocol and its own source. No Eye or answer packet.
"""

from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/deck_checksum_potential_v1'


def transitive(actions, n):
    reached = {0}
    todo = [0]
    for j in todo:
        for t in actions:
            if t[j] not in reached:
                reached.add(t[j])
                todo.append(t[j])
    return len(reached) == n


def potential_exists(actions, deck, hold, weights, prime, deadline, state_cap):
    """Propagate F(q0)=0; a conflicting path proves inconsistency exactly."""
    assigned = {deck: 0}
    todo = deque([deck])
    while todo:
        if time.monotonic() > deadline:
            raise RuntimeError('UNKNOWN: frozen wall-time cap exceeded')
        q = todo.popleft()
        for t in actions:
            after = tuple(q[t[j]] for j in range(len(q)))
            value = (assigned[q] + weights[after[hold]]) % prime
            if after in assigned:
                if assigned[after] != value:
                    return False
            else:
                assigned[after] = value
                todo.append(after)
                if len(assigned) > state_cap:
                    raise RuntimeError('UNKNOWN: frozen per-case state cap exceeded')
    return True


def prediction(actions, weights, prime):
    # Used only on transitive groups in fields satisfying the theorem premises.
    if all(w % prime == 0 for w in weights):
        return True
    return sum(weights) % prime == 0 and len(actions) == 1


def multiplicative_order(a, n):
    x = 1
    for k in range(1, n):
        x = x * a % n
        if x == 1:
            return k
    raise AssertionError('non-unit or invalid modulus')


def main():
    source = Path(__file__).read_bytes()
    protocol_bytes = (OUT / 'PROTOCOL.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    if sha256(source).hexdigest() != protocol['source_sha256']:
        raise RuntimeError('Frozen source mismatch; do not overwrite the protocol')
    deadline = time.monotonic() + protocol['budget_seconds']
    counts = Counter()
    digest = sha256()

    def check(name, actions, deck, hold, weights, prime):
        if sum(counts.values()) >= protocol['case_cap']:
            raise RuntimeError('UNKNOWN: frozen case cap exceeded')
        assert transitive(actions, len(deck))
        actual = potential_exists(actions, deck, hold, weights, prime,
                                  deadline, protocol['state_cap'])
        expected = prediction(actions, weights, prime)
        if actual != expected:
            raise AssertionError((name, actions, deck, hold, weights, actual))
        counts[name + (':exists' if actual else ':impossible')] += 1
        row = [name, actions, deck, hold, weights, prime, actual]
        digest.update((json.dumps(row, separators=(',', ':')) + '\n').encode())

    arithmetic = {}
    for n, p in [(3, 5), (5, 7), (7, 17), (83, 101)]:
        order = multiplicative_order(p % n, n)
        assert order == n - 1 and p > n
        arithmetic[str(n)] = {'prime': p, 'multiplicative_order': order}
    arithmetic['83'].update({'18_squared_mod83': pow(18, 2, 83),
                             '18_to_41_mod83': pow(18, 41, 83),
                             'inverse83_mod101': pow(83, -1, 101)})

    # All action sets and all label weights for the complete 3-card analogue.
    perms3 = list(permutations(range(3)))
    for k in range(1, len(perms3) + 1):
        for actions in combinations(perms3, k):
            if transitive(actions, 3):
                for weights in product(range(5), repeat=3):
                    check('n3_all_action_sets_all_weights', actions,
                          (0, 1, 2), 0, weights, 5)

    # Separately vary every 3-card initial deck and hold at centered weights.
    for k in range(1, len(perms3) + 1):
        for actions in combinations(perms3, k):
            if transitive(actions, 3):
                for deck in perms3:
                    for hold in range(3):
                        check('n3_all_resets_holds', actions, deck, hold,
                              (4, 0, 1), 5)

    # Every single action and distinct pair on five cards, at two zero-sum
    # weights: injective centered numerals and a many-to-one sparse function.
    perms5 = list(permutations(range(5)))
    for k in (1, 2):
        for actions in combinations(perms5, k):
            if transitive(actions, 5):
                for name, weights in [('centered', (5, 6, 0, 1, 2)),
                                      ('sparse', (1, 6, 0, 0, 0))]:
                    check('n5_all_single_pair_' + name, actions,
                          tuple(range(5)), 0, weights, 7)

    # Direct 83-card cases; no S83 state-space enumeration is attempted.
    n, p = 83, 101
    cycle = tuple((i + 1) % n for i in range(n))
    reverse = tuple((i - 1) % n for i in range(n))
    shuffled = list(range(n))
    random.Random(20261008).shuffle(shuffled)
    decks = [tuple(range(n)), tuple(reversed(range(n))),
             tuple((2 * i + 3) % n for i in range(n)), tuple(shuffled)]
    square_mean = sum(i * i for i in range(n)) * pow(n, -1, p) % p
    weights83 = {
        'centered': tuple((i - 41) % p for i in range(n)),
        'sparse': (1, 100) + (0,) * 81,
        'quadratic': tuple((i * i - square_mean) % p for i in range(n)),
        'raw': tuple(range(n)),
        'zero': (0,) * n,
        'constant_nonzero': (1,) * n,
    }
    for deck in decks:
        for hold in (0, 41, 82):
            for name, weights in weights83.items():
                for actions in [(cycle,), (cycle, reverse)]:
                    check('n83_' + name, actions, deck, hold, weights, p)

    # Distinct actions generating a larger group, with zero and nonzero weight.
    n, p = 7, 17
    cycle = tuple((i + 1) % n for i in range(n))
    swap = (1, 0, 2, 3, 4, 5, 6)
    for weights in [(0,) * n, (1, 16, 0, 0, 0, 0, 0)]:
        check('n7_full_symmetric', (cycle, swap), tuple(range(n)), 3, weights, p)

    result = {
        'status': 'PASS_SYNTHETIC_CONTROLS_NOT_AN_EYE_EXCLUSION',
        'source_sha256': sha256(source).hexdigest(),
        'protocol_sha256': sha256(protocol_bytes).hexdigest(),
        'arithmetic': arithmetic,
        'counts': dict(sorted(counts.items())),
        'total_cases': sum(counts.values()),
        'ordered_case_digest_sha256': digest.hexdigest(),
        'failures': 0,
        'capped_cases': 0,
        'actual_eye_input_read': False,
        'limit': 'Finite controls audit equations; the universal claim is the written proof.',
    }
    (OUT / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
