"""Fresh sealed benchmark for the frozen Noita puzzle decoder."""
import ast
import collections
import copy
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time
import unicodedata

sys.dont_write_bytecode = True
import fg1386_run as frozen

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/fg1389'
R = ROOT / 'results/freshgate716_1389_20261117'
FREEZE = ROOT / 'results/fairgate_1386_20261117/GATE_FREEZE.json'
BINARY = ROOT / 'generated/fg1386/refill'
GIB = 1024 ** 3
CASES = ('en0', 'en1', 'fi0', 'fi1', 'null_en0')
CAPS = (1500, 1500, 4800, 1200)
frozen.G = G
frozen.R = R
os.environ.update(TMPDIR=str(G / 'tmp'), TMP=str(G / 'tmp'), TEMP=str(G / 'tmp'),
                  XDG_CACHE_HOME=str(G / 'cache'), CLANG_MODULE_CACHE_PATH=str(G / 'cache/clang'))
read, write, pin = frozen.read, frozen.write, frozen.pin
awake, utc = frozen.awake, frozen.utc


def event(name, **fields):
    frozen.event(name, **fields)


def clock(label, launch=False):
    elapsed = awake() - read(R / 'START.json')['start_awake']
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', label=label, awake_seconds=elapsed, free_bytes=free)
    if launch and free < 6 * GIB:
        raise RuntimeError(f'Disk floor before {label}: {free} bytes')
    return elapsed


def checkpoint(tag, **fields):
    write(R / (tag + '.json'), dict(utc=utc(), awake_seconds=clock(tag), **fields))


def start_stage(index):
    elapsed = clock(f'stage{index}_before')
    assert elapsed < 10800
    checkpoint(f'STAGE{index}_START', cap_seconds=CAPS[index])


def remaining(index, log=True):
    elapsed = (clock(f'stage{index}_check') if log else
               awake() - read(R / 'START.json')['start_awake'])
    start = read(R / f'STAGE{index}_START.json')['awake_seconds']
    return min(10800 - elapsed, CAPS[index] - (elapsed - start))


def verified_pins():
    freeze = read(FREEZE)
    pins = [freeze[key] for key in ('source', 'binary', 'adapter', 'runner', 'rule', 'source_scope')]
    pins += freeze['tables']
    for expected in pins:
        actual = pin(ROOT / expected['path'])
        if actual != expected:
            raise RuntimeError(f'Frozen hash or size mismatch: {expected["path"]}')
    assert freeze['flags'] == [] and freeze['experiment'] == 'frequent'
    assert (freeze['seconds_per_case'], freeze['beam_width'], freeze['beam_bytes']) == (1200, 20000, 256 << 20)
    rule = read(ROOT / freeze['rule']['path'])
    assert (rule['chosen_rule'], rule['k'], rule['R2_agreement'], rule['readability_floor']) == ('R2', 20, .98, -2.46)
    return pins


