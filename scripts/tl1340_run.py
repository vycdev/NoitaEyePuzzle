"""TRAJLAZY1340: bounded synthetic prefix-puzzle checks and ladder.

Regenerate: python -B scripts/tl1340_run.py build|checks|ladder
Every native/compile call is a timed, reaped child; at most two are active.
"""
import os
import sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
          'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast
import ctypes
import datetime as dt
import hashlib
import itertools
import json
import math
import random
import shutil
import subprocess
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tl1340'
R = ROOT/'results/trajlazy_1340_20261116'
START = dt.datetime.fromisoformat('2026-11-16T21:59:18+00:00')
LIMIT = 14400
for part in ('tmp', 'cache', 'inputs', 'outputs'):
    (G/part).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),
                  CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')

def defs(path, names):
    nodes = [n for n in ast.parse(Path(path).read_text()).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), globals())

defs(ROOT/'scripts/tq1283_common.py', {'utc', 'read', 'write', 'dump', 'event',
     'readers', 'inverse', 'defect', 'legal', 'encrypt', 'decrypt', 'certificate'})
defs(ROOT/'scripts/mf1322_run.py', {'keyfile', 'beam_input', 'beam_parse'})
defs(ROOT/'scripts/tq1283_replay.py', {'physical'})

def pin(path):
    p = Path(path)
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def clock(stage, launch=False):
    elapsed = (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', dict(stage=stage, charged_awake_seconds=elapsed, free_bytes=free))
    assert elapsed < LIMIT, 'FOUR_HOUR_CAP'
    if launch:
        assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed

def checkpoint(stage, **data):
    elapsed = clock('checkpoint_'+stage)
    event('STAGES', dict(stage=stage, charged_awake_seconds=elapsed, **data))
    print(json.dumps(dict(stage=stage, elapsed=elapsed, **data)), flush=True)

def background():
    try:
        os.nice(10)
    except PermissionError:
        pass
    qos = getattr(ctypes.CDLL(None), 'pthread_set_qos_class_self_np', None)
    if qos:
        qos(9, 0)

def batch(jobs):
    """Idle controller, two single-thread children maximum, bounded wall time."""
    assert 1 <= len(jobs) <= 2
    active = []
    records = {}
    try:
        for args, tag, cap in jobs:
            elapsed = clock('launch_'+tag, True)
            assert LIMIT-elapsed > cap+180, 'CLOSEOUT_RESERVE'
            log = (G/'tmp'/(tag+'.log')).open('w')
            beg = time.monotonic()
            child = subprocess.Popen(list(map(str, args)), stdout=log,
                                     stderr=subprocess.STDOUT, cwd=ROOT)
            active.append((child, log, beg, tag, cap))
            event('CHILDREN', dict(event='launch', tag=tag, pid=child.pid,
                                  cap=cap, args=list(map(str, args))))
        while active:
            for child, log, beg, tag, cap in active[:]:
                if child.poll() is None and time.monotonic()-beg >= cap:
                    child.kill()
                if child.poll() is not None:
                    child.wait()
                    log.close()
                    record = dict(tag=tag, pid=child.pid,
                                  returncode=child.returncode,
                                  launch_to_reap_seconds=time.monotonic()-beg)
                    records[tag] = record
                    event('CHILDREN', dict(event='reap', reaped=True, **record))
                    active.remove((child, log, beg, tag, cap))
                    assert child.returncode == 0, (tag, record,
                        (G/'tmp'/(tag+'.log')).read_text()[-3000:])
            if active:
                time.sleep(.25)
    finally:
        for child, log, beg, tag, cap in active:
            if child.poll() is None:
                child.kill()
            child.wait()
            log.close()
            event('CHILDREN', dict(event='exception_reap', tag=tag, pid=child.pid,
                                  reaped=True, returncode=child.returncode))
    return records

def prefix(packet):
    ids = {(): 0}
    links, obs = [], []
    texts, glyphs = [], []
    for row, ct in zip(packet['crib'], packet['ciphertext']):
        known = next((i for i, x in enumerate(row) if x is None), len(row))
        assert all(x is None for x in row[known:])
        text = row[:known]
        texts.append(text)
        glyphs.append(ct[:known])
        word = ()
        for i, x in enumerate(text):
            obs.append((ids[word], packet['readers'][x], ct[i]))
            if i == len(text)-1:
                continue
            child = word+(x,)
            if child not in ids:
                ids[child] = len(ids)
                links.append((ids[word], ids[child], x))
            word = child
    return ids, links, obs, texts, glyphs

def serialize(tag, packet, moves=None, names=None, cap=300, enumlim=0):
    n, a = packet['n'], packet['a']
    ids, links, obs, texts, glyphs = prefix(packet)
    lines = [' '.join(map(str, [n, a, 4, cap-.75, enumlim, 1340, 0])),
             ' '.join(map(str, packet['readers'])),
             ' '.join(map(str, names if names is not None else [-1]*n))]
    lines += [' '.join(map(str, row)) for row in
              (moves if moves is not None else [[-1]*n for _ in range(a)])]
    lines.append(f'{len(ids)} {len(links)} {len(obs)}')
    lines += [' '.join(map(str, row)) for row in links+obs]
    lines += ['0', str(len(texts))]
    for text, ct in zip(texts, glyphs):
        lines.append(' '.join(map(str, [len(text), *text, *ct])))
    path = G/'inputs'/(tag+'.txt')
    path.write_text('\n'.join(lines)+'\n')
    return path

def decode(flat, n, a):
    return dict(q=flat[a*n:(a+1)*n],
                T=[[(flat[x*n+r]-1)%n for r in range(n)] for x in range(a)])

def seal(tag):
    path = G/'outputs'/(tag+'.json')
    dump('SEAL_'+tag, dict(utc=utc(), output=pin(path)))
    return read(path)

def compact(data):
    return {k: v for k, v in data.items() if k not in ('solutions', 'root_domains')}

def native_job(tag, packet, moves=None, names=None, cap=300, enumlim=0, root=False, factor=False):
    inp = serialize(tag, packet, moves, names, cap, enumlim)
    args = [G/'solver', inp, G/'outputs'/(tag+'.json')]
    if root:
        args.append('root')
    elif factor:
        args.append('factor')
    return args, tag, cap

def plant(language):
    return read(ROOT/f'generated/cr1327/inputs/p43_{language}_75.json')

def answer(language):
    return read(ROOT/f'generated/cr1327/answers/p43_{language}_75.json')

def specs():
    return read(ROOT/'results/conflictrepair_1327_20261116/STAGE1_INPUTS.json')['rows']

def blank_rows(language, k):
    if k == 'all':
        return sorted({x for row in plant(language)['crib'] for x in row
                       if x is not None and x})
    return next(v['corrupted_letters'] for v in specs()
                if v['language'] == language and v['k'] == k)

def moves_for(language, k):
    ans = answer(language)
    blank = blank_rows(language, k)
    return [row if j not in blank else [-1]*43
            for j, row in enumerate(ans['key']['T'])]

def check_prefix(packet, key):
    assert legal(key, packet['n'], packet['a'])
    _, _, _, texts, glyphs = prefix(packet)
    assert encrypt(texts, key, packet['n'], packet['a']) == glyphs
    assert decrypt(glyphs, key, packet['n'], packet['a']) == texts
    return True

def audit_root(packet, key, data):
    ids, links, obs, texts, glyphs = prefix(packet)
    n, a = packet['n'], packet['a']
    states = [None]*len(ids)
    states[0] = key['q'][:]
    for b, c, x in links:
        states[c] = [states[b][(v+1)%n] for v in key['T'][x]]
    truth = [[(v+1)%n for v in row] for row in key['T']]+states
    domains = data['root_domains']
    assert data['root_consistent'] and data['root_complete']
    assert len(domains) == len(truth)*n
    assert all(mask & (1 << value) for mask, value in zip(domains, sum(truth, [])))
    return len(domains)

def build():
    background()
    clock('stage0_build_before', True)
    # Preserve the explicitly allowed lane2 predecessors in task-owned storage.
    predecessor = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/tp1335')
    for name, target in [('source_v1.cpp', 'tp1335_source_v1.cpp'),
                         ('solver', 'tp1335_solver')]:
        shutil.copyfile(predecessor/name, G/target)
    shutil.copyfile(ROOT/'scripts/tp1335_solver.cpp', G/'tp1335_source_v2.cpp')
    exporter = (ROOT/'scripts/lz1333_search.cpp').read_text()
    before = 'catalogue();rng.seed(1333000+n);int sat=0,unsat=0;uint64_t checked=0;'
    after = (before+'ofstream export_partials(out+".partials");'
             "export_partials<<n<<' '<<a<<' '<<count<<'\\n';"
             "for(int r:rs)export_partials<<r<<' ';export_partials<<'\\n';")
    assert exporter.count(before) == 1
    exporter = exporter.replace(before, after)
    before = 'assert(actual==expected);if(actual)'
    after = ("export_partials<<j<<' '<<expected;for(int r=0;r<n;++r)"
             "export_partials<<' '<<q[r];export_partials<<'\\n';"+before)
    assert exporter.count(before) == 1
    (G/'lazy_export.cpp').write_text(exporter.replace(before, after))
    dump('PROTOCOL', dict(utc=utc(), model='L1249,p43,A27,T0 identity,supplied readers,unknown bijective names',
        observations='Only766 supplied prefix emissions; merged plaintext-prefix trie; shared reset.',
        propagation='1335 forward/inverse permutation domains, composition filters, matching/SCC all-different;64-bit masks. Unknown reset naming is a forward/inverse permutation. Hard support4 plus exact L1249 identity/3-cycle/double-swap shape existence; union all compatible shapes when at least2 support vertices required.',
        search='1333 chronological lazy backward traces; domain-restricted values in matching-name/identity/increasing-T-source order. Global trajectory propagation after every choice. Full legal key completions and remaining namings enumerated at every prefix-feasible leaf. No restart duplication. Ladder-only: count legal completions of rows absent from every prefix transition independently and multiply by the representative-key count. Store at most256 full-size example keys; counting continues. Stage2 disables this factoring.',
        stage0='5/6/7-card full-set brute comparisons including multi-solution partial prefixes;1333 identical10000 random seven-card partials;true EN/FI key roots and independent nine-message replay;reproduce old EN3 key and exhaust EN3;inherited7-card4/17161 tuple comparison separately.',
        stage0_interpretation='The1332 four tuples belong to its seven-card two-row toy, not to EN43 k3. Both checks are performed without conflating their denominators.',
        stage1='Both languages k3,8,14:300s each;all24EN/19FI prefix-used rows:1200s each. All undamaged rows supplied as1333. Enumerate until exhaustion or budget, recording first key and full count. One old lazy cell rerun.',
        go='k14 has a feasible key in both languages within300s AND all-row cell has a feasible key or exhausts in at least one language within1200s.',
        stage2='Only onGO:from scratch all-prefix-used rows blank;enumerate up to256 full prefix-feasible keys,beam256 each,certify best. All legal nine-message replays;>=1007/1027;every residual witnessed ciphertext-equivalent.',
        stage3='Only if at least one dev certificate and time remains:freeze code/budget/settings before2EN+2FI unused alias-checked plants+one shuffled-text null;1200s/case;3/4 plus null uncertified/readability tested.',
        workers=2, caps='Includes native startup;internal timer reserves0.75s;outer child is reaped.',
        inputs=['named1332/1333/1327/1322 synthetic inputs,dev answers,beam,language tables',
                'lane2/generated/tp1335/{source_v1.cpp,solver} read only',
                'scripts/tp1335_solver.cpp', 'named predecessor notes/receipts',
                'lane1 ledger/map and notes/pending/*_IDEAS_ROWS.md']))
    jobs = []
    for source, binary in [('scripts/tl1340_solver.cpp', 'solver'),
                           ('scripts/tl1340_oracle.cpp', 'oracle')]:
        jobs.append((['clang++', '-std=c++17', '-O3', ROOT/source, '-o', G/binary],
                     'compile_'+binary, 120))
    batch(jobs)
    batch([(['clang++', '-std=c++17', '-O3', '-I', ROOT/'scripts',
             G/'lazy_export.cpp', '-o', G/'lazy_export'], 'compile_lazy_export', 120)])
    pins = [pin(ROOT/'scripts'/s) for s in
            ('tl1340_solver.cpp', 'tl1340_oracle.cpp', 'tl1340_run.py',
             'lz1333_search.cpp', 'tp1335_solver.cpp')]
    for la in ('en', 'fi'):
        pins += [pin(ROOT/f'generated/cr1327/{folder}/p43_{la}_75.json')
                 for folder in ('inputs', 'answers')]
    for name in ('tiny', 'en', 'fi'):
        for ext in ('in', 'warm'):
            src = ROOT/f'generated/lz1333/inputs/{name}.{ext}'
            shutil.copyfile(src, G/'inputs'/src.name)
            pins.append(pin(src))
    dump('INPUT_PINS', pins)
    dump('BUILD', dict(sources=pins[:5], binaries=[pin(G/x) for x in
                       ('solver', 'oracle', 'lazy_export')]))
    checkpoint('stage0_build')

def tiny_packets():
    rng = random.Random(1340001)
    packets = []
    for n, a, supplied in [(5, 3, [2, 2]), (6, 2, [3, 2]), (7, 2, [4, 3])]:
        rs = readers(n, a)
        T = [list(range(n))]
        for j in range(1, a):
            rows = [list(p) for p in itertools.permutations(range(n))
                    if defect(p) in (0, 2) and
                    all((p[r]+1)%n != rs[j] for r in rs)]
            T.append(rng.choice(rows))
        key = dict(q=rng.sample(range(n), n), T=T)
        text = [[rng.randrange(a) for _ in range(6)] for _ in range(2)]
        ct = encrypt(text, key, n, a)
        packet = dict(n=n, a=a, readers=rs, ciphertext=ct,
                      crib=[row[:k]+[None]*(len(row)-k) for row, k in zip(text, supplied)])
        packets.append((f'tiny{n}', packet))
    packets.append(('tiny1332', read(ROOT/'generated/cr1327/inputs/tiny.json')))
    return packets

def checks():
    background()
    clock('stage0_checks_before', True)
    tiny = []
    for tag, packet in tiny_packets():
        write(G/'inputs'/(tag+'.json'), packet)
        job = native_job(tag, packet, cap=180, enumlim=0)
        timing = batch([job,
                       ([G/'oracle', 'brute', job[0][1], G/'outputs'/(tag+'_brute.json')],
                        tag+'_brute', 180)])
        got, expected = seal(tag), seal(tag+'_brute')
        assert got['status'] == 'ALL' and got['exhaustive']
        found = set(map(tuple, got['solutions']))
        wanted = set(map(tuple, expected['solutions']))
        assert len(found) == len(got['solutions']) and found == wanted
        assert len(found) > 1
        for flat in found:
            check_prefix(packet, decode(flat, packet['n'], packet['a']))
        row = dict(tag=tag, cards=packet['n'], solutions=len(found),
                   row_tuples=expected['row_tuples'], naming_trials=expected['naming_trials'],
                   nodes=got['nodes'], seconds=got['elapsed_seconds'], exact_set_agreement=True)
        if tag == 'tiny1332':
            assert len(found) == 4 and expected['row_tuples'] == 17161
        tiny.append(row)
        dump('TINY', dict(status='PASS_SO_FAR', cases=tiny))
        checkpoint('stage0_'+tag, **row)
    dump('TINY', dict(status='PASS', cases=tiny))
    args = [G/'lazy_export', 'extend', G/'inputs/tiny.in', G/'inputs/tiny.warm',
            G/'outputs/old_extend.json', 10000]
    batch([(args, 'old_extend', 180)])
    batch([([G/'oracle', 'extend', G/'outputs/old_extend.json.partials',
             G/'outputs/new_extend.json'], 'new_extend', 180)])
    old, new = seal('old_extend'), seal('new_extend')
    assert (old['extendable'], old['inconsistent']) == (new['extendable'], new['inconsistent'])
    dump('EXTENDABILITY', dict(status='PASS', old=old, new=new))
    checkpoint('stage0_10000_partials', extendable=new['extendable'], inconsistent=new['inconsistent'])
    # Known-key emission/update round trips are independent of trajectory domains.
    roundtrips, roots = [], []
    for la in ('en', 'fi'):
        packet, ans = plant(la), answer(la)
        assert certificate(packet, ans['key'], ans['plaintext'])
        assert physical(ans['plaintext'], ans['key'], 43) == packet['ciphertext']
        roundtrips.append(dict(language=la, messages=9, characters=1027,
                               pull_encrypt_push_decrypt_and_independent_physical=True))
    jobs = [native_job('true_'+la, plant(la), answer(la)['key']['T'], cap=120,
                       enumlim=1) for la in ('en', 'fi')]
    batch(jobs)
    for la in ('en', 'fi'):
        data = seal('true_'+la)
        assert data['solution_count'] == 1
        key = decode(data['solutions'][0], 43, 27)
        assert key == answer(la)['key']
        audit = audit_root(plant(la), answer(la)['key'], data)
        roots.append(dict(language=la, mode='all_moves_supplied_names_unknown',
                          truth_domain_entries=audit, **compact(data)))
    # The names-unknown, all-prefix-used-row-blank roots must also keep truth.
    jobs = [native_job('root_'+la, plant(la), moves_for(la, 'all'), cap=120,
                       root=True) for la in ('en', 'fi')]
    batch(jobs)
    for la in ('en', 'fi'):
        data = seal('root_'+la)
        audit = audit_root(plant(la), answer(la)['key'], data)
        roots.append(dict(language=la, mode='all_used_rows_blank_names_unknown',
                          truth_domain_entries=audit, **compact(data)))
    dump('ROOTS', dict(status='PASS', cases=roots, roundtrips=roundtrips))
    mirrors = []
    for tags in [('true_en', 'true_fi'), ('root_en', 'root_fi')]:
        batch([([G/'oracle', 'mirror', G/'inputs'/(tag+'.txt'),
                 G/'outputs'/('mirror_'+tag+'.json')], 'mirror_'+tag, 120)
               for tag in tags])
        mirrors += [seal('mirror_'+tag) for tag in tags]
    dump('INVERSE_AUDIT', dict(status='PASS', cases=mirrors,
        forward_inverse_pairs=sum(v['forward_inverse_pairs'] for v in mirrors)))
    checkpoint('stage0_fullsize_roots', audited_entries=sum(v['truth_domain_entries'] for v in roots),
               physical_characters=2054)
    old = read(ROOT/'generated/lz1333/outputs/pilot_en_3.json')
    assert old['solutions'] == 1
    batch([native_job('old_en3_key', plant('en'), old['moves'], cap=120, enumlim=0)])
    replay = seal('old_en3_key')
    assert replay['solution_count'] >= 1 and replay['exhaustive']
    for flat in replay['solutions']:
        check_prefix(plant('en'), decode(flat, 43, 27))
    timing = batch([native_job('exhaust_en3', plant('en'), moves_for('en', 3),
                               cap=600, enumlim=0)])
    en3 = seal('exhaust_en3')
    assert en3['status'] == 'ALL' and en3['exhaustive'], 'STAGE0_EN3_NOT_EXHAUSTED'
    found = set(map(tuple, en3['solutions']))
    assert len(found) == en3['solution_count']
    assert all(tuple(key) in found for key in replay['solutions'])
    for flat in found:
        check_prefix(plant('en'), decode(flat, 43, 27))
    # Independent absent-row factor check, including all unknown card namings.
    p = dict(n=6, a=3, readers=readers(6, 3),
             crib=[[1, 0, 1], [0, 1]], ciphertext=[])
    rng = random.Random(1340002)
    t = [list(range(6))]
    for j in (1, 2):
        legalrows = [list(v) for v in itertools.permutations(range(6))
                     if defect(v) in (0, 2) and all((v[r]+1)%6 != p['readers'][j]
                                                   for r in p['readers'])]
        t.append(rng.choice(legalrows))
    key = dict(q=rng.sample(range(6), 6), T=t)
    p['ciphertext'] = encrypt(p['crib'], key, 6, 3)
    job = native_job('factor_tiny', p, cap=120, factor=True)
    batch([job, ([G/'oracle', 'brute', job[0][1], G/'outputs/factor_brute.json'],
                  'factor_brute', 120)])
    factored, brute = seal('factor_tiny'), seal('factor_brute')
    assert factored['exhaustive'] and factored['independent_rows']
    def quotient(flat):
        v = list(flat)
        for row, count in factored['independent_rows']:
            v[row*6:(row+1)*6] = [-1]*6
        return tuple(v)
    assert set(map(quotient, factored['solutions'])) == set(map(quotient, brute['solutions']))
    assert len(brute['solutions']) == factored['solution_count']*math.prod(v[1] for v in factored['independent_rows'])
    factor_check = dict(status='PASS', full_keys=len(brute['solutions']),
                        representatives=factored['solution_count'],
                        independent_rows=factored['independent_rows'])
    dump('FACTOR_CHECK', factor_check)
    dump('CORRECTNESS', dict(status='PASS', tiny=tiny, extension=new,
        roots=roots, roundtrips=roundtrips,
        inverse_audit=mirrors, independent_factor=factor_check,
        en3=dict(**compact(en3), prior_first_key_admitted=True,
                 old_key_namings=replay['solution_count'], every_key_checked=True),
        clarification='The4/17161 comparison is the seven-card toy; EN43 k3 has its separately measured count.'))
    checkpoint('stage0_complete', status='PASS', en3_feasible_keys=en3['solution_count'],
               en3_nodes=en3['nodes'], en3_seconds=en3['elapsed_seconds'])

def ladder():
    background()
    clock('stage1_before', True)
    assert read(R/'CORRECTNESS.json')['status'] == 'PASS'
    rows = []
    # Every rung enumerates to exhaustion or the specified time, rather than
    # discarding all keys after the first prefix-feasible one.
    for k in (3, 8, 14, 'all'):
        cap = 1200 if k == 'all' else 300
        jobs = [native_job(f'ladder_{la}_{k}', plant(la), moves_for(la, k), cap=cap,
                           enumlim=0, factor=True) for la in ('en', 'fi')]
        timing = batch(jobs)
        for la in ('en', 'fi'):
            tag = f'ladder_{la}_{k}'
            data = seal(tag)
            audit_root(plant(la), answer(la)['key'], data)
            for flat in data['solutions']:
                check_prefix(plant(la), decode(flat, 43, 27))
            row = dict(language=la, k=k, blank=blank_rows(la, k), budget_seconds=cap,
                       **compact(data), **timing[tag])
            row['full_feasible_key_count'] = data['solution_count']*math.prod(v[1] for v in data['independent_rows'])
            row['representative_keys_checked'] = len(data['solutions'])
            row['root_name_fixes'] = sum(v.bit_count() == 1 for v in
                                          data['root_domains'][27*43:28*43])
            row['supplied_move_entries'] = (27-len(row['blank']))*43
            row['new_root_move_fixes'] = data['root_fixed']-row['supplied_move_entries']
            if la == 'en' and k == 8:
                prior_v1 = read(R/'V1_LADDER.json')
                full = next(v['summary']['solution_count'] for v in prior_v1['files']
                            if v['path'].endswith('ladder_en_8.json'))
                assert data['exhaustive'] and row['full_feasible_key_count'] == full
            row['outcome'] = 'EXHAUSTED' if data['exhaustive'] else 'FOUND_CAPPED' if data['solution_count'] else 'CAPPED'
            rows.append(row)
            dump('LADDER_'+la+'_'+str(k), row)
        dump('LADDER', dict(complete=k == 'all', rows=rows))
        checkpoint('stage1_k'+str(k), rows=rows[-2:])
    # Unchanged1333 native binary and inputs, copied read-only into task storage.
    shutil.copyfile(ROOT/'generated/lz1333/lazy', G/'old_lazy')
    (G/'old_lazy').chmod(0o755)
    tag = 'lazy_control_en3'
    batch([([G/'old_lazy', 'search', G/'inputs/en.in', G/'inputs/en.warm',
             G/'outputs'/(tag+'.json'), ','.join(map(str, blank_rows('en', 3))),
             299.25, 1333001, 0], tag, 300)])
    control = seal(tag)
    prior = read(ROOT/'generated/lz1333/outputs/pilot_en_3.json')
    assert control['moves'] == prior['moves'] and control['nodes'] == prior['nodes']
    dump('LAZY_CONTROL', dict(**{k:v for k,v in control.items() if k != 'moves'},
        unchanged_binary=pin(G/'old_lazy'), prior_nodes=prior['nodes'], prior_seconds=prior['seconds'],
        prior_receipt=pin(ROOT/'results/lazyrows_1333_20261116/PILOT_LADDER.csv')))
    go = (all(v['solution_count'] > 0 for v in rows if v['k'] == 14)
          and any(v['solution_count'] > 0 or v['exhaustive'] for v in rows if v['k'] == 'all'))
    growth = []
    for la in ('en', 'fi'):
        v = {str(r['k']): r for r in rows if r['language'] == la}
        growth.append(dict(language=la,
            nodes_ratio_8_over_3=v['8']['nodes']/max(1, v['3']['nodes']),
            seconds_ratio_8_over_3=v['8']['elapsed_seconds']/max(.000001, v['3']['elapsed_seconds']),
            caveat='Capped counts are work observed, not full tree sizes; no completion-time extrapolation.'))
    dump('STAGE1', dict(status='GO' if go else 'STOP', go=go, rows=rows,
                        growth=growth, control={k:v for k,v in control.items() if k != 'moves'},
                        stage2='ADMITTED' if go else 'SKIPPED_RULE',
                        stage3='PENDING_DEV_CERTIFICATE' if go else 'SKIPPED_RULE'))
    checkpoint('stage1_complete', go=go, growth=growth)

if __name__ == '__main__':
    {'build': build, 'checks': checks, 'ladder': ladder}[sys.argv[1]]()
