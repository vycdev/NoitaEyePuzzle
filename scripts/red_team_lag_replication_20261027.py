"""Independent red-team implementation. No historical experiment modules are used."""
from __future__ import annotations

import argparse
import collections
import ctypes
import datetime as dt
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
MAIN = Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
OUT = ROOT / 'results/red_team_lag_replication_20261027'
GEN = OUT / 'generated'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
CUT = [24, 24, 24, 5, 9, 5, 20, 20, 20]
PREFIX_PAIRS = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
SEED = 20261027202000


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + '\n', encoding='utf-8')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def pin(path):
    p = Path(path)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


def clock(stage):
    initial = json.loads((OUT / 'CLOCK.jsonl').read_text().splitlines()[0])
    counter = ctypes.c_ulonglong()
    assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(counter))
    elapsed = initial['charged_before_sample'] + counter.value / 1e7 - initial['awake']
    row = {'stage': stage, 'utc': dt.datetime.now(dt.timezone.utc).isoformat(),
           'awake_elapsed_seconds': elapsed, 'remaining_seconds': 10800 - elapsed}
    with (OUT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)
    assert elapsed < 10800, 'Three-hour measured awake limit reached'
    return row


def inverse(p):
    q = [0] * len(p)
    for a, b in enumerate(p):
        q[b] = a
    return q


def encode(plain, key):
    """Slot-to-label representation; output, common shuffle, then slot swap."""
    deck = key['deck'][:]
    out = []
    for b in plain:
        out.append(deck[key['read'][b]])
        deck = [deck[q] for q in key['S']]
        pair = key['swaps'][b]
        if pair is not None:
            x, y = pair
            deck[x], deck[y] = deck[y], deck[x]
    return out


def encode_positions(plain, key):
    """Independent label-to-slot representation, also tracing clean outputs."""
    positions = inverse(key['deck'])
    q = inverse(key['S'])
    dirty = [False] * len(q)
    out, clean = [], []
    for b in plain:
        label = positions.index(key['read'][b])
        out.append(label)
        clean.append(not dirty[label])
        pair = key['swaps'][b]
        positions = [q[x] for x in positions]
        if pair is not None:
            x, y = pair
            for c, p in enumerate(positions):
                if p == x:
                    positions[c] = y
                    dirty[c] = True
                elif p == y:
                    positions[c] = x
                    dirty[c] = True
    return out, clean


def legal_key(rng, alphabet_size, cycle83=False):
    reads = rng.sample(range(83), alphabet_size)
    outside = list(set(range(83)) - set(reads))
    s = [-1] * 83
    if cycle83:
        # A cycle with no adjacent R vertices: each read occupies a different
        # gap of a uniformly ordered circular list of outsiders. Constant
        # representation multiplicity makes this uniform conditional on legality.
        rng.shuffle(outside)
        gaps = rng.sample(range(len(outside)), alphabet_size)
        insert = dict(zip(gaps, reads))
        ring = []
        for j, x in enumerate(outside):
            ring.append(x)
            if j in insert:
                ring.append(insert[j])
        for a, b in zip(ring, ring[1:] + ring[:1]):
            s[a] = b
    else:
        images = rng.sample(outside, alphabet_size)
        for a, b in zip(reads, images):
            s[a] = b
        remain_values = list(set(range(83)) - set(images))
        rng.shuffle(remain_values)
        for a, b in zip((a for a in range(83) if s[a] < 0), remain_values):
            s[a] = b
    swaps = []
    for a, r in enumerate(reads):
        pair = None
        if rng.random() < .5:
            while True:
                x, y = rng.sample(range(83), 2)
                if all(s[y if p == x else x if p == y else p] != r for p in reads):
                    pair = [x, y]
                    break
        swaps.append(pair)
    deck = list(range(83))
    rng.shuffle(deck)
    return {'deck': deck, 'read': reads, 'S': s, 'swaps': swaps}


def prefix_lengths(bodies):
    result = []
    for a, b in itertools.combinations(bodies, 2):
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        result.append(k)
    return result


def poisson(rng, mean):
    n, p, stop = -1, 1., math.exp(-mean)
    while p > stop:
        n += 1
        p *= rng.random()
    return n