def launch(tag, packet, watch, children):
    clock('before_child_' + tag, launch=True)
    out = G / 'outputs' / (tag + '.json')
    assert not out.exists()
    args = [str(BINARY), str(packet), str(out)]
    with (G / 'tmp' / (tag + '.log')).open('x') as log:
        start = awake()
        child = subprocess.Popen(args, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    children[tag] = (child, start, watch, packet, out)
    event('CHILDREN', event='launch', tag=tag, pid=child.pid, watchdog_seconds=watch, args=args)


def reap(tag, entry, reason=None):
    child, start, _, _, _ = entry
    if reason and child.poll() is None:
        child.kill()
    child.wait()
    info = dict(pid=child.pid, returncode=child.returncode, seconds=awake()-start, stop_reason=reason)
    event('CHILDREN', event='reap', tag=tag, **info)
    return info


def one(tag, packet, watch):
    children = {}
    launch(tag, packet, watch, children)
    entry = children[tag]
    try:
        entry[0].wait(timeout=watch)
    except subprocess.TimeoutExpired:
        reap(tag, entry, 'WATCHDOG')
        raise
    except BaseException:
        reap(tag, entry, 'INTERRUPTED')
        raise
    info = reap(tag, entry)
    assert info['returncode'] == 0, info
    return read(entry[-1]), info


def stage0():
    start_stage(0)
    try:
        pins = verified_pins()
        checkpoint('PIN_CHECK', status='PASS', freeze=pin(FREEZE), pins=pins, runtime_flags=[],
                   recorded_build_flags=['-O3', '-std=c++17', '-Wno-deprecated-declarations'])
        control = frozen.packet('en0')
        expected = read(ROOT / 'results/fairgate_1386_20261117/OFF_REPLAY.json')
        packet = frozen.serialize(control, 'OFF', cap=1200, enumlim=1,
                                  limit=expected['observation']['expanded'])
        result, child = one('OFF', packet, min(1220, remaining(0) - 30))
        rows = frozen.records(G / 'outputs/OFF.json.certificates.jsonl')
        assert rows and rows[0]['text_sha256'] == expected['first_certificate_sha256']
        witness = frozen.records(G / 'outputs/OFF.json.texts.jsonl')[0]['witness']
        frozen.verify(witness, control)
        assert result['distinct_texts'] == 1 and result['status'] == 'SAT'
        checkpoint('OFF_REPLAY', status='PASS', sha256=rows[0]['text_sha256'],
                   nodes=result['nodes'], child=child, packet=pin(packet))
        # Fix this newly replayed certified key for a supplied-key round trip.
        packet = frozen.serialize(control, 'ROUND', cap=15, key=witness, width=0)
        result, child = one('ROUND', packet, min(20, remaining(0)))
        roundtrip = frozen.records(G / 'outputs/ROUND.json.texts.jsonl')[0]['witness']
        frozen.verify(roundtrip, control)
        assert result['distinct_texts'] == 1 and roundtrip['plaintext'] == witness['plaintext']
        assert remaining(0) > 0
        checkpoint('STAGE0', status='PASS', checks=[pin(R / 'PIN_CHECK.json'), pin(R / 'OFF_REPLAY.json')],
                   round_trip_messages=len(roundtrip['plaintext']),
                   round_trip_characters=sum(map(len, roundtrip['plaintext'])), round_trip_child=child)
    except Exception as exc:
        checkpoint('STAGE0', status='FAIL', reason=str(exc))
        raise

GEOMETRY = ROOT / 'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'
COMMON = ROOT / 'scripts/tq1283_common.py'
MODEL = ROOT / 'scripts/tq1283_model.py'
PREFIX = ROOT / 'scripts/ln1350_run.py'
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '
WATCHDOG_SECONDS = 1205


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def confirmed_in_head(path):
    """Require the same manifest bytes committed in this clone before proceeding."""
    rel = path.relative_to(ROOT)
    clock('before_git_manifest_' + path.stem, launch=True)
    result = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=ROOT, check=True,
                            stdout=subprocess.PIPE, timeout=30)
    if digest(result.stdout) != pin(path)['sha256']:
        raise RuntimeError(f'Uncommitted manifest changes: {rel}')


def read_pins(pins):
    for receipt in pins:
        assert pin(ROOT / receipt['path']) == receipt, receipt['path']


def freeze_generation():
    stage1 = read(R / 'STAGE1.json')
    assert stage1['status'] == 'PASS'
    read_pins([stage1['choice']])
    paths = [COMMON, MODEL, GEOMETRY, PREFIX, ROOT / 'scripts/bm1365_run.py']
    historical = read(ROOT / 'results/confsel_1356_20261117/FRESH_GENERATION_FREEZE.json')
    historical_pins = {row['path']: row for row in historical['pins']}
    for path in (COMMON, MODEL, GEOMETRY):
        assert pin(path) == historical_pins[str(path.relative_to(ROOT))]
    books = read(R / 'FRESH_CHOICE.json')['books']
    specs = [dict(case=tag, id=book['id'], source_seed=1389003000000 + i,
                  key_seed=11389003000000 + i, search_seed=1389004000 + i)
             for i, (tag, book) in enumerate(zip(CASES[:4], books, strict=True))]
    assert len(specs) == 4 and [b['tag'] for b in books] == [s['case'] for s in specs]
    assert not (R / 'GENERATION_FREEZE.json').exists()
    checkpoint('GENERATION_FREEZE', upstream_freeze=pin(FREEZE), work_selection=stage1['choice'],
               source_model_pins=[pin(path) for path in paths],
               driver=pin(Path(__file__)), cases=specs, null_seed=1389005000,
               null_recipe='1378 null_en0 lineage: independently shuffle each en0 ciphertext suffix; '
                           'preserve all supplied prefix cells and suffix multisets; require a '
                           'changed suffix and no adjacent repeat including the seam',
               stage2_cap_seconds=4800, seconds_per_case=1200, flags=[],
               timeout_rule='Native CAPPED or watchdog timeout counts as a failed plant; '
                            'score and report any retained legal R2 return independently. '
                            'A missing null endpoint cannot establish a clean control.',
               matched_null_requirement='R2 abstention or score below -2.46',
               score_floor=-2.46, threshold_correct=1007, min_passing_plants=3,
               witness_retention='Native top 1000; rank from all certificate metadata',
               seals='Commit input and opaque answer digests before any decode; '
                     'commit native output digests and R2 decisions before opening any answer',
               no_eye_input=True)


