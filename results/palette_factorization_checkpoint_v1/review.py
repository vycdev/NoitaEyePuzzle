"""Independent literal witnesses and small factorization checks, synthetic only."""
import hashlib
import itertools
import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PRODUCER = ROOT / 'results/insertion_first_order_v1/attempt_04'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    files = [Path(__file__), PRODUCER / 'RESULT.json', PRODUCER / 'INPUTS.json', PRODUCER / 'STARTED.json']
    save('STARTED.json', {'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in files},
        'scope': 'Saved generated controls only; no Eye input. New tiny literal oracle N2..7, k=0, floor(N/2), N-1; seed2026100970.'})
    save('EXECUTION.json', {'started_sha256': sha(OUT / 'STARTED.json')})
    for relative, expected in json.loads((PRODUCER / 'STARTED.json').read_bytes())['pins'].items():
        assert sha(ROOT / relative) == expected, relative
    inputs = json.loads((PRODUCER / 'INPUTS.json').read_bytes())
    results = json.loads((PRODUCER / 'RESULT.json').read_bytes())['cases']
    cases = []
    for inp, result in zip(inputs, results):
        row = {'index': inp['index'], 'status': result['status']}
        if result['status'] == 'MATCH':
            initial = result['initial_deck_witness']
            assert sorted(initial) == list(range(inp['n']))
            used = set()
            events = 0
            for body, trace in zip(inp['cipher_bodies'], result['rank_traces']):
                deck = initial[:]
                emitted = []
                assert len(trace['ranks_all_t']) == len(body)
                for t, rank in enumerate(trace['ranks_all_t']):
                    emitted.append(deck.pop(rank))
                    used.add(rank)
                    deck.insert(inp['k'], emitted[-1])
                    assert deck == trace['states_all_t'][t]
                    if t == 0:
                        assert deck == result['postfirst_deck']
                assert emitted == body and deck == trace['ending_deck']
                events += len(body)
            assert events == 914 and len(used) <= inp['inventory_m']
            assert sorted(used) == result['actual_used_rankset']
            assert used <= set(result['rank_palette_witness'])
            row.update({'literal_encoder_events': events, 'used_ranks': len(used),
                        'minimum_proven': result['minimum_additions_proven']})
        cases.append(row)
    # No formula or producer helper is used: enumerate complete post-first
    # decks and move the emitted label literally at each event.
    rng = random.Random(2026100970)
    oracle_cases = literal_events = 0
    for n in range(2, 8):
        for k in sorted({0, n // 2, n - 1}):
            other = list(range(1, n))
            rng.shuffle(other)
            left, right = other[:k], other[k:]
            bodies = [[0] + [rng.randrange(n) for _ in range(10)] for _ in range(2)]
            repeat_reference = None
            measurements = []
            for lo in itertools.permutations(left):
                for ro in itertools.permutations(right):
                    post = list(lo) + [0] + list(ro)
                    repeated, first_left, first_right = [], set(), set()
                    for body in bodies:
                        deck, seen = post[:], {0}
                        for label in body[1:]:
                            rank = deck.index(label)
                            if label in seen:
                                repeated.append(rank)
                            elif label in left:
                                assert rank < k
                                first_left.add(rank)
                            else:
                                assert rank > k
                                first_right.add(rank)
                            seen.add(label)
                            deck.pop(rank)
                            deck.insert(k, label)
                            literal_events += 1
                    if repeat_reference is None:
                        repeat_reference = repeated
                    assert repeated == repeat_reference
                    mandatory = set(repeated)
                    new_left, new_right = first_left - mandatory, first_right - mandatory
                    assert not new_left & new_right
                    measurements.append((len(new_left), len(new_right), len(new_left | new_right)))
            assert min(x[2] for x in measurements) == min(x[0] for x in measurements) + min(x[1] for x in measurements)
            oracle_cases += 1
    save('VERIFICATION.json', {'status': 'PASS', 'full_control_cases': cases,
        'full_unknown_palette_witnesses': sum(x['status'] == 'MATCH' for x in cases),
        'full_encoder_events': sum(x.get('literal_encoder_events', 0) for x in cases),
        'tiny_factorization_cases': oracle_cases, 'tiny_literal_events': literal_events,
        'scope': 'Unknown palettes recovered on two reused synthetic controls with supplied selected sides. No actual decoder, key semantics, minimality, or blind validation.'})
    print(json.dumps({'status': 'PASS', 'full_witnesses': 2, 'tiny_cases': oracle_cases, 'tiny_literal_events': literal_events}))


if __name__ == '__main__':
    main()
