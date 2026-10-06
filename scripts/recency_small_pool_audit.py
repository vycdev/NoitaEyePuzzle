"""Independent literal-projection audit of observed depth-one recency pools."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import re
import time

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results' / 'recency_small_pool_root_v1'
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = 'scratch/luna_breadth_brief_v3.md'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS = [98,102,117,101,136,123,118,119]
CAP = 55
MENU = {'pool_sizes': [1,2,3], 'labels': list(range(83)), 'candidates': 95367,
        'order': 'size, then lexicographic subset',
        'verdict_record': 'bytes([size, *subset, int(valid)])',
        'L': 'smallest enumerated legal size, otherwise lower bound 4',
        'bound': 'floor of exact rational sum(1/L), on observed classes only',
        'body_reset': 'independent', 'internal_reset_or_skips': False,
        'test_cap_seconds': CAP}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(out, name, value):
    with (out / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def stamp():
    return datetime.now(timezone.utc).isoformat()


def legal(bodies, pool):
    selected = set(pool)
    for body in bodies:
        previous = None
        for label in body:
            if label in selected:
                if previous == label:
                    return False
                previous = label
    return True


def scan(bodies, alphabet, cap=CAP):
    started = time.monotonic()
    digest = hashlib.sha256()
    tested = 0
    valid = {str(k): [] for k in (1,2,3)}
    lower = [4] * alphabet
    for size in (1,2,3):
        for subset in itertools.combinations(range(alphabet), size):
            if time.monotonic() - started >= cap:
                return {'status': 'UNKNOWN_TIME_CAP', 'tested': tested}
            verdict = legal(bodies, subset)
            digest.update(bytes([size, *subset, int(verdict)]))
            tested += 1
            if verdict:
                valid[str(size)].append(list(subset))
                for label in subset:
                    lower[label] = min(lower[label], size)
    total = sum((Fraction(1, v) for v in lower), Fraction())
    return {'status': 'COMPLETE', 'tested': tested,
            'verdict_stream_sha256': digest.hexdigest(),
            'legal_pools': valid, 'legal_counts': {k: len(v) for k,v in valid.items()},
            'per_label_L': lower, 'L_histogram': {str(v): lower.count(v) for v in range(1,5)},
            'reciprocal_sum': {'numerator': total.numerator, 'denominator': total.denominator},
            'observed_pool_upper_bound': total.numerator // total.denominator,
            'whole_alphabet_legal': legal(bodies, range(alphabet)),
            'elapsed_seconds': time.monotonic() - started}


def controls():
    out = BASE / 'controls'
    out.mkdir(parents=True, exist_ok=True)
    save(out, 'STARTED.json', {'utc': stamp(), 'source': pin(Path(__file__)),
                             'scope': 'synthetic only', 'menu': MENU})
    comparisons = 0
    # Independent interval criterion used only as a synthetic oracle.
    for length in range(8):
        for body in itertools.product(range(3), repeat=length):
            for mask in range(1,8):
                subset = {x for x in range(3) if mask >> x & 1}
                expected = True
                for label in subset:
                    positions = [i for i,x in enumerate(body) if x == label]
                    for left,right in zip(positions, positions[1:]):
                        if not any(x in subset for x in body[left+1:right]):
                            expected = False
                assert legal([body], subset) == expected
                comparisons += 1
    assert legal([[0],[0]], [0]) and not legal([[0,0]], [0])
    assert legal([[0,1,0]], [0,1]) and not legal([[0,1,0]], [0])
    assert legal([[0,1,1]], [0]) and not legal([[0,1,1]], [0,1])
    body = [x for a in range(0,80,2) for x in (a,a+1,a,a+1)] + [80,81,82]
    result = scan([body, list(reversed(body))], 83)
    assert result['status'] == 'COMPLETE' and result['tested'] == 95367
    assert result['per_label_L'] == [2]*80 + [1]*3
    assert result['observed_pool_upper_bound'] == 43
    save(out, 'result.json', {'status': 'PASS', 'source': pin(Path(__file__)),
                            'tiny_comparisons': comparisons, 'plant': result})
    save(out, 'COMPLETION.json', {'status': 'PASS', 'utc': stamp(),
                                'result': pin(out/'result.json')})
    print(json.dumps({'status': 'PASS', 'comparisons': comparisons, 'plant_bound': 43}))


def actual():
    out = BASE / 'actual'
    out.mkdir(parents=True, exist_ok=True)
    brief = (ROOT/BRIEF).read_text(encoding='utf-8')
    found = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, flags=re.M)
    assert len(found) == 1
    expected = found[0]
    assert expected == 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
    source = pin(Path(__file__))
    control = BASE/'controls'/'result.json'
    control_record = json.loads(control.read_bytes())
    assert control_record['status'] == 'PASS' and control_record['source'] == source
    save(out, 'STARTED.json', {'utc': stamp(), 'source': source, 'control': pin(control),
            'brief': pin(ROOT/BRIEF), 'input': INPUT, 'expected_sha256': expected, 'menu': MENU,
            'scope': 'Reused first eight bodies, markers omitted. No private fixture or ninth access.'})
    save(out, 'EXECUTION_STARTED.json', {'utc': stamp(), 'source': source, 'before_input_access': True})
    raw = (ROOT/INPUT).read_bytes()
    assert sha(raw) == expected
    rows = json.loads(raw)['body_rows']
    assert [row[0] for row in rows] == NAMES
    bodies = [row[1] for row in rows]
    assert [len(b) for b in bodies] == LENGTHS
    assert sorted(set(itertools.chain.from_iterable(bodies))) == list(range(83))
    result = scan(bodies, 83)
    result.update({'source': source, 'input_sha256': expected, 'body_names': NAMES,
                   'body_lengths': LENGTHS, 'menu': MENU})
    save(out, 'result.json', result)
    save(out, 'COMPLETION.json', {'status': result['status'], 'utc': stamp(),
                                'result': pin(out/'result.json')})
    print(json.dumps({k:v for k,v in result.items() if k not in ('legal_pools','per_label_L','menu')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('controls','actual'))
    args = parser.parse_args()
    {'controls': controls, 'actual': actual}[args.mode]()