def extract_definitions(path, names, context):
    tree = ast.parse(path.read_text(), filename=str(path))
    definitions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
                   and node.name in names]
    assert {node.name for node in definitions} == names
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), 'exec'), context)


def model_source(protocol):
    geometry = read(GEOMETRY)
    assert geometry['lengths'] == protocol['lengths']
    nodes = [(depth, children) for depth, children in geometry['opening_tree']]
    context = dict(ROOT=ROOT, ABC=ALPHABET, L=protocol['lengths'], NODES=nodes,
                   random=random, re=re, unicodedata=unicodedata, read=read, collections=collections)
    extract_definitions(COMMON, {'normalize', 'readers', 'inverse', 'defect', 'legal', 'keygen', 'encrypt', 'decrypt'},
                        context)
    extract_definitions(MODEL, {'Union', 'source'}, context)
    extract_definitions(PREFIX, {'prefix'}, context)
    return context


def match_null(packet, seed):
    null = copy.deepcopy(packet)
    rng = random.Random(seed)
    attempts = []
    for crib, ct in zip(null['crib'], null['ciphertext'], strict=True):
        first = crib.index(None)
        assert first > 0
        original = ct[first:]
        suffix = original[:]
        for trial in range(1, 100001):
            rng.shuffle(suffix)
            if suffix != original and suffix[0] != ct[first - 1] and all(x != y for x, y in zip(suffix, suffix[1:])):
                break
        else:
            raise RuntimeError('1378 matched suffix shuffle failed')
        ct[first:] = suffix
        attempts.append(trial)
        assert sorted(suffix) == sorted(original)
    assert all(row[:crib.index(None)] == old[:crib.index(None)] for row, old, crib in
               zip(null['ciphertext'], packet['ciphertext'], null['crib'], strict=True))
    return null, attempts


def serialize_fresh(model, tag, packet, protocol, search_seed):
    n, a = protocol['cards'], len(protocol['readers'])
    states, links, observes = model['prefix'](packet)
    packed = dict(packet, n=n, a=a, support=4, seed=search_seed, q=[-1]*n,
                  T=[list(range(n))]+[[-1]*n for _ in range(a-1)], states=states,
                  links=links, observes=observes, blocked=[])
    packed['crib'] = [[x if x is not None else -1 for x in row] for row in packet['crib']]
    assert sum(x >= 0 for row in packed['crib'] for x in row) == protocol['known_characters']
    path = frozen.serialize(packed, tag, cap=1200)
    replay = frozen.parse(path)
    assert all(replay[key] == packed[key] for key in
               ('n', 'a', 'q', 'T', 'crib', 'ciphertext', 'states', 'blocked'))
    assert all(list(edge) == actual for edge, actual in zip(links+observes,
               replay['links']+replay['observes'], strict=True))
    assert path.read_text().splitlines()[-1] == '- 0 frequent'
    return packed, path


