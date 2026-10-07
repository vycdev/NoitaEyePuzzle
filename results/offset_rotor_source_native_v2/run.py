"""Frozen source-window tests for an unknown clocked 83-cycle with body offsets."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import itertools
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

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
CPP = OUT / 'matcher.cpp'
EXE = OUT / 'matcher.exe'
ORACLE = ROOT / 'results/offset_rotor_source_gate_v1/source_gate_v4.py'
ORACLE_SHA = '725aab07be3089c69332c43b9190dd5d29dfb2422e7df7eed9f9ffcd66fdfba4'
SOURCES = {
    'en': {'path': 'data/reference_texts/kalevala_english_pg5186.txt', 'sha256': 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 'alphabet': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'seed': 2026100709},
    'fi': {'path': 'data/reference_texts/kalevala_finnish_pg7000.txt', 'sha256': '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 'alphabet': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6', 'seed': 2026100710},
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def raw_sha(raw):
    return hashlib.sha256(raw).hexdigest()


def get(p):
    return json.loads(p.read_bytes())


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')


def now():
    return datetime.now(timezone.utc).isoformat()


def source_pins():
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in [Path(__file__), CPP, EXE, ORACLE]}


def verify_build():
    record = get(OUT / 'BUILD_RESULT.json')
    for path, expected in record['pins'].items():
        if sha(ROOT / path) != expected:
            raise ValueError('Changed source or binary: ' + path)
    if sha(ORACLE) != ORACLE_SHA:
        raise ValueError('Changed reference checker')


def execute(name, cases, cap=60):
    lines = ['OFFSET_ROTOR_SOURCE_V1', str(len(cases))]
    for mod, alphabet, cipher, text in cases:
        lines.extend([f'{mod} {alphabet} {len(cipher)} {len(text)}', ' '.join(map(str, cipher)), ' '.join(map(str, text))])
    payload = ('\n'.join(lines) + '\n').encode('ascii')
    start = time.monotonic()
    try:
        proc = subprocess.run([str(EXE)], input=payload, capture_output=True, timeout=cap)
        with (OUT / (name + '.stdout')).open('xb') as f:
            f.write(proc.stdout)
        result = {'status': 'COMPLETE' if proc.returncode == 0 else 'UNKNOWN_EXECUTION_ERROR',
                  'returncode': proc.returncode, 'stderr': proc.stderr.decode(errors='replace')}
        if proc.returncode == 0:
            result['output'] = json.loads(proc.stdout)
    except subprocess.TimeoutExpired as exc:
        with (OUT / (name + '.partial.stdout')).open('xb') as f:
            f.write(exc.stdout or b'')
        result = {'status': 'UNKNOWN_TIME_CAP'}
    result.update(elapsed_seconds=time.monotonic()-start, stdin_sha256=raw_sha(payload), cap_seconds=cap)
    save(name + '.json', result)
    if result['status'] != 'COMPLETE':
        raise RuntimeError(name + ': ' + result['status'])
    for row in result['output']['cases']:
        assert row['cycle_rejections'] + row['collision_rejections'] + row['survivor_count'] == row['eligible_offsets']
        assert row['survivor_count'] == len(row['survivor_offsets'])
    return result


def build():
    compiler = shutil.which('clang++')
    if not compiler:
        raise RuntimeError('clang++ unavailable')
    save('BUILD_STARTED.json', {'utc': now(), 'source_pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in [Path(__file__), CPP]},
         'compiler': compiler, 'command': [compiler, '-std=c++17', '-O2', str(CPP), '-o', str(EXE)]})
    if EXE.exists():
        raise ValueError('Binary already exists')
    build_temp = OUT / 'build_temp'
    build_temp.mkdir(exist_ok=False)
    build_env = dict(os.environ, TEMP=str(build_temp), TMP=str(build_temp))
    proc = subprocess.run([compiler, '-std=c++17', '-O2', str(CPP), '-o', str(EXE)], capture_output=True, timeout=60, env=build_env)
    if proc.returncode:
        save('BUILD_FAILURE.json', {'returncode': proc.returncode, 'stderr': proc.stderr.decode(errors='replace')})
        raise RuntimeError('Compilation failed')
    save('BUILD_RESULT.json', {'status': 'PASS', 'pins': source_pins(), 'compiler_stderr': proc.stderr.decode(errors='replace')})
    print('BUILD_PASS')


def controls():
    verify_build()
    save('CONTROLS_STARTED.json', {'utc': now(), 'pins': source_pins(),
         'menu': 'Compare native with independently controlled Python UF on all819 three-label cipher/plain pairs lengths1..3 overF5, plus100 seeded known-injective plants onF83 and complete100position source streams, including finaloffset; a too-short stream; one650000symbol synthetic performance/lastoffset plant. Seeds2026100711and2026100712. Perprocesscap60s.'})
    save('CONTROLS_EXECUTION.json', {'utc': now()})
    spec = importlib.util.spec_from_file_location('potential_reference', ORACLE)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    cases, expected = [], []
    for n in range(1, 4):
        for cipher in itertools.product(range(3), repeat=n):
            for plain in itertools.product(range(3), repeat=n):
                cases.append((5, 3, cipher, plain))
                expected.append([0] if oracle.compatible(cipher, plain, 5) else [])
    rng = random.Random(2026100711)
    for k in range(100):
        a, width = 3 + k % 25, 4 + k % 17
        text = [rng.randrange(a) for _ in range(100)]
        start = 100-width if k % 2 == 0 else rng.randrange(101-width)
        q = rng.sample(range(83), a)
        x = list(range(83)); rng.shuffle(x)
        inv = {v: i for i, v in enumerate(x)}
        cipher = [inv[(i+q[p])%83] for i, p in enumerate(text[start:start+width])]
        accepted = [off for off in range(101-width) if oracle.compatible(cipher, text[off:off+width])]
        assert start in accepted
        cases.append((83, a, cipher, text)); expected.append(accepted)
    cases.append((83, 2, [0,1], [0])); expected.append([])
    batch = execute('synthetic_batch', cases)
    assert [r['survivor_offsets'] for r in batch['output']['cases']] == expected
    rng = random.Random(2026100712)
    a, width = 26, 98
    text = [rng.randrange(a) for _ in range(650000)]
    q = rng.sample(range(83), a)
    x = list(range(83)); rng.shuffle(x)
    inv = {v: i for i, v in enumerate(x)}
    cipher = [inv[(i+q[p])%83] for i, p in enumerate(text[-width:])]
    bench = execute('synthetic_benchmark', [(83,a,cipher,text)])
    assert 650000-width in bench['output']['cases'][0]['survivor_offsets']
    save('CONTROLS_RESULT.json', {'status': 'PASS', 'compared_cases': len(cases), 'benchmark_eligible_offsets': 650000-width+1,
         'benchmark_seconds': bench['elapsed_seconds'], 'known_final_offset_recovered': True,
         'scope': 'Generated controls, no public corpus or Eye input. Necessary condition may admit false positives.'})
    print(json.dumps(get(OUT / 'CONTROLS_RESULT.json')))


def normalized(language):
    source = SOURCES[language]
    raw = (ROOT / source['path']).read_bytes()
    if raw_sha(raw) != source['sha256']:
        raise ValueError('Source bytes differ: ' + language)
    text = raw.decode('utf-8-sig')
    start = re.search(r'\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*', text, re.I)
    ends = list(re.finditer(r'\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*', text, re.I))
    if not start or not ends or ends[-1].start() <= start.end():
        raise ValueError('Gutenberg envelope missing')
    inner = text[start.end():ends[-1].start()]
    upper = unicodedata.normalize('NFC', unicodedata.normalize('NFC', inner).upper())
    alphabet = source['alphabet']
    output = ''.join(c for c in upper if c in alphabet)
    return output, [alphabet.index(c) for c in output]


def calibrate():
    verify_build()
    assert get(OUT / 'CONTROLS_RESULT.json')['status'] == 'PASS'
    save('CALIBRATION_STARTED.json', {'utc': now(), 'pins': source_pins(), 'sources': SOURCES,
         'normalization': 'UTF8-SIG; first START to last END excluded; NFC-uppercase-NFC; exact fixed alphabet filter.',
         'menu': 'For each language targetstart=7*N//10, length98; RNGsamplesQinjective forA, shufflesXbijective83, then drawsoneoffset. Native receives only cipher and full normalized source. Scan every eligible offset includinglast; keepallresults.60scapcase. No Eye input; no truekey/sourceoffset passedtomatcher.'})
    save('CALIBRATION_EXECUTION.json', {'utc': now()})
    inputs, truths, outcomes = [], [], []
    for language, source in SOURCES.items():
        text, numeric = normalized(language)
        start, width = 7*len(text)//10, 98
        rng = random.Random(source['seed'])
        q = rng.sample(range(83), len(source['alphabet']))
        x = list(range(83)); rng.shuffle(x)
        offset = rng.randrange(83)
        inv = {v: i for i, v in enumerate(x)}
        cipher = [inv[(i+offset+q[p])%83] for i,p in enumerate(numeric[start:start+width])]
        assert len(cipher) == width
        inputs.append({'language': language, 'alphabet': source['alphabet'], 'cipher': cipher,
             'normalized_length': len(text), 'normalized_utf8_sha256': raw_sha(text.encode('utf-8'))})
        truths.append({'language': language, 'source_start': start, 'x': x, 'q': q, 'offset': offset})
        scan = execute('calibration_' + language, [(83,len(source['alphabet']),cipher,numeric)])
        row = scan['output']['cases'][0]
        assert row['eligible_offsets'] == len(text)-width+1 and start in row['survivor_offsets']
        outcomes.append({'language': language, **row, 'known_planted_offset': start, 'planted_offset_recovered': True,
                         'elapsed_seconds': scan['elapsed_seconds']})
    save('CALIBRATION_INPUT.json', {'cases': inputs})
    save('CALIBRATION_TRUTH.json', {'cases': truths})
    save('CALIBRATION_RESULT.json', {'status': 'PASS_SOURCE_MATCHER_CALIBRATION', 'cases': outcomes,
        'scope': 'Two constructed source-window plants. Every surviving offset is retained; a survivor is only a necessary-condition match, not an inferred complete key. No Eye input or natural-text unknown-key decoder recovery claim.'})
    print(json.dumps(get(OUT / 'CALIBRATION_RESULT.json')))


def actual():
    verify_build()
    assert get(OUT / 'CALIBRATION_RESULT.json')['status'] == 'PASS_SOURCE_MATCHER_CALIBRATION'
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, re.M)
    if len(matches) != 1:
        raise ValueError('Expected exactly one literal isolated-input digest')
    save('ACTUAL_STARTED.json', {'utc': now(), 'pins': source_pins(), 'sources': SOURCES,
        'expected_actual_sha256': matches[0], 'calibration_result_sha256': sha(OUT / 'CALIBRATION_RESULT.json'),
        'menu': 'Exactlyfourcases: EN/FI fixedletters-only books, east1 body length98 forward/reversed. Everyeligiblecomplete98characterwindow, includinglast. Native83cyclepotentialconsistency and samecomponentinjectivity necessaryfilter; arbitraryX/Q and bodyoffset; no languageoptimization or fittedseed.60scapcase.',
        'decision': 'Zero complete survivors withoutcap excludes only this fixedsource/normalization/direction model for east1; hence all-message interpretations using that same source model. Survivors are compatible only and require a full fixedkey/allbody/marker/ninth check. Caps areUNKNOWN.',
        'scope': 'Firsteight repeatedlyreused, notblind; onlyeast1 tested. Initialmarkeromitted, othermessagevaluesnotusedbyscanner. No raw/ninth/privatefixture. No language or generalrotorfamily exclusion.'})
    save('ACTUAL_EXECUTION.json', {'utc': now()})
    raw = (ROOT / 'scratch/luna_first_eight_input_v1.json').read_bytes()
    if raw_sha(raw) != matches[0]:
        raise ValueError('Isolated input digest differs')
    rows = json.loads(raw)['body_rows']
    assert [n for n,b in rows] == ['east1','west1','east2','west2','east3','west3','east4','west4']
    assert [len(b) for n,b in rows] == [98,102,117,101,136,123,118,119]
    cipher = rows[0][1]
    assert all(type(v) is int and 0<=v<83 for v in cipher)
    outcomes = []
    for language, source in SOURCES.items():
        text, numeric = normalized(language)
        for direction in ['forward','reverse']:
            selected = cipher if direction == 'forward' else cipher[::-1]
            scan = execute('actual_' + language + '_' + direction, [(83,len(source['alphabet']),selected,numeric)])
            row = scan['output']['cases'][0]
            assert row['eligible_offsets'] == len(text)-97
            outcomes.append({'language': language, 'direction': direction, **row,
                'normalized_length': len(text), 'normalized_utf8_sha256': raw_sha(text.encode('utf-8')),
                'cipher_json_sha256': raw_sha(json.dumps(selected,separators=(',',':')).encode('ascii')),
                'elapsed_seconds': scan['elapsed_seconds'],
                'disposition': 'SCOPED_SOURCE_EXCLUSION' if row['survivor_count']==0 else 'COMPATIBLE_NECESSARY_CONDITION'})
    save('ACTUAL_RESULT.json', {'status': 'COMPLETE_PENDING_INDEPENDENT_REVIEW', 'cases': outcomes,
        'total_offsets': sum(r['eligible_offsets'] for r in outcomes), 'source_pins_match': True,
        'scope': 'One first-eight body, two fixed editions/alphabets and two directions only. Marker role and other sources/languages/ciphers are unresolved; no ninth access or complete decoder.'})
    print(json.dumps(get(OUT / 'ACTUAL_RESULT.json')))


if __name__ == '__main__':
    if sys.flags.optimize:
        raise RuntimeError('Assertions must be enabled')
    {'build': build, 'controls': controls, 'calibrate': calibrate, 'actual': actual}[sys.argv[1]]()
