"""Recheck five bounded Luna findings from an already archived eight-body input.

This verifier imports no worker implementations and never opens RAW or the
ninth message. It is a replication of reported tests, not a new blind trial.
Run without --output to print JSON; an output file is created exclusively.
"""
import argparse
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/breadth_first_eight_v1.json'
INPUT_SHA = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'


def digits(label):
    assert 0 <= label < 125
    return label // 25, (label // 5) % 5, label % 5


def parse_prefix(stream, escape):
    leaves, position = [], 0
    while position < len(stream):
        if position + 2 > len(stream):
            return None
        pair = tuple(stream[position:position+2])
        position += 2
        if pair == escape:
            if position == len(stream):
                return None
            leaves.append(('E', stream[position]))
            position += 1
        else:
            leaves.append(('P', *pair))
    return leaves


def run():
    if not __debug__:
        raise RuntimeError('Verification requires assertions; do not use python -O.')
    blob = INPUT.read_bytes()
    assert hashlib.sha256(blob).hexdigest() == INPUT_SHA
    rows = json.loads(blob)['body_rows']
    assert len(rows) == 8 and sum(len(v) for _, v in rows) == 914
    assert all(0 <= c <= 82 for _, v in rows for c in v)
    bodies = [v for _, v in rows]

    phases = []
    for period in range(1, 33):
        counts = [len({body[i] for body in bodies
                       for i in range(phase, len(body), period)})
                  for phase in range(period)]
        phases.append({'period': period, 'phase_supports': counts,
                       'maximum': max(counts)})
    expected = [83,83,82,77,78,72,62,60,57,60,53,50,48,46,45,41,
                39,39,37,35,35,34,33,31,30,28,31,27,28,26,26,24]
    assert [r['maximum'] for r in phases] == expected

    differences = Counter()
    for body in bodies:
        for a, b in zip(body, body[1:]):
            differences[tuple((y-x) % 5 for x, y in zip(digits(a), digits(b)))] += 1
    assert sum(differences.values()) == 906 and len(differences) == 124
    assert (0, 0, 0) not in differences

    prefix = []
    for escape in itertools.product(range(5), repeat=2):
        for reverse in (False, True):
            decoded = []
            for body in bodies:
                stream = [d for c in body for d in digits(c)]
                decoded.append(parse_prefix(stream[::-1] if reverse else stream, escape))
            if all(v is not None for v in decoded):
                prefix.append({'escape': list(escape), 'reverse': reverse,
                               'lengths': [len(v) for v in decoded],
                               'pooled_leaves': len(set(itertools.chain.from_iterable(decoded)))})
    assert [(r['escape'], r['reverse']) for r in prefix] == [
        ([0,3], True), ([1,0], True), ([1,3], True), ([4,0], True)]
    assert [r['lengths'] for r in prefix] == [
        [144,150,171,150,196,181,172,177], [144,150,170,147,199,180,172,173],
        [141,149,170,147,201,180,175,174], [145,152,171,150,200,182,173,174]]
    assert all(r['pooled_leaves'] == 29 for r in prefix)

    points = [digits(body[i])+digits(body[i+1]) for body in bodies
              for i in range(0, len(body)-1, 2)]
    histogram = Counter()
    for form in itertools.product(range(5), repeat=6):
        if next((x for x in form if x), 0) != 1:
            continue
        support = {sum(x*y for x, y in zip(point, form)) % 5 for point in points}
        histogram[len(support)] += 1
    assert len(points) == 455 and histogram == {4: 2, 5: 3904}

    # Post-affine symbol normalization p -> (p-p(0))/(p(1)-p(0)) reduces
    # all 120 global digit permutations to these six representatives.
    permutations = [(0,1)+tail for tail in itertools.permutations((2,3,4))]
    classes = Counter()
    for p in itertools.permutations(range(5)):
        inv = pow((p[1]-p[0]) % 5, -1, 5)
        classes[tuple((v-p[0])*inv % 5 for v in p)] += 1
    assert set(classes) == set(permutations) and set(classes.values()) == {20}
    forms = [a for a in itertools.product(range(5), repeat=6)
             if next((v for v in a if v), 0) == 1]
    affine_cases = []
    for name, body in rows:
        for p in permutations:
            converted = [tuple(p[d] for d in digits(n)) for n in body]
            for offset in (0,1):
                pairs = [converted[i]+converted[i+1]
                         for i in range(offset,len(body)-1,2)]
                minimum = 4
                for a,b,c,d,e,f in forms:
                    mask = 0
                    for u,v,w,x,y,z in pairs:
                        mask |= 1 << ((a*u+b*v+c*w+d*x+e*y+f*z) % 5)
                        # Clipping supplies a lower bound, not an exact histogram.
                        if mask.bit_count() >= 4:
                            break
                    minimum = min(minimum, mask.bit_count())
                witness = min(len({v[0] for v in pairs}), len({v[3] for v in pairs}))
                # The lower bound and explicit coordinate witness coincide.
                assert minimum == witness == 4
                affine_cases.append({'body':name, 'digit_permutation':list(p),
                                     'offset':offset, 'blocks':len(pairs), 'minimum_support':4})
    assert len(affine_cases) == 96 and sum(c['blocks'] for c in affine_cases) == 5436

    # Turtle headings 0,1,2,3 mean east,north,west,south.
    closure_counts = [0] * 8
    common_closures = []
    for commands in itertools.permutations('FBLRN'):
        closes = []
        for body in bodies:
            x = y = heading = 0
            for c in body:
                for d in digits(c):
                    command = commands[d]
                    if command in 'LR':
                        heading = (heading + (1 if command == 'L' else -1)) % 4
                    elif command in 'FB':
                        delta = 1 if command == 'F' else -1
                        dx, dy = ((1,0),(0,1),(-1,0),(0,-1))[heading]
                        x, y = x+delta*dx, y+delta*dy
            closes.append(x == y == 0)
        closure_counts = [a+int(b) for a, b in zip(closure_counts, closes)]
        if all(closes):
            common_closures.append(commands)
    assert closure_counts == [0,0,4,0,0,0,0,0] and not common_closures
    return {'status': 'PASS', 'verification_only': True,
            'input': str(INPUT.relative_to(ROOT)).replace('\\','/'),
            'input_sha256': INPUT_SHA, 'body_names': [n for n, _ in rows],
            'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'ninth_read': False, 'solution_recovered': False,
            'periodic_injective_support': phases,
            'coordinate_difference': {'events': 906, 'support': 124},
            'prefix_grammar': {'settings': 50, 'survivors': prefix},
            'affine_pair_blocks': {'blocks': 455, 'forms': 3906,
                                   'support_histogram': dict(histogram)},
            'affine_renamings_and_offsets': {'cases':affine_cases,
                'forms_per_case':3906, 'functional_evaluations':374976,
                'method':'Support lower bound clipped at4 plus explicit four-value coordinate witness.',
                'scope':'Each body may independently choose a digit permutation, pair offset, affine map and shift; contiguous plaintext ranks0..29 still required.'},
            'turtle_closure': {'assignments': 120, 'per_body_closing_assignments': closure_counts,
                               'all_body_closing_assignments': 0},
            'limits': 'Exact checks of specified models only. Prefix survivors are compatible parses, not plaintext. No general language or representation exclusion.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = run()
    payload = json.dumps(result, indent=2) + '\n'
    if args.output:
        with args.output.open('x', encoding='utf-8', newline='\n') as f:
            f.write(payload)
        print(json.dumps({'status': result['status'], 'output': str(args.output)}))
    else:
        print(payload, end='')