def generate():
    confirmed_in_head(R / 'GENERATION_FREEZE.json')
    confirmed_in_head(R / 'FRESH_CHOICE.json')
    start_stage(2)
    assert read(R / 'STAGE1.json')['status'] == 'PASS'
    assert not (R / 'SEALED_INPUTS.json').exists()
    assert not any((G / 'answers').iterdir()), 'Preserve any existing fresh answers'
    freeze = read(R / 'GENERATION_FREEZE.json')
    read_pins([freeze[key] for key in ('driver', 'upstream_freeze', 'work_selection')])
    read_pins(freeze['source_model_pins'])
    books = read(R / 'FRESH_CHOICE.json')['books']
    protocol = read(FREEZE)['plant_protocol']
    model = model_source(protocol)
    assert model['readers'](29) == protocol['readers']
    floor, fractional = zip(*(divmod(length * 7, 16) for length in protocol['lengths']), strict=True)
    counts = list(floor)
    ranked = sorted(range(len(counts)), key=lambda index: (-fractional[index], index))
    for index in ranked[:round(sum(protocol['lengths']) * 7 / 16) - sum(counts)]:
        counts[index] += 1
    assert counts == protocol['known_prefixes']
    (G / 'answers').chmod(0o700)
    rows = []
    for entry, book in zip(freeze['cases'], books, strict=True):
        tag = entry['case']
        assert entry['id'] == book['id']
        read_pins([book['body']])
        body = (ROOT / book['body']['path']).read_text()
        plaintext, offsets = model['source'](body, entry['source_seed'])
        key, tries = model['keygen'](entry['key_seed'], protocol['cards'])
        ciphertext = model['encrypt'](plaintext, key, protocol['cards'])
        packet = dict(ciphertext=ciphertext, readers=protocol['readers'], language=book['language'],
                      crib=[[x if i < keep else None for i, x in enumerate(body)]
                            for body, keep in zip(plaintext, protocol['known_prefixes'], strict=True)])
        if tag == 'en0':
            null_packet, attempts = match_null(packet, freeze['null_seed'])
        assert [len(body) for body in ciphertext] == protocol['lengths']
        assert all(x != y for body in ciphertext for x, y in zip(body, body[1:]))
        packed, path = serialize_fresh(model, tag, packet, protocol, entry['search_seed'])
        witness = dict(key, plaintext=plaintext)
        frozen.verify(witness, packed)
        assert model['decrypt'](ciphertext, key, protocol['cards']) == plaintext
        secret = G / 'answers' / (tag + '.json')
        descriptor = os.open(secret, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, 'w') as handle:
            json.dump(dict(witness, source_id=entry['id'], draw_offsets=offsets, row_rejections=tries), handle)
            handle.write('\n')
        rows.append(dict(case=tag, source_id=book['id'], language=book['language'], input=pin(path),
                         answer=pin(secret), characters=1027, supplied=449, planted_roundtrip_messages=9))
    _, path = serialize_fresh(model, 'null_en0', null_packet, protocol, 1389004004)
    rows.append(dict(case='null_en0', source_id=books[0]['id'], language='en', input=pin(path),
                     matched_to='en0', suffix_shuffle_attempts=attempts))
    checkpoint('SEALED_INPUTS', rows=rows, freeze=pin(R / 'GENERATION_FREEZE.json'),
               answers_sealed=True, decode_started=False)
    assert remaining(2) > 3 * WATCHDOG_SECONDS


def witness_records(out, count):
    stream = Path(str(out) + '.texts.jsonl')
    assert stream.is_file(), f'Missing retained text stream for {out.name}'
    rows = frozen.records(stream)
    metas = frozen.records(Path(str(out) + '.certificates.jsonl'))
    assert len(rows) == min(1000, count) and len(metas) == count
    assert [row['rank'] for row in metas] == list(range(1, count + 1))
    assert count == len({row['text_sha256'] for row in metas})
    top = sorted(metas, key=lambda row: -row['S'])[:1000]
    assert [row['rank'] for row in rows] == [row['rank'] for row in top]
    return rows, metas