def source(rng, corpus, independent=False, natural_base=False):
    """All-template/.12 source reconstructed from the prose and corpus tree."""
    text, tree = corpus['text'], corpus['tree']
    candidate = rng.choice(tree['candidates'])
    a24 = rng.choice(candidate['a24'])

    def trifork(starts, cut):
        groups = collections.defaultdict(list)
        for start in starts:
            groups[text[start + cut]].append(start)
        return [rng.choice(groups[c]) for c in rng.sample(list(groups), 3)]

    first = trifork(tree['at24'][a24], 24)
    last = trifork(tree['at20'][candidate['b20']], 20)
    b5groups = collections.defaultdict(list)
    for start in candidate['b5']:
        b5groups[text[start + 5]].append(start)
    w2, w3 = [rng.choice(b5groups[c]) for c in rng.sample(list(b5groups), 2)]
    starts = first + [w2, rng.choice(candidate['b9']), w3] + last
    if natural_base:
        base = rng.randrange(9)
        continuation_start = text.index(' ', starts[base] + CUT[base]) + 1
    else:
        continuation_start = rng.choice(tree['starts'][:-100])
    common = text[continuation_start:continuation_start + 500]
    alphabet = corpus['alphabet']
    bodies, heads = [], []
    for i, start in enumerate(starts):
        end = text.index(' ', start + CUT[i]) + 1
        head = text[start:end]
        tail = common
        if independent:
            j = rng.choice(tree['starts'][:-100])
            tail = text[j:j + 500]
        body = list(head + tail)
        # The declared edit opportunity law caps the mean at 110 characters;
        # locations are uniform in the first 130 mutable characters.
        mutable = min(130, len(body) - len(head))
        for _ in range(poisson(rng, .12 * min(110, len(body) - len(head)))):
            pos = len(head) + rng.randrange(mutable)
            body[pos] = rng.choice([c for c in alphabet if c != body[pos]])
        bodies.append([alphabet.index(c) for c in body[:LENGTHS[i]]])
        heads.append(len(head))
    assert prefix_lengths(bodies) == PREFIX_PAIRS, (prefix_lengths(bodies), PREFIX_PAIRS)
    return bodies, {'starts': starts, 'head_lengths': heads, 'continuation_start': continuation_start,
                    'independent_continuations': independent, 'natural_base': natural_base}


def spectrum(bodies, cuts=CUT):
    """Bucket same-label events, then enumerate unordered event pairs."""
    events = collections.defaultdict(list)
    within, cross, adj = [0] * 271, [0] * 271, [0] * 41
    aliases = set()
    carriers = []
    for i, body in enumerate(bodies):
        for t in range(cuts[i], len(body)):
            events[body[t]].append((i, t))
    for label, cells in events.items():
        for (i, t), (j, u) in itertools.combinations(cells, 2):
            d = abs(t-u)
            if d:
                (within if i == j else cross)[d] += 1
            if i != j and d <= 40:
                adj[d] += 1
            if d == 83:
                aliases.add((min(t, u), max(t, u), label))
                carriers.append([label, NAMES[i], t, NAMES[j], u])
    opp = [0] * 41
    for i, j in itertools.combinations(range(len(bodies)), 2):
        for t in range(cuts[i], len(bodies[i])):
            for u in range(cuts[j], len(bodies[j])):
                d = abs(t-u)
                if d <= 40:
                    opp[d] += 1
    ratio = (adj[1] / opp[1]) / (sum(adj[2:]) / sum(opp[2:]))
    return {'within': within, 'cross': cross, 'adjacency': adj, 'opportunities': opp,
            'D': ratio, 'lag83_aliases': len(aliases), 'lag83_carriers': carriers}


def packet(path, bodies):
    path.write_text('\n'.join(' '.join(map(str, x)) for x in bodies) + '\n')


def old_control_key(key):
    swaps = []
    for t in key['perturbations']:
        assert len(t) in (0, 1)
        swaps.append(t[0] if t else None)
    return {'deck': key['deck'], 'read': key['read'], 'S': key['S'], 'swaps': swaps}


