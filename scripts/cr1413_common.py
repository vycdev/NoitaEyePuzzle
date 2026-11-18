"""Local-only preparation, provenance and physical checks for COPYRUNG."""
import ast
import collections
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import time
import unicodedata

from lb1394_common import evaluate_witness, parse_packet

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/copyrung_1413_20261118'
WORK = ROOT / 'generated/cr1413'
EYE = ROOT / 'results/eyegeom_1279_20261110'
LONG = ROOT / 'results/longbudget_1394_20261117'
FAST = ROOT / 'results/nodecost2_1393_20261117'
FRESH = ROOT / 'results/freshgate716c_1412_20261118'
GUARD = ROOT / 'results/guard38_1404_20261118'
FRACTIONS = {'7_16': (7, 16), '3_8': (3, 8), '1_4': (1, 4)}
DEV_CASES = ('en0', 'en1', 'fi0', 'fi1')
N, A = 29, 27
HARD = 14400
FLAGS = ('-O3', '-std=c++17', '-Wno-deprecated-declarations')


def setup():
    os.chdir(ROOT)
    for name in ('tmp', 'cache'):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[key] = '1'
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str(WORK / 'tmp')
    for key in ('XDG_CACHE_HOME', 'CLANG_MODULE_CACHE_PATH', 'PYTHONPYCACHEPREFIX'):
        os.environ[key] = str(WORK / 'cache')


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')
    tmp.replace(path)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def pin(path):
    return {'path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size, 'sha256': sha(path)}


def verify(spec, path=None):
    path = path if path is not None else ROOT / spec['path']
    actual = pin(path)
    assert (actual['bytes'], actual['sha256']) == (spec['bytes'], spec['sha256']), actual
    return actual


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def elapsed():
    return awake() - load(OUT / 'START.json')['monotonic']


def checkpoint(name, **fields):
    row = dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=elapsed(),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f'{name}.json', row)
    print(name, round(row['awake_seconds'], 3), flush=True)
    return row


def begin(name, required=0, **fields):
    row = checkpoint(name, **fields)
    if row['awake_seconds'] + required > HARD:
        raise TimeoutError(f'Insufficient awake time for {name} ({required}s required)')
    if row['free_bytes'] < 6 * 1024**3:
        raise OSError('Free space below 6 GiB')


def asset(name):
    if name == 'refill':
        return FRESH / 'generated/intake/assets/refill'
    return LONG.parents[1] / 'generated/lb1394/assets' / name


def revealed():
    plan = load(LONG / 'PLAN.json')
    data, = (row['input'] for row in plan['cases'] if row['case'] == '1389_en0')
    book = load(LONG / 'BULK_MANIFEST.json')
    name = 'generated/lb1394/answers/1389_en0.json'
    truth, = (row for row in book['files'] if row['path'] == name)
    return data, truth


def stage0():
    begin('STAGE0_BEGIN')
    run = load(FRESH / 'RUN_FREEZE.json')
    verify(run['stage0'])
    fast = load(FAST / 'BUILD_fast.json')
    for spec in [fast['patch'], *fast['headers']]:
        verify(spec)
    assert run['assets'][0]['sha256'] == fast['binary']['sha256']
    assets = [verify(item, asset(Path(item['path']).name)) for item in run['assets']]
    protocol = load(EYE / 'PROTOCOL.json')
    geometry = verify(protocol['geometry'])
    dev = load(EYE / 'CLOSEOUT.json')['summary']['dev_manifest']
    verify(dev)
    recipe = pin(EYE / 'RECIPE.md')
    assert recipe['sha256'] == '4639943da7be3a15c2531f91f667e14986d515fbe3a14d928309f399664f9b30'
    dependencies = [verify(item) for item in protocol['code_pins']]
    data, truth = revealed()
    packet = parse_packet(ROOT / verify(data)['path'])
    witness = load(ROOT / verify(truth)['path'])
    assert len(evaluate_witness(witness, packet)) == 1027
    guard = load(GUARD / 'SELECTION.json')
    assert guard['status'] == 'FROZEN' and guard['rule'] == 'worst_message'
    thresholds = verify(guard['thresholds'])
    rule_pin = verify(load(LONG / 'PLAN.json')['rule_freeze'])
    rule = load(ROOT / rule_pin['path'])
    assert (rule['chosen_rule'], rule['k'], rule['R2_agreement'], rule['readability_floor']) == (
        'R2', 20, .98, -2.46)
    checkpoint('STAGE0', status='PASS', run_freeze=pin(FRESH / 'RUN_FREEZE.json'),
               assets=assets, geometry=geometry, dev_manifest=dev, recipe=recipe,
               generator_pins=dependencies, guard=thresholds, rules=rule_pin,
               full_key_replay=dict(case='1389_en0', messages=9, characters=1027,
                                    packet=data, witness=truth, independent_pull_and_push=True))