def blind_select(tag, packet_path, out, child):
    result = read(out) if out.is_file() and child['returncode'] == 0 else None
    summary = dict(case=tag, input=pin(packet_path), child=child, output_present=bool(result))
    if result is None:
        files = sorted(out.parent.glob(out.name + '*'))
        checkpoint('SEAL_' + tag, **summary, files=[pin(path) for path in files], r2='unavailable',
                   native_status='CAPPED' if child['stop_reason'] else 'ERROR', certificates=None)
        return
    import numpy as np

    packet = frozen.parse(packet_path)
    count = result['distinct_texts']
    rows, meta = witness_records(out, count)
    for row in rows:
        witness = row['witness']
        frozen.verify(witness, packet)
        assert digest(frozen.flat(witness['plaintext'])) == meta[row['rank']-1]['text_sha256']
    scores = np.array([row['witness']['S_unknown_mean'] for row in rows])
    texts = np.array([list(frozen.flat(row['witness']['plaintext'])) for row in rows],
                     dtype=np.uint8).reshape((-1, 1027))
    old = frozen.batchscore(texts, packet, 4) if rows else np.array([])
    if rows:
        assert np.max(np.abs(scores-frozen.batchscore(texts, packet, 5))) < 1e-10
        assert np.max(np.abs(old-np.array([meta[row['rank']-1]['old4'] for row in rows]))) < 1e-10
    selected = frozen.applyrule('R2', texts, scores, old)
    receipt = None
    if selected is not None:
        selected_path = out.with_name(out.stem + '_R2_RETURNED.json')
        write(selected_path, rows[selected]['witness'])
        receipt = dict(file=pin(selected_path), score4=float(old[selected]), score5=float(scores[selected]),
                       discovery_rank=rows[selected]['rank'], text_sha256=digest(texts[selected].tobytes()))
    files = sorted(path for path in out.parent.glob(out.name + '*') if path.is_file())
    checkpoint('SEAL_' + tag, **summary, files=[pin(path) for path in files],
               native_status=result['status'], certificates=count, retained=len(rows),
               retention='Top 1000 by S, stable on ties', r2='returned' if receipt else 'abstain',
               selected=receipt, all_retained_replayed_legal=True, nodes=result['nodes'],
               expanded=result['expanded'], nodes_per_second=result['nodes']/result['elapsed_seconds'],
               search_seconds=result['elapsed_seconds'], peak_rss_bytes=result['peak_rss_bytes'],
               maximum_depth=result['maximum_depth'], first_certificate_seconds=result['first_certificate_seconds'],
               frozen_rule=read(FREEZE)['rule'], answer_opened=False)


def decode():
    confirmed_in_head(R / 'SEALED_INPUTS.json')
    verified_pins()
    sealed = read(R / 'SEALED_INPUTS.json')
    read_pins([sealed['freeze']])
    entries = sealed['rows']
    assert [row['case'] for row in entries] == list(CASES)
    read_pins([row['input'] for row in entries])
    assert not any((G / 'outputs' / (tag + '.json')).exists() for tag in CASES)
    assert remaining(2) > 3 * WATCHDOG_SECONDS
    children = {}
    finished = {}
    pending = collections.deque(entries)
    try:
        while pending or children:
            while pending and len(children) < 2 and remaining(2) > WATCHDOG_SECONDS:
                row = pending.popleft()
                launch(row['case'], ROOT / row['input']['path'], WATCHDOG_SECONDS, children)
            stage_seconds_left = remaining(2, log=False)
            for tag, entry in list(children.items()):
                child, started, watch, input_path, out = entry
                if child.poll() is not None:
                    finished[tag] = (input_path, out, reap(tag, entry))
                elif awake() - started >= watch or stage_seconds_left <= 0:
                    finished[tag] = (input_path, out, reap(tag, entry, 'WATCHDOG'))
                else:
                    continue
                del children[tag]
                d = read(out) if out.is_file() else {}
                print(json.dumps(dict(case=tag, native_status=d.get('status'), nodes=d.get('nodes'),
                                      certificates=d.get('distinct_texts'))), flush=True)
            if children:
                until_cap = min(entry[2] - (awake() - entry[1]) for entry in children.values())
                time.sleep(max(.05, min(5, until_cap)))
            elif pending and remaining(2) <= WATCHDOG_SECONDS:
                raise RuntimeError('Full frozen decode no longer fits before Stage 2 cap')
    finally:
        for tag, entry in children.items():
            reap(tag, entry, 'INTERRUPTED')
    for tag in CASES:
        blind_select(tag, *finished[tag])
    checkpoint('SEALED_OUTPUTS', seals=[pin(R / f'SEAL_{tag}.json') for tag in CASES],
               input_manifest=pin(R / 'SEALED_INPUTS.json'), all_five_sealed=True, no_answers_opened=True)