def setup():
    clock('before definitions and encoder controls')
    controls = []
    input_pins = []
    # Public supplied-key development controls, explicitly requested for replay.
    for folder in ['near_class_replication_20261025', 'near_class_hybrid_20261025']:
        p = MAIN / f'results/{folder}/generated/CONTROL_ORACLES.json'
        input_pins.append(pin(p))
        data = read(p)
        selected = [x for x in data if x['family'] == 'swap1_50']
        for j, record in enumerate(selected[:2]):
            key = old_control_key(record['key'])
            plain = record['source']['plaintext']
            encoded = [encode(b, key) for b in plain]
            physical = [encode_positions(b, key)[0] for b in plain]
            assert encoded == physical == record['ciphertext']
            controls.append({'path': str(p), 'index_in_file': data.index(record),
                             'language': record['language'], 'characters': sum(map(len, plain)),
                             'exact_match': True})
    for A in [27, 30]:
        rng = random.Random(SEED + A)
        for cyc in [False, True]:
            for k in range(8):
                key = legal_key(rng, A, cyc)
                assert not set(key['S'][r] for r in key['read']) & set(key['read'])
                for a, r in enumerate(key['read']):
                    pair = key['swaps'][a]
                    assert all(key['S'][pair[1] if p == pair[0] else pair[0] if p == pair[1] else p]
                               != r for p in key['read']) if pair else True
                plain = [rng.randrange(A) for _ in range(400)]
                c = encode(plain, key)
                assert c == encode_positions(plain, key)[0]
                assert all(x != y for x, y in zip(c, c[1:]))
    corpora = {}
    for lang in ['en', 'fi']:
        p = MAIN / f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json'
        corpora[lang] = read(p)
        input_pins.append(pin(p))
        for j in range(10):
            source(random.Random(SEED+j), corpora[lang])
    eye_path = ROOT / 'data/derived/messages.json'
    input_pins.append(pin(eye_path))
    eye = read(eye_path)['messages']
    bodies = [eye[n]['values'][1:] for n in NAMES]
    assert list(map(len, bodies)) == LENGTHS
    assert prefix_lengths(bodies) == PREFIX_PAIRS
    dump(OUT / 'ENCODER_CONTROLS.json', {'supplied_key_replays': controls,
         'fresh_representation_controls': 32, 'fresh_control_characters': 12800,
         'source_prefix_controls': 20, 'no_historical_experiment_code_read_or_imported': True})
    dump(OUT / 'SCOPE.json', {'start': '2026-10-27T20:20:00+00:00', 'cap_awake_seconds': 10800,
         'branch': 'side/replag', 'owned': ['scripts/red_team_lag_replication_20261027.py',
         'scripts/red_team_lag_replication_20261027.cpp', str(OUT.relative_to(ROOT)),
         'notes/RED_TEAM_LAG_REPLICATION_20261027.md', 'notes/pending/replag_IDEAS_ROWS.md'],
         'input_pins': input_pins, 'workers': 1, 'subagents': 0,
         'actual_input_key_fitting': False, 'gate_credit': 0,
         'definitions': ['notes/NEAR_CLASS_CYCLE_VIEW_20261026.md',
         'notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md',
         'notes/NEAR_CLASS_HYBRID_20261025.md', 'notes/RELATED_TEXT_MODELS_20261025.md',
         'results/near_class_cycle_view_20261026/PART_A_PROTOCOL.json',
         'results/related_text_models_20261025/PROTOCOL.json'],
         'source_caveat': 'Reconstructed from prose; Python RNG and explicit source selection/splice choices, not historical script reuse.'})
    dump(OUT / 'PROTOCOL.json', {'seed': SEED, 'cuts': CUT, 'geometry': LENGTHS,
         'statistic': 'max over L=2..83 of standardized within+cross counts at L and 2L; symmetric pooled moments; inclusive upper ranks; alpha .01',
         'nulls': ['suffix permutation conditioned on no doubles, retaining prefix through fork and endpoint',
                   'uniform Euler suffix via weighted Wilson last-exit tree and shuffled exits, preserving bigrams'],
         'eye_nulls_per_type': 8191, 'plant_nulls_per_type': 255,
         'plants_per_language_shuffle_cell': 64, 'languages': ['en','fi'],
         'shuffles': ['generic','cycle83'], 'independent_continuation_sensitivity_per_cell': 16,
         'plain_null_controls_per_type': 32,
         'secondary': 'lag83 raw and same-time-label quotient; also opening-included lag83; D=d1 rate / pooled d2..40 rate',
         'source': 'All-template natural fork words, shared random word-start continuation, Poisson(.12*min(110,mutable length)) different-character edits in first130 mutable chars. Source/key independent.'})
    packet(GEN / 'eye.txt', bodies)
    eye_stats = spectrum(bodies)
    dump(OUT / 'EYE_COUNTS.json', eye_stats)
    for prior in ['generic', 'cycle83']:
        for lang in ['en', 'fi']:
            for j in range(64+16):
                seed = SEED + (100000 if prior == 'cycle83' else 0) + (10000 if lang == 'fi' else 0) + j
                rng = random.Random(seed)
                plain, provenance = source(rng, corpora[lang], independent=j >= 64)
                key = legal_key(rng, len(corpora[lang]['alphabet']), prior == 'cycle83')
                c = [encode(b, key) for b in plain]
                assert prefix_lengths(c) == PREFIX_PAIRS
                clean = [encode_positions(b, key) for b in plain]
                assert [x[0] for x in clean] == c
                clean_adj = 0
                for a, b in itertools.combinations(range(9), 2):
                    for t in range(CUT[a], len(c[a])):
                        for u in (t-1,t+1):
                            if CUT[b] <= u < len(c[b]) and c[a][t] == c[b][u]:
                                clean_adj += clean[a][1][t] and clean[b][1][u]
                assert clean_adj == 0
                name = f'{prior}_{lang}_{j:03}'
                packet(GEN / f'{name}.txt', c)
                dump(GEN / f'{name}_supplied.json', {'key': key, 'plaintext': plain, 'source': provenance})
    clock('encoder controls and fresh packets checkpoint')


