"""Independent scalar-index scan of a short first coordinate block, then fixed widths."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = 'scratch/luna_breadth_brief_v3.md'
ENCODER = 'results/decision_tree_checkpoint_v1/review.py'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
PERMS = list(itertools.permutations(range(3)))
CAP = 55.0
MENU = {'permutations': [list(p) for p in PERMS], 'reverse': [False, True],
    'period': '1..n inclusive', 'phase': '0..period-1 inclusive',
    'loop_order': 'permutation index, reverse, period, phase; each ascending',
    'record_bytes': '[permutation_index,int(reverse),period,phase,support] followed by the n decoded values as bytes',
    'settings': sum(6*n*(n+1) for n in LENGTHS), 'support_limit': 30,
    'cap_seconds_per_body_command': CAP}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(out, name, obj):
    with (out/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def stamp():
    return datetime.now(timezone.utc).isoformat()


def identity(relative):
    return {'path': relative, 'sha256': sha((ROOT/relative).read_bytes())}


def checked_file(record):
    path = (ROOT/record['path']).resolve()
    assert path.is_relative_to(ROOT) and 'scratch' not in path.relative_to(ROOT).parts
    raw = path.read_bytes()
    assert sha(raw) == record['sha256'], record['path']
    return raw


def transformed_digits(body, perm, reverse):
    # Index back to the original tokens; no decoder or helper from the producer.
    n = 3*len(body)
    powers = (25, 5, 1)
    result = []
    for output_index in range(n):
        source_index = n-1-output_index if reverse else output_index
        token, slot = divmod(source_index, 3)
        result.append(body[token] // powers[perm[slot]] % 5)
    return result


def decode_stream(stream, period, phase):
    n = len(stream)//3
    decoded = bytearray(n)
    start = 0
    width = phase or period
    while start < n:
        width = min(width, n-start)
        first = 3*start
        second = first+width
        third = second+width
        for i in range(width):
            decoded[start+i] = 25*stream[first+i] + 5*stream[second+i] + stream[third+i]
        start += width
        width = period
    return bytes(decoded)


def scan(body, cap):
    started = time.monotonic()
    digest = hashlib.sha256()
    count = under = 0
    best = None
    minimum = 126
    completed = True
    for pi, perm in enumerate(PERMS):
        for reverse in (False, True):
            stream = transformed_digits(body, perm, reverse)
            for period in range(1, len(body)+1):
                for phase in range(period):
                    if time.monotonic()-started >= cap:
                        completed = False
                        return {'status': 'UNKNOWN_TIME_CAP', 'settings': count,
                            'partial_vector_stream_sha256': digest.hexdigest(),
                            'elapsed_seconds': time.monotonic()-started}
                    vector = decode_stream(stream, period, phase)
                    support = len(set(vector))
                    digest.update(bytes((pi, int(reverse), period, phase, support))+vector)
                    count += 1
                    under += support <= 30
                    if support < minimum:
                        minimum = support
                        best = {'permutation_index': pi, 'permutation': list(perm),
                            'reverse': reverse, 'period': period, 'phase': phase,
                            'vector': list(vector)}
    assert completed and count == 6*len(body)*(len(body)+1)
    return {'status': 'COMPLETE_FINITE_MENU', 'settings': count, 'minimum_support': minimum,
        'first_argmin': best, 'support_le30_count': under,
        'vector_stream_sha256': digest.hexdigest(), 'elapsed_seconds': time.monotonic()-started}


def controls(out):
    out.mkdir(exist_ok=False)
    save(out, 'STARTED.json', {'utc': stamp(), 'source': identity(Path(__file__).relative_to(ROOT).as_posix()),
        'encoder': identity(ENCODER), 'scope': 'Synthetic only; inverse encoder extracted by AST, no module-level execution.',
        'lengths': list(range(1, 21)), 'menu': MENU,
        'full_domain_cases': 'n=125; B=1,7,19,125; q in sorted({0,B-1}); all permutations and directions.'})
    tree = ast.parse((ROOT/ENCODER).read_text(encoding='utf-8-sig'))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'framing_inverse']
    assert len(functions) == 1
    env = {}
    exec(compile(ast.Module(body=functions, type_ignores=[]), ENCODER, 'exec'), env)
    encode = env['framing_inverse']
    cases = 0
    for n in range(1, 21):
        plain = [(37*i+11*n) % 125 for i in range(n)]
        for perm in PERMS:
            for reverse in (False, True):
                for period in range(1, n+1):
                    for phase in range(period):
                        body = encode(plain, perm, reverse, period, phase)
                        assert decode_stream(transformed_digits(body, perm, reverse), period, phase) == bytes(plain)
                        cases += 1
    full = list(range(125))
    full_cases = 0
    for period in (1, 7, 19, 125):
        for phase in sorted({0, period-1}):
            for perm in PERMS:
                for reverse in (False, True):
                    body = encode(full, perm, reverse, period, phase)
                    assert decode_stream(transformed_digits(body, perm, reverse), period, phase) == bytes(full)
                    full_cases += 1
    # Independently build the entire tiny-menu byte stream, including its framing.
    body = [1, 7, 23, 48, 82]
    reference = hashlib.sha256()
    reference_min = 126
    for pi, perm in enumerate(PERMS):
        for reverse in (False, True):
            ds = [((v//25, v//5%5, v%5)[slot]) for v in body for slot in perm]
            if reverse:
                ds.reverse()
            for period in range(1, len(body)+1):
                for phase in range(period):
                    widths = ([phase] if phase else [])
                    left = len(body)-phase
                    widths += [min(period, left-i) for i in range(0, left, period)]
                    vector = []; at = 0
                    for w in widths:
                        chunk = ds[at:at+3*w]; at += 3*w
                        vector.extend(25*a+5*b+c for a,b,c in zip(chunk[:w], chunk[w:2*w], chunk[2*w:]))
                    reference.update(bytes([pi, int(reverse), period, phase, len(set(vector))])+bytes(vector))
                    reference_min = min(reference_min, len(set(vector)))
    scanned = scan(body, CAP)
    assert scanned['status'] == 'COMPLETE_FINITE_MENU'
    assert reference.hexdigest() == scanned['vector_stream_sha256']
    assert reference_min == scanned['minimum_support']
    r = {'status': 'PASS_SYNTHETIC', 'roundtrips': cases, 'all125_roundtrips': full_cases,
        'tiny_scanner_records_compared': scanned['settings'], 'tiny_stream_sha256': reference.hexdigest(),
        'actual_input_access': False}
    save(out, 'result.json', r)
    save(out, 'COMPLETION.json', {'status': 'PASS_SYNTHETIC', 'result': identity((out/'result.json').relative_to(ROOT).as_posix())})
    print(json.dumps(r))


def expected_digest():
    brief = (ROOT/BRIEF).read_text(encoding='utf-8-sig')
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})\s*$', brief, re.M)
    assert len(matches) == 1
    return matches[0]


def freeze(out, controls_path):
    expected = expected_digest()
    cp = ROOT/controls_path/'COMPLETION.json'
    receipt = json.loads(cp.read_bytes())
    assert receipt['status'] == 'PASS_SYNTHETIC'
    checked_file(receipt['result'])
    control_start = json.loads((cp.parent/'STARTED.json').read_bytes())
    checked_file(control_start['source'])
    out.mkdir(exist_ok=False)
    save(out, 'STARTED.json', {'utc': stamp(), 'source': identity(Path(__file__).relative_to(ROOT).as_posix()),
        'controls': identity(cp.relative_to(ROOT).as_posix()),
        'control_start': identity((cp.parent/'STARTED.json').relative_to(ROOT).as_posix()),
        'input_path': INPUT, 'input_sha256_from_brief': expected, 'names': NAMES, 'lengths': LENGTHS,
        'model': 'Each body independently selects a fixed input-digit-slot permutation, whole-digit direction, period B and leading-short-block width q. q=0 aligned; q>0 serializes the first q-token block in its own three rows; subsequent widths B, actual-width last block. No inverse output-slot permutation.',
        'menu': MENU, 'larger_periods': 'B>n: q<n gives the same two blocks as B=n,q; q>=n gives one whole-body block. Thus B<=n is sufficient.',
        'execution': 'Eight separate body commands use one frozen menu. Every command has an exclusive BODY_STARTED_i before input access and a 55s scan cap. No retries within an attempt.',
        'decision': 'Only eight COMPLETE results permit a whole-menu claim; per-body minimum >30 excludes the shared injective <=30 codebook. All minima <=30 supplies no pooled feasibility or key.',
        'scope': 'Reused first eight, markers omitted; not blind. No ninth, raw corpus, private fixture, or language fitting.'})
    print(json.dumps({'status': 'FROZEN_BEFORE_INPUT', 'out': str(out), 'source_sha256': sha(Path(__file__).read_bytes()), 'settings': MENU['settings']}))


def protocol(out):
    p = json.loads((out/'STARTED.json').read_bytes())
    checked_file(p['source'])
    controls = json.loads(checked_file(p['controls']))
    assert controls['status'] == 'PASS_SYNTHETIC'
    checked_file(controls['result'])
    control_start = json.loads(checked_file(p['control_start']))
    checked_file(control_start['source'])
    assert p['menu'] == MENU and p['names'] == NAMES and p['lengths'] == LENGTHS
    assert p['input_path'] == INPUT and p['input_sha256_from_brief'] == expected_digest()
    return p


def actual(out, index):
    assert index in range(8)
    p = protocol(out)
    save(out, f'BODY_STARTED_{index}.json', {'utc': stamp(), 'index': index,
        'protocol': identity((out/'STARTED.json').relative_to(ROOT).as_posix())})
    raw = (ROOT/INPUT).read_bytes()
    assert sha(raw) == p['input_sha256_from_brief']
    rows = json.loads(raw.decode('utf-8-sig'))['body_rows']
    assert [name for name,_ in rows] == NAMES and [len(body) for _,body in rows] == LENGTHS
    assert all(type(v) is int and 0 <= v < 83 for _,body in rows for v in body)
    assert {v for _,body in rows for v in body} == set(range(83))
    result = scan(rows[index][1], CAP)
    result.update({'name': NAMES[index], 'length': LENGTHS[index], 'input_sha256': sha(raw)})
    save(out, f'body_{index}.json', result)
    print(json.dumps({'name': result['name'], 'status': result['status'],
        'settings': result['settings'], 'elapsed_seconds': result['elapsed_seconds']}))


def finish(out):
    p = protocol(out)
    results = []
    for index in range(8):
        r = json.loads((out/f'body_{index}.json').read_bytes())
        assert r['name'] == NAMES[index] and r['length'] == LENGTHS[index]
        assert r['input_sha256'] == p['input_sha256_from_brief']
        results.append(r)
    complete = all(r['status'] == 'COMPLETE_FINITE_MENU' for r in results)
    result = {'status': 'COMPLETE_FINITE_MENU' if complete else 'UNKNOWN_INCOMPLETE_MENU',
        'bodies': results, 'settings_checked': sum(r['settings'] for r in results),
        'input_sha256': p['input_sha256_from_brief'], 'key_or_plaintext': False}
    if complete:
        assert result['settings_checked'] == MENU['settings']
        result.update({'per_body_minima': [r['minimum_support'] for r in results],
            'shared_support_lower_bound': max(r['minimum_support'] for r in results),
            'support_le30_survivors': sum(r['support_le30_count'] for r in results)})
    save(out, 'result.json', result)
    save(out, 'COMPLETION.json', {'status': result['status'], 'result': identity((out/'result.json').relative_to(ROOT).as_posix())})
    print(json.dumps({k:v for k,v in result.items() if k != 'bodies'}))


if __name__ == '__main__':
    assert sys.flags.optimize == 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'freeze', 'actual', 'finish'])
    parser.add_argument('--out', required=True)
    parser.add_argument('--controls')
    parser.add_argument('--body', type=int)
    args = parser.parse_args()
    out = (ROOT/args.out).resolve()
    assert out.is_relative_to(ROOT/'results')
    if args.mode == 'controls': controls(out)
    elif args.mode == 'freeze': freeze(out, args.controls)
    elif args.mode == 'actual': actual(out, args.body)
    else: finish(out)
