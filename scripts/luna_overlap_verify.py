"""Independent stationary injective overlapping-codeword consistency audit."""
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/breadth_first_eight_v1.json'
DIGEST = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'


def inspect(streams, width, overlap):
    labels = sorted({x for stream in streams for x in stream})
    parent = {(x, j): (x, j) for x in labels for j in range(width)}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for stream in streams:
        for a, b in zip(stream, stream[1:]):
            for j in range(overlap):
                x, y = find((a, width-overlap+j)), find((b, j))
                if x != y:
                    parent[y] = x
    tuples = {x: tuple(find((x, j)) for j in range(width)) for x in labels}
    groups = {}
    collision = None
    for x in labels:
        word = tuples[x]
        if word in groups and collision is None:
            collision = [groups[word], x]
        groups[word] = x
    result = {'width': width, 'overlap': overlap, 'labels': len(labels),
              'equivalence_classes': len({find(x) for x in parent}),
              'forced_codeword_collision': collision,
              'injective_codebook_impossible': collision is not None}
    if width == 3 and overlap == 1:
        # Equal forced outer characters demand distinct middle characters.
        outer = Counter((word[0], word[2]) for word in tuples.values())
        result['necessary_plaintext_alphabet_lower_bound'] = max(outer.values(), default=0)
        result['unbounded_alphabet_test_is_tautological'] = True
    return result


def controls():
    count = 0
    for width, overlap in ((2, 1), (3, 2), (3, 1)):
        rng = random.Random(720000 + width*10 + overlap)
        plain = [rng.randrange(5) for _ in range(200)]
        dictionary, labels = {}, []
        for t in range(0, len(plain)-width+1, width-overlap):
            word = tuple(plain[t:t+width])
            if word not in dictionary:
                dictionary[word] = len(dictionary)
            labels.append(dictionary[word])
        if inspect([labels], width, overlap)['injective_codebook_impossible']:
            raise RuntimeError('valid generated overlapping codewords rejected')
        count += 1
    for width in (2, 3):
        check = inspect([[0, 1, 0, 2, 0]], width, width-1)
        if check['forced_codeword_collision'] != [1, 2]:
            raise RuntimeError('explicit forced collision not detected')
        count += 1
    # This directed graph includes a loop and has three distinct edges.
    if inspect([[0, 1, 2, 0, 1, 2]], 2, 1)['injective_codebook_impossible']:
        raise RuntimeError('valid loop-allowed graph rejected')
    count += 1
    # With unlimited characters, (0,label,0) satisfies any overlap-one stream.
    arbitrary = [0, 1, 0, 2, 0, 0, 82, 4, 82]
    if inspect([arbitrary], 3, 1)['injective_codebook_impossible']:
        raise RuntimeError('tautological overlap-one construction rejected')
    return count + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output-dir', type=Path, required=True)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    spec = {'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'input': str(INPUT.relative_to(ROOT)), 'input_sha256': DIGEST,
            'menus': [[2, 1], [3, 2], [3, 1]], 'scope': 'each body independently and shared codebook pooled without boundary joins',
            'model': 'stationary injective label-to-character-tuple map; exact suffix/prefix overlap; loops allowed',
            'decision': 'distinct labels forced to identical tuples exclude injectivity for any alphabet',
            'extension': 'overlap1 has distinct middle positions; forced equal outer pairs bound necessary alphabet size',
            'ninth_read': False, 'controls': 'three generated valid streams, two collisions, a loop and universal construction'}
    with (args.output_dir / 'STARTED.json').open('x', encoding='utf-8') as f:
        json.dump(spec, f, indent=2)
    passed = controls()
    raw = INPUT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise RuntimeError('input hash changed')
    rows = json.loads(raw)['body_rows']
    if len(rows) != 8 or sum(len(x) for _, x in rows) != 914:
        raise RuntimeError('unexpected input projection')
    cases = []
    for width, overlap in spec['menus']:
        for name, seq in rows:
            cases.append({'scope': name, **inspect([seq], width, overlap)})
        cases.append({'scope': 'pooled_eight_separate_streams', **inspect([seq for _,seq in rows], width, overlap)})
    out = {'spec': spec, 'controls_passed': passed, 'cases': cases,
           'limits': 'Does not exclude homophonic/noninjective codeword maps, alternative reading orders, variable codeword lengths or other overlaps.'}
    with (args.output_dir / 'result.json').open('x', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print(json.dumps({'controls_passed': passed, 'cases': len(cases),
                      'summaries': [{'width': w, 'overlap': o,
                       'collision_cases': sum(c['injective_codebook_impossible'] for c in cases if c['width']==w and c['overlap']==o),
                       'alphabet_lower_bounds': [c.get('necessary_plaintext_alphabet_lower_bound') for c in cases if c['width']==w and c['overlap']==o]}
                        for w,o in spec['menus']]}))


if __name__ == '__main__':
    main()