def build():
    clock('before native independent implementation build')
    subprocess.run(['clang++', '-std=c++17', '-O3', '-DNDEBUG',
                    str(ROOT/'scripts/red_team_lag_replication_20261027.cpp'),
                    '-o', str(GEN/'replicate.exe')], check=True)
    subprocess.run([str(GEN/'replicate.exe'), 'selftest', str(GEN/'selftest.json')], check=True)
    dump(OUT/'NATIVE_CONTROLS.json', read(GEN/'selftest.json'))
    dump(OUT/'IMPLEMENTATION_PINS.json', {'pins': [pin(ROOT/'scripts/red_team_lag_replication_20261027.py'),
         pin(ROOT/'scripts/red_team_lag_replication_20261027.cpp'), pin(GEN/'replicate.exe')],
         'clock': clock('native build and finite-null controls checkpoint')})


def run_one(name, B, seed):
    output = GEN / f'{name}_screen.json'
    subprocess.run([str(GEN/'replicate.exe'), 'screen', str(GEN/f'{name}.txt'),
                    str(output), str(B), str(seed)], check=True)
    return read(output)


def eye_stage():
    clock('before Eye recount and fresh null measurements')
    result = run_one('eye', 8191, SEED+1000000)
    stats = read(OUT/'EYE_COUNTS.json')
    assert result['within'] == stats['within'][:len(result['within'])]
    assert result['cross'] == stats['cross'][:len(result['cross'])]
    assert result['adjacency'] == stats['adjacency']
    assert result['opportunities'] == stats['opportunities']
    assert abs(result['D']-stats['D']) < 1e-10
    old_spectrum = ROOT/'results/near_class_cycle_view_20261026/EYE_SPECTRUM.csv'
    import csv
    with old_spectrum.open() as f:
        old = list(csv.DictReader(f))
    dump(OUT/'EYE_REPLICATION.json', {'fresh': result, 'historical_spectrum_header': list(old[0]),
         'historical_spectrum_rows': len(old), 'independent_python_native_counts_agree': True,
         'clock': clock('Eye stage checkpoint')})
    print(json.dumps({k: result[k] for k in ['D','nulls']}, indent=2))