def definitions(path, names, namespace):
    selected = [node for node in ast.parse(path.read_text()).body
                if getattr(node, 'name', None) in names]
    assert {node.name for node in selected} == set(names)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)


def geometry():
    return load(EYE / 'EYE_GEOMETRY.json')


def recipe():
    g = geometry()
    namespace = dict(ROOT=ROOT, L=g['lengths'], N=N, A=A, NODES=g['opening_tree'],
                     PAIRS=g['opening_pairs'], random=random, collections=collections,
                     geometry=lambda: g, re=re, unicodedata=unicodedata)
    definitions(ROOT / 'scripts/eg1279_common.py', {'Union', 'partition', 'inverse'}, namespace)
    definitions(ROOT / 'scripts/eg1279_priors.py',
                {'banks', 'readers', 'defect', 'legal', 'endpoint', 'uniform_key', 'lcp'}, namespace)
    definitions(ROOT / 'scripts/eg1279_generator.py', {'source', 'tree_source'}, namespace)
    return namespace


def prefix_lengths(lengths, fraction):
    numerator, denominator = FRACTIONS[fraction]
    portions = [divmod(length * numerator, denominator) for length in lengths]
    base = [whole for whole, _ in portions]
    order = sorted(range(len(base)), key=lambda i: (-portions[i][1], i))
    missing = round(sum(lengths) * numerator / denominator) - sum(base)
    for b in order[:missing]:
        base[b] += 1
    return base


def closure(lengths, groups, crib):
    effective = [row[:] for row in crib]
    for group in groups:
        known = {crib[b][t] for b, t in group if crib[b][t] >= 0}
        assert len(known) <= 1
        if known:
            letter, = known
            for b, t in group:
                effective[b][t] = letter
    assert list(map(len, effective)) == lengths
    return effective


def opening(ciphertext, pairs, lcp):
    return all(lcp(ciphertext[i], ciphertext[j]) == d for i, j, d in pairs)


def trajectory_graph(ciphertext, crib, readers):
    """Use the frozen prefix trie, plus a fresh trajectory per later known run."""
    prefix_ids = {(): 0}
    representatives = [(0, 0)]
    observations, edges = [], []
    for b, (ct, known) in enumerate(zip(ciphertext, crib, strict=True)):
        prefix = ()
        for t, x in enumerate(known):
            if x < 0:
                break
            observations.append((prefix_ids[prefix], readers[x], ct[t]))
            if t + 1 == len(known) or known[t + 1] < 0:
                break
            child = prefix + (x,)
            if child not in prefix_ids:
                prefix_ids[child] = len(representatives)
                representatives.append((b, t + 1))
                edges.append((prefix_ids[prefix], prefix_ids[child], x))
            prefix = child
    for b, (ct, known) in enumerate(zip(ciphertext, crib, strict=True)):
        first_gap = next((t for t, letter in enumerate(known) if letter < 0), len(known))
        previous = None
        for t in range(first_gap, len(known)):
            x = known[t]
            if x < 0:
                previous = None
                continue
            state = len(representatives)
            representatives.append((b, t))
            observations.append((state, readers[x], ct[t]))
            if previous is not None:
                edges.append((previous, state, known[t - 1]))
            previous = state
    return representatives, edges, observations


def physical(text, witness, *, n=N, a=A):
    """Encrypt independently with deck pulls and symbol-coordinate pushes."""
    deck, rows = witness['q'], witness['T']
    readers = [n * x // a for x in range(a)]
    output = []
    for body in text:
        current = deck[:]
        states = []
        cards = []
        for letter in body:
            states.append(current)
            cards.append(current[readers[letter]])
            current = [current[(x + 1) % n] for x in rows[letter]]
        output.append(cards)
    return output


def state_trace(text, witness, *, n=N):
    traces = []
    for body in text:
        deck = witness['q']
        states = []
        for x in body:
            states.append(deck)
            deck = [deck[(v + 1) % n] for v in witness['T'][x]]
        traces.append(states)
    return traces


def classes_match(plaintext, groups):
    return all(len({plaintext[b][t] for b, t in group}) == 1 for group in groups)


def replay(witness, packet, groups):
    flat = evaluate_witness(witness, packet)
    assert classes_match(witness['plaintext'], groups)
    return flat
