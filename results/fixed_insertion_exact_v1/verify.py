"""Independent tiny oracle and replay review; generated and saved controls only."""
import hashlib
import importlib.util
import itertools
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUTS = [ROOT / 'results/fixed_insertion_generalization_v1/RESULT.json',
          ROOT / 'results/fixed_insertion_recovery_v1/attempt6/RESULT.json']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def move(state, rank, depth):
    step = 1 if rank < depth else -1
    for i in range(rank, depth, step):
        state[i], state[i + step] = state[i + step], state[i]


def encode(deck, depth, key, text):
    state = list(deck)
    output = []
    for char in text:
        rank = key[char]
        output.append(state[rank])
        move(state, rank, depth)
    return tuple(output)


def check_witness(result, plains, ciphers, n):
    deck, depth, key = (result[k] for k in ('initial_deck', 'insertion_rank', 'rank_map'))
    assert sorted(deck) == list(range(n)) and 0 <= depth < n
    used = set(''.join(plains))
    assert set(key) == used and len(set(key.values())) == len(used)
    assert all(type(rank) is int and 0 <= rank < n for rank in key.values())
    inverse = {rank: char for char, rank in key.items()}
    for plain, cipher in zip(plains, ciphers):
        state = list(deck)
        decoded = []
        for card in cipher:
            rank = state.index(card)
            decoded.append(inverse[rank])
            move(state, rank, depth)
        assert ''.join(decoded) == plain
        assert encode(deck, depth, key, plain) == tuple(cipher)


def main():
    paths = [Path(__file__), HERE / 'solver.py', *INPUTS]
    pins = {str(p.relative_to(ROOT)): digest(p) for p in paths}
    save('STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'source_and_input_sha256': pins,
        'scope': 'Only generated and saved constructed controls. No actual Eye or source books.',
        'menu': {
            'tiny': 'N=2; all ordered pairs of A-prefixed A/B words of lengths1..3; all cipher words with first label0; all decks, depths, and injective keys for truth.',
            'saved_controls': 'Every case in the frozen 20-case generalization and 8-case attempt6 results; original and fresh-solver witnesses decoded with adjacent swaps.',
            'node_cap': 200000,
            'schema_and_caps': 'Nine fixed invalid inputs; one cap0 valid candidate; singleton N20 nullity cap; used alphabet>N.'
        },
        'decision': 'Require exact oracle classification with no UNKNOWN for N2; every saved positive MATCH; caps UNKNOWN and malformed schema ValueError.'
    })
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins})
    spec = importlib.util.spec_from_file_location('exact', HERE / 'solver.py')
    exact = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exact)
    words = ['A' + ''.join(tail) for length in (1, 2, 3)
             for tail in itertools.product('AB', repeat=length - 1)]
    counts = Counter()
    worlds = 0
    for plains in itertools.product(words, repeat=2):
        chars = sorted(set(''.join(plains)))
        truth = set()
        for deck in itertools.permutations(range(2)):
            for depth in range(2):
                for ranks in itertools.permutations(range(2), len(chars)):
                    key = dict(zip(chars, ranks))
                    pair = tuple(encode(deck, depth, key, p) for p in plains)
                    worlds += 1
                    if pair[0][0] == pair[1][0] == 0:
                        truth.add(pair)
        candidates = [[(0,) + tail for tail in itertools.product(range(2), repeat=len(p) - 1)] for p in plains]
        for ciphers in itertools.product(*candidates):
            answer = exact.recover(ciphers, plains, 2)
            wanted = 'MATCH' if ciphers in truth else 'EXCLUDED'
            assert answer['status'] == wanted, (plains, ciphers, wanted, answer)
            counts[wanted] += 1
            if wanted == 'MATCH':
                check_witness(answer, plains, ciphers, 2)
    assert sum(counts.values()) == 441
    replay = []
    events = 0
    for source in INPUTS:
        result = json.loads(source.read_text(encoding='utf-8'))
        for i, case in enumerate(result['cases']):
            n = case['N']
            plains, ciphers = case['plaintext_bodies'], case['ciphertext_bodies']
            check_witness(case['witness'], plains, ciphers, n)
            answer = exact.recover(ciphers, plains, n)
            assert answer['status'] == 'MATCH', (source, i, answer)
            check_witness(answer, plains, ciphers, n)
            events += sum(map(len, plains))
            replay.append({'source': str(source.relative_to(ROOT)), 'case': i, 'N': n,
                           'status': answer['status'], 'partial_nodes': answer['partial_nodes'],
                           'insertion_rank': answer['insertion_rank']})
    invalid = [([], [], 2), ([[0]], [], 2), ([[]], [''], 2), ([[0]], ['AA'], 2),
               ([[2]], ['A'], 2), ([[False]], ['A'], 2), ([[0]], [['AA']], 2),
               ([[0], [1]], ['A', 'A'], 2), ([[0], [0]], ['A', 'B'], 2)]
    for args in invalid:
        try:
            exact.recover(*args)
        except ValueError:
            pass
        else:
            raise AssertionError(('malformed input was accepted', args))
    cap = exact.recover([[0, 1]], ['AB'], 2, node_cap=0)
    nullity = exact.recover([[0]], ['A'], 20)
    alphabet = exact.recover([[0, 1, 0]], ['ABC'], 2)
    assert cap['status'] == nullity['status'] == 'UNKNOWN'
    assert alphabet['status'] == 'EXCLUDED'
    for p in paths:
        assert digest(p) == pins[str(p.relative_to(ROOT))]
    save('RESULT.json', {'status': 'PASS_SCOPED_CONTROLS', 'goal': 'ACTIVE_UNSOLVED',
                        'pins': pins, 'tiny_counts': dict(counts), 'tiny_key_worlds': worlds,
                        'saved_positive_cases': len(replay), 'events_decoded_per_solver': events,
                        'replay': replay, 'malformed_cases': len(invalid),
                        'node_cap_result': cap, 'nullity_cap_result': nullity,
                        'alphabet_result': alphabet,
                        'limits': ['N2 oracle plus fixed saved controls do not prove general correctness.',
                                   'Known plaintext required; no actual Eye compatibility or plaintext.']})
    print(json.dumps({'tiny': dict(counts), 'saved_positive_cases': len(replay), 'events': events}))


if __name__ == '__main__':
    main()