def power_stage():
    clock('before fresh power stage')
    rows = []
    for prior in ['generic','cycle83']:
        for lang in ['en','fi']:
            for j in range(80):
                name = f'{prior}_{lang}_{j:03}'
                r = run_one(name, 255, SEED+2000000+len(rows)*7919)
                row = {'name': name, 'prior': prior, 'language': lang, 'source': 'independent' if j>=64 else 'all_template',
                       'D': r['D'], 'adjacency': r['adjacency'], 'nulls': r['nulls']}
                rows.append(row)
                if (j+1)%16 == 0:
                    dump(OUT/'POWER.json', {'rows': rows, 'complete': False})
                    clock(f'power checkpoint {prior} {lang} {j+1}/80')
    dump(OUT/'POWER.json', {'rows': rows, 'complete': True,
         'physical_clean_adjacency_equalities': 0, 'characters': len(rows)*sum(LENGTHS),
         'clock': clock('fresh power complete checkpoint')})


def compact_null(null):
    keep = ['name','draws','seed','max_tail','corrected_p','max_z','raw83_p','merged83_p','D_lower_p']
    return {**{k: null[k] for k in keep}, 'top_L': null['top_lags'][0]['L']}


def source_audit_stage():
    clock('before source-law receipt audit and natural-base sensitivity')
    audits = []
    def undo_mojibake(s):
        # Some old human-readable Finnish receipt fields have a reversible
        # UTF8-as-CP1252 encoding error. Numeric plaintext is the authority.
        try:
            return s.encode('cp1252').decode('utf-8')
        except UnicodeError:
            return s
    for folder in ['near_class_replication_20261025','near_class_hybrid_20261025']:
        data = read(MAIN/f'results/{folder}/generated/CONTROL_ORACLES.json')
        for record in [r for r in data if r['family']=='swap1_50']:
            # The hybrid controls use older books; only the replication controls
            # are audited against the two allowlisted replication corpora.
            if folder != 'near_class_replication_20261025':
                continue
            corpus = read(MAIN/f"results/near_class_replication_20261025/generated/CORPUS_{record['language']}.json")
            s, text = record['source'], corpus['text']
            base = s['bases'][0]['source_position']
            base_end = s['prefixEnds'][s['natural_positions'].index(base)]
            start = base + base_end
            errors, characters = 0, 0
            for i, pos in enumerate(s['natural_positions']):
                n = s['prefixEnds'][i]
                assert text.index(' ', pos+CUT[i])+1-pos == n
                body = list(text[pos:pos+n] + text[start:start+500])
                for event in s['edits'][i]:
                    body[n+event['at']] = undo_mojibake(event['after'])
                expected = [corpus['alphabet'][a] for a in s['plaintext'][i]]
                errors += sum(x!=y for x,y in zip(body,expected))
                characters += len(expected)
            assert errors == 0
            audits.append({'language': record['language'], 'characters': characters,
                           'numeric_source_reconstruction_errors': errors,
                           'natural_base_member': s['natural_positions'].index(base),
                           'human_readable_receipt_reversible_mojibake': record['language']=='fi'})
    dump(OUT/'SOURCE_AUDIT.json', {'controls': audits,
         'finding': 'Supplied controls select the shared continuation after the fork word of one of the nine natural starts. The first cohort selected an unrelated random word-start continuation. Both retained; a new natural-base cohort follows, with fresh seeds and no regrading.',
         'protocol': {'plants_per_cell':64,'seed':SEED+5000000,'nulls':255,'alpha':.01,
                      'changed_only': 'common continuation source position'},
         'clock':clock('source audit and natural-base protocol checkpoint')})
    rows = []
    for prior in ['generic','cycle83']:
        for lang in ['en','fi']:
            corpus = read(MAIN/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
            for j in range(64):
                seed = SEED+5000000+(100000 if prior=='cycle83' else 0)+(10000 if lang=='fi' else 0)+j
                rng = random.Random(seed)
                plain, provenance = source(rng,corpus,natural_base=True)
                key = legal_key(rng,len(corpus['alphabet']),prior=='cycle83')
                c = [encode(b,key) for b in plain]
                assert c == [encode_positions(b,key)[0] for b in plain]
                name = f'natural_{prior}_{lang}_{j:03}'
                packet(GEN/f'{name}.txt',c)
                dump(GEN/f'{name}_supplied.json',{'plaintext':plain,'key':key,'source':provenance})
                r = run_one(name,255,SEED+6000000+len(rows)*7919)
                rows.append({'name':name,'prior':prior,'language':lang,'source':'natural_base',
                             'D':r['D'],'adjacency':r['adjacency'],
                             'nulls':[compact_null(x) for x in r['nulls']]})
                if (j+1)%16==0:
                    dump(OUT/'NATURAL_BASE_POWER.json',{'rows':rows,'complete':False})
                    clock(f'natural-base power {prior} {lang} {j+1}/64')
    dump(OUT/'NATURAL_BASE_POWER.json',{'rows':rows,'complete':True,
         'clock':clock('natural-base power checkpoint')})


def null_controls_stage():
    clock('before ordinary opening-tree no-double null controls')
    template = [list(map(int,line.split())) for line in (GEN/'eye.txt').read_text().splitlines()]
    rows = []
    for j in range(32):
        rng = random.Random(SEED+7000000+j)
        used = collections.defaultdict(dict)
        label_for_path = {(): None}
        bodies = []
        for i, body in enumerate(template):
            prefix = ()
            result = []
            for t in range(CUT[i]+1):
                token = body[t]
                if token not in used[prefix]:
                    excluded = set(used[prefix].values()) | {label_for_path[prefix]}
                    label = rng.choice([x for x in range(83) if x not in excluded])
                    used[prefix][token] = label
                    label_for_path[prefix+(token,)] = label
                result.append(used[prefix][token])
                prefix += (token,)
            while len(result)<LENGTHS[i]:
                result.append(rng.choice([x for x in range(83) if x!=result[-1]]))
            bodies.append(result)
        assert prefix_lengths(bodies)==PREFIX_PAIRS
        name=f'null_{j:03}'
        packet(GEN/f'{name}.txt',bodies)
        r=run_one(name,255,SEED+8000000+j*7919)
        rows.append({'name':name,'D':r['D'],'adjacency':r['adjacency'],
                     'nulls':[compact_null(x) for x in r['nulls']]})
    dump(OUT/'NULL_CONTROLS.json',{'rows':rows,'clock':clock('ordinary null controls checkpoint')})


def precision_stage():
    clock('before larger fixed-definition Eye null precision run')
    r=run_one('eye',65535,SEED+9000000)
    dump(OUT/'EYE_PRECISION.json',{'fresh':r,
         'reason':'Independent larger null bank to quantify Monte Carlo differences; unchanged statistics, no threshold or parameter selection.',
         'clock':clock('Eye null precision checkpoint')})


def rejection_check_stage():
    clock('before separate uniform Euler exit-order rejection control')
    exe=GEN/'replicate_rejection.exe'
    subprocess.run(['clang++','-std=c++17','-O3','-DNDEBUG',str(ROOT/'scripts/red_team_lag_replication_20261027.cpp'),'-o',str(exe)],check=True)
    subprocess.run([str(exe),'selftest',str(GEN/'extended_selftest.json')],check=True)
    dump(OUT/'EXTENDED_NATIVE_CONTROLS.json',read(GEN/'extended_selftest.json'))
    output=GEN/'eye_rejection_screen.json'
    subprocess.run([str(exe),'rejection',str(GEN/'eye.txt'),str(output),'16383',str(SEED+11000000)],check=True)
    r=read(output)
    dump(OUT/'EULER_REJECTION_CHECK.json',{'fresh':r,'construction':'Uniform outgoing edge orders, reject unless the walk consumes all edges; independent of Wilson trees.',
         'clock':clock('separate Euler construction checkpoint')})


def quantile(values, p):
    values=sorted(values)
    h=(len(values)-1)*p
    lo=int(h)
    return values[lo]+(values[min(lo+1,len(values)-1)]-values[lo])*(h-lo)


def wilson(k,n):
    z=1.959963984540054
    center=(k/n+z*z/(2*n))/(1+z*z/n)
    half=z*math.sqrt((k/n)*(1-k/n)/n+z*z/(4*n*n))/(1+z*z/n)
    return [center-half,center+half]


def summary_stage():
    import csv
    clock('before summary and complete independent physical audit')
    first=read(OUT/'POWER.json')
    if 'top_lags' in first['rows'][0]['nulls'][0]:
        dump(GEN/'POWER_FULL.json',first)
        for row in first['rows']:
            row['nulls']=[compact_null(x) for x in row['nulls']]
        dump(OUT/'POWER.json',first)
    natural=read(OUT/'NATURAL_BASE_POWER.json')
    all_rows=first['rows']+natural['rows']
    clean_adj=0
    for row in all_rows:
        r=read(GEN/f"{row['name']}_supplied.json")
        body_pairs=[encode_positions(b,r['key']) for b in r['plaintext']]
        cipher=[x[0] for x in body_pairs]
        stored=[list(map(int,line.split())) for line in (GEN/f"{row['name']}.txt").read_text().splitlines()]
        assert cipher==stored
        assert all(all(x!=y for x,y in zip(b,b[1:])) for b in cipher)
        s=r['key']['S'];lens=set()
        for start in r['key']['read']:
            size,p=1,s[start]
            while p!=start:
                size+=1;p=s[p]
            lens.add(size)
        for null in row['nulls']:
            null['top_is_read_cycle_length']=null['top_L'] in lens
        for i,j in itertools.combinations(range(9),2):
            for t in range(CUT[i],len(cipher[i])):
                for u in (t-1,t+1):
                    if CUT[j]<=u<len(cipher[j]) and cipher[i][t]==cipher[j][u]:
                        clean_adj+=body_pairs[i][1][t] and body_pairs[j][1][u]
    assert clean_adj==0
    dump(OUT/'POWER.json',first)
    dump(OUT/'NATURAL_BASE_POWER.json',natural)
    tables=[]
    for source_name in ['all_template','independent','natural_base']:
        for prior in ['generic','cycle83']:
            for lang in ['en','fi','pooled']:
                rows=[r for r in all_rows if r['source']==source_name and r['prior']==prior and (lang=='pooled' or r['language']==lang)]
                if not rows:continue
                ds=[r['D'] for r in rows]
                record={'source':source_name,'prior':prior,'language':lang,'cases':len(rows),
                        'mean_D':sum(ds)/len(ds),'central95_D':[quantile(ds,.025),quantile(ds,.975)],
                        'mean_adjacent_pairs':sum(r['adjacency'][1] for r in rows)/len(rows),'power':[]}
                for j in range(2):
                    k=sum(r['nulls'][j]['corrected_p']<=.01 for r in rows)
                    record['power'].append({'null':rows[0]['nulls'][j]['name'],'detected':k,
                                           'rate':k/len(rows),'wilson95':wilson(k,len(rows)),
                                           'top_true_cycle':sum(r['nulls'][j]['top_is_read_cycle_length'] for r in rows)})
                tables.append(record)
    nulls=read(OUT/'NULL_CONTROLS.json')['rows']
    controls={'cases':len(nulls),'mean_D':sum(r['D'] for r in nulls)/len(nulls),
              'central95_D':[quantile([r['D'] for r in nulls],p) for p in [.025,.975]],
              'flags':[{ 'null':nulls[0]['nulls'][j]['name'],
                        'count':sum(r['nulls'][j]['corrected_p']<=.01 for r in nulls)} for j in range(2)]}
    eye=read(OUT/'EYE_COUNTS.json')
    with (ROOT/'results/near_class_cycle_view_20261026/EYE_SPECTRUM.csv').open() as f:
        old=list(csv.DictReader(f))
    disagreements=[int(r['lag']) for r in old if eye['within'][int(r['lag'])]!=int(r['within_pairs']) or eye['cross'][int(r['lag'])]!=int(r['cross_pairs'])]
    assert not disagreements
    with (OUT/'EYE_SPECTRUM.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['lag','within','cross','total','L_plus_2L'])
        for d in range(1,136):
            writer.writerow([d,eye['within'][d],eye['cross'][d],eye['within'][d]+eye['cross'][d],
                             eye['within'][d]+eye['cross'][d]+eye['within'][2*d]+eye['cross'][2*d] if 2<=d<=83 else ''])
    with (OUT/'LAG83_CARRIERS.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['label','body1','time1_from_c1','body2','time2_from_c1']);writer.writerows(eye['lag83_carriers'])
    with (OUT/'ADJACENCY.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['d','eye_count','eligible_opportunities','eye_rate','natural_generic_mean_count','natural_cycle83_mean_count','ordinary_null_mean_count'])
        for d in range(41):
            means=[]
            for prior in ['generic','cycle83']:
                rows=[r for r in natural['rows'] if r['prior']==prior]
                means.append(sum(r['adjacency'][d] for r in rows)/len(rows))
            writer.writerow([d,eye['adjacency'][d],eye['opportunities'][d],eye['adjacency'][d]/eye['opportunities'][d],*means,sum(r['adjacency'][d] for r in nulls)/len(nulls)])
    summary={'tables':tables,'ordinary_null_controls':controls,
             'historical_spectrum_rows_compared':len(old),'count_disagreements':disagreements,
             'physical_audit':{'plants':len(all_rows),'characters':len(all_rows)*sum(LENGTHS),'clean_adjacent_equalities':clean_adj},
             'clock':clock('summary and physical audit checkpoint')}
    dump(OUT/'SUMMARY.json',summary)
    print(json.dumps({'case_tables':len(tables),'ordinary_null_controls':controls,
                      'physical_audit':summary['physical_audit']},indent=2))


def verify_stage():
    import ast
    import re
    clock('before final verification and artifact manifest')
    # Replay the default mode from the final extended source. The added
    # alternative sampler and finite tests must not alter any original result.
    output=GEN/'final_default_replay.json'
    subprocess.run([str(GEN/'replicate_rejection.exe'),'screen',str(GEN/'eye.txt'),
                    str(output),'8191',str(SEED+1000000)],check=True)
    assert read(output)==read(OUT/'EYE_REPLICATION.json')['fresh']
    for row in read(OUT/'SCOPE.json')['input_pins']:
        assert pin(row['path'])==row, f"input changed: {row['path']}"
    shared=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html']
    subprocess.run(['git','diff','--exit-code','HEAD','--',*shared],cwd=ROOT,check=True)
    assert subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()=='side/replag'
    ast.parse((ROOT/'scripts/red_team_lag_replication_20261027.py').read_text())
    link_count=0
    docs=[ROOT/'notes/RED_TEAM_LAG_REPLICATION_20261027.md',ROOT/'notes/pending/replag_IDEAS_ROWS.md',OUT/'REPRODUCE.md']
    for doc in docs:
        for target in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
            if '://' not in target:
                assert (doc.parent/target.split('#')[0]).exists(),(doc,target)
                link_count+=1
    # Enumerate only this run's own generated directory, never old ignored data.
    manifest=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():
            record=pin(p);record['path']=p.relative_to(ROOT).as_posix();manifest.append(record)
    dump(OUT/'GENERATED_MANIFEST.json',{'files':manifest,'bytes':sum(x['bytes'] for x in manifest),
         'regeneration':'See REPRODUCE.md and the two independent scripts.'})
    own=[ROOT/'scripts/red_team_lag_replication_20261027.py',ROOT/'scripts/red_team_lag_replication_20261027.cpp',*docs]
    verification={'default_final_source_replay_exact':True,'historical_and_public_input_pins_preserved':True,
                  'shared_files_unchanged':shared,'branch':'side/replag','local_document_links_checked':link_count,
                  'python_ast':'PASS','native_finite_controls':'PASS; see EXTENDED_NATIVE_CONTROLS.json',
                  'final_source_document_pins':[pin(p) for p in own],
                  'clock':clock('final verification and manifest checkpoint')}
    dump(OUT/'VERIFICATION.json',verification)
    print(json.dumps(verification,indent=2))


if __name__ == '__main__':
    for key in ['TEMP','TMP']:
        os.environ[key] = str(GEN/'tmp')
    os.environ['PIP_CACHE_DIR'] = str(GEN/'pip-cache')
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['setup','build','eye','power','source_audit','null_controls','precision','rejection_check','summary','verify'])
    args = parser.parse_args()
    {'setup': setup, 'build': build, 'eye': eye_stage, 'power': power_stage,
     'source_audit':source_audit_stage,'null_controls':null_controls_stage,
     'precision':precision_stage,'rejection_check':rejection_check_stage,'summary':summary_stage,'verify':verify_stage}[args.stage]()