def grade():
    manifest = R / 'SEALED_OUTPUTS.json'
    confirmed_in_head(manifest)
    sealed = read(manifest)
    assert sealed['all_five_sealed'] and sealed['no_answers_opened']
    read_pins(sealed['seals'] + [sealed['input_manifest']])
    results = [read(ROOT / row['path']) for row in sealed['seals']]
    inputs = read(R / 'SEALED_INPUTS.json')['rows']
    assert [row['case'] for row in results] == list(CASES)
    assert remaining(2) > 0
    # Verify every blind output and selected key before opening the first answer.
    for row in results:
        read_pins([row['input']] + row['files'])
        if row.get('selected'):
            read_pins([row['selected']['file']])
    checkpoint('REVEAL', confirmed_committed_output_seal=pin(manifest))
    for row, input_row in zip(results, inputs, strict=True):
        tag = row['case']
        packet = frozen.parse(ROOT / row['input']['path'])
        row.update(best_correct=None, worst_correct=None, correct=None, truth_S_rank=None,
                   certified_residuals=None, selected_all_nine_exact=None, passes=False,
                   accuracy_population='Retained witnesses, at most 1000')
        selection = row.get('selected')
        recovered = read(ROOT / selection['file']['path']) if selection else None
        if recovered:
            frozen.verify(recovered, packet)
            row['selected_all_nine_exact'] = True
        if tag == 'null_en0':
            row['null_clean'] = row['output_present'] and (recovered is None or selection['score4'] < -2.46)
            row['readable'] = bool(recovered and selection['score4'] >= -2.46)
            continue
        read_pins([input_row['answer']])
        truth = read(ROOT / input_row['answer']['path'])
        frozen.verify(truth, packet)
        row['planted_all_nine_exact'] = True
        text = frozen.flat(truth['plaintext'])
        row['truth_text_sha256'] = digest(text)
        if row['output_present']:
            out = G / 'outputs' / (tag + '.json')
            retained, meta = witness_records(out, row['certificates'])
            tm = next((item for item in meta if item['text_sha256'] == row['truth_text_sha256']), None)
            if tm is not None:
                row['truth_S_rank'] = 1 + sum(item['S'] > tm['S'] + 1e-10 for item in meta)
            counts = [sum(x == y for x, y in zip(text, frozen.flat(w['witness']['plaintext']), strict=True))
                      for w in retained]
            if counts:
                row.update(best_correct=max(counts), worst_correct=min(counts))
        if recovered is not None:
            alternative = frozen.flat(recovered['plaintext'])
            row['residual_positions'] = [i for i, (x, y) in enumerate(zip(text, alternative, strict=True)) if x != y]
            row['correct'] = len(text) - len(row['residual_positions'])
            row['certified_residuals'] = len(row['residual_positions'])
            row['ciphertext_sha256'] = digest(frozen.flat(packet['ciphertext']))
            row['at_least_98_and_equivalent'] = row['correct'] >= 1007
            row['passes'] = row['at_least_98_and_equivalent'] and row['native_status'] != 'CAPPED'
        row['readable'] = bool(selection and selection['score4'] >= -2.46)
    assert remaining(2) > 0
    passed = sum(row['passes'] for row in results[:4])
    equivalent_98 = sum(bool(row.get('at_least_98_and_equivalent')) for row in results[:4])
    null = results[-1]['null_clean']
    elapsed = clock('stage2_after') - read(R / 'STAGE2_START.json')['awake_seconds']
    checkpoint('STAGE2', status='PASS' if passed >= 3 and null else 'FAIL', stage_seconds=elapsed,
               plants_passed=passed, equivalent_98_returns=equivalent_98, null_clean=null, rows=results,
               any_readable=any(row['readable'] for row in results), eye_input=False,
               all_outputs_committed_before_reveal=True)


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
