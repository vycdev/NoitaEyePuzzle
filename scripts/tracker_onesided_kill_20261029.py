"""Frozen one-sided tracker retry. Each command is sequential and clock-charged."""
import os
for _key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_key] = '1'
import sys
sys.dont_write_bytecode = True
import datetime as dt
from fractions import Fraction
import hashlib
import json
import math
import pathlib
import re
import subprocess
import time
from scipy.stats import binom
from tracker_cyclic_statistic_20261029 import violation
from tracker_onesided_statistic_20261029 import (
    score, tail_maps, shared_pairs, supplied_purity, intrinsic_purity,
    extends_one_cycle_power)

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT = ROOT / 'results/tracker_onesided_kill_20261029'
GEN = OUT / 'generated'
NODE = ['node', '--single-threaded', '--no-concurrent-recompilation',
        '--no-concurrent-marking', '--no-concurrent-sweeping', '--v8-pool-size=1']
LAWS = ['T_v2', 'm8', 'full']
STATS = ['S1', 'S2', 'S3']
BASES = {'pilot_a': 36000000, 'pilot_b': 36100000, 'reference': 36200000}


def now():
    return dt.datetime.now(dt.timezone.utc)


def put(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def pin(path):
    p = ROOT / path
    return dict(path=path, sha256=sha(p), bytes=p.stat().st_size)


def clock(stage):
    b = read('CLOCK_BASE.json')
    u = (now() - dt.datetime.fromisoformat(b['start_utc'])).total_seconds()
    m = b['initial_seconds'] + (time.monotonic_ns() - b['monotonic_ns']) / 1e9
    charged = max(u, m)
    q = dict(stage=stage, utc=now().isoformat(), utc_seconds=u,
             monotonic_seconds=m, charged_seconds=charged, remaining_seconds=10800-charged)
    with (OUT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(q) + '\n')
    print(json.dumps(q), flush=True)
    if charged >= 10800:
        raise RuntimeError('three-hour cap reached')
    return charged


def env():
    return dict(os.environ, TMPDIR=str(GEN / 'tmp'), XDG_CACHE_HOME=str(GEN / 'cache'),
                NOITA_DATA_ROOT=str(DATA), PYTHONDONTWRITEBYTECODE='1')


def balanced(base, n):
    en, fi = [], []
    t = base
    while len(en) < n // 2 or len(fi) < n // 2:
        q = en if t % 9 < 3 else fi
        if len(q) < n // 2:
            q.append(t)
        t += 1
    return [v for pair in zip(en, fi) for v in pair]


def packed(v):
    v = Fraction(v)
    return dict(numerator=v.numerator, denominator=v.denominator, value=float(v))


def unpacked(v):
    return Fraction(v['numerator'], v['denominator'])


def frozen():
    p = read('PROTOCOL.json')
    assert sha(OUT / 'PROTOCOL.json') == (OUT / 'PROTOCOL.sha256').read_text().strip()
    for q in p['pins']:
        assert pin(q['path']) == q, q['path']
    return p


def wrapper(maps, tail_length):
    S, H = [], []
    for f in maps:
        pairs = list(f.items())
        positions = [pairs[t % len(pairs)] for t in range(tail_length)]
        i = len(S)
        S.extend([[80]*8 + [a for a, b in positions], [81]*8 + [b for a, b in positions]])
        H.append(dict(i=i, j=i+1, start=0, other_start=0, length=8+tail_length))
    return H, S


def independent(H, S, which):
    # Separate fixed-label scalar loops; no production map/scoring helper.
    maps = []
    for h in H:
        if which == 'S3' and h['length'] < 28:
            continue
        f = [-1] * 83
        for t in range(8, h['length']):
            f[S[h['i']][h['start']+t]] = S[h['j']][h['other_start']+t]
        maps.append(f)
    total, denominator = 0, 0
    for i, f in enumerate(maps):
        for g in maps[i+1:]:
            trigger, disagreements = False, 0
            for x in range(83):
                if f[x] >= 0 and g[x] >= 0:
                    trigger |= f[x] == g[x] and f[x] != x
                    disagreements += f[x] != g[x]
                    if f[g[x]] >= 0 and g[f[x]] >= 0:
                        total += f[g[x]] != g[f[x]]
            if trigger:
                denominator += 1
                total += disagreements
    return Fraction(total, denominator) if which == 'S2' and denominator else Fraction(0) if which == 'S2' else Fraction(total)


def oracles():
    pure = [{x: (x+k) % 83 for x in range(83)} for k in [0, 1, 2, 82]]
    conflict = [{0: 1, 1: 2}, {0: 1, 1: 3}]
    noncyclic = [{x: (x+1) % 83 for x in range(83)}, {x: 2*x % 83 for x in range(83)}]
    old = [dict(name=n, expected=e, observed=violation(m)) for n, e, m in
           [('pure_power_family', 0, pure), ('planted_conflict', 2, conflict),
            ('noncyclic_pair', 165, noncyclic)]]
    assert all(x['expected'] == x['observed'] for x in old)
    cases = []
    for name, maps, L, which, expected in [
        ('S1_trim', conflict, 2, 'S1', Fraction(2)),
        ('S2_denominator_three', conflict+[conflict[0]], 20, 'S2', Fraction(4, 3)),
        ('S2_zero_denominator_despite_V1', [{0: 1, 1: 2}, {0: 2, 1: 0, 2: 3}], 20, 'S2', Fraction(0)),
        ('S3_nineteen_excluded', conflict, 19, 'S3', Fraction(0)),
        ('S3_twenty_included', conflict, 20, 'S3', Fraction(2))]:
        H, S = wrapper(maps, L)
        observed = score(H, S, which)
        assert observed == expected
        cases.append(dict(name=name, statistic=which, expected=packed(expected), observed=packed(observed)))
    # Deterministic finite map/label controls before any plant.
    import random
    rng = random.Random(202610293600)
    for _ in range(256):
        maps = []
        for __ in range(rng.randrange(1, 9)):
            L = rng.randrange(1, 30)
            maps.append(dict(zip(rng.sample(range(83), L), rng.sample(range(83), L))))
        H, S = wrapper(maps, rng.randrange(16, 34))
        renamed = [[(17*x+9) % 83 for x in s] for s in S]
        for which in STATS:
            v = score(H, S, which)
            assert v == independent(H, S, which)
            assert v == score(H, renamed, which)
    for f, expected in [({0: 1, 1: 2}, True), ({0: 0}, True),
                        ({0: 0, 1: 2}, False), ({0: 1, 1: 0}, False),
                        ({x: (x+1) % 83 for x in range(83)}, True)]:
        assert extends_one_cycle_power(f) == expected
    put('ORACLES.json', dict(status='PASS', step80_oracles=old, new_hand_oracles=cases,
        random_cases=256, independent_statistic_checks=768, relabel_checks=768,
        intrinsic_purity_hand_checks=5, plants_generated=0, Eye_reads=0))


def stage1():
    clock('before Stage1 freeze; no new plants or Eye input access')
    paths = {'AGENTS.md', 'scripts/tracker_cyclic_statistic_20261029.py',
             'scripts/tracker_onesided_statistic_20261029.py',
             'scripts/tracker_onesided_kill_20261029.py',
             'scripts/tracker_onesided_eye_20261029.cjs',
             'results/marathon7_20261029/FINGERPRINT_CARD.json'}
    pending = ['scripts/tracker_onesided_packets_20261029.cjs']
    while pending:
        name = pending.pop()
        if name in paths:
            continue
        paths.add(name)
        for dep in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)", (ROOT / name).read_text()):
            pending.append(str(pathlib.Path(name).parent / dep))
    audit = json.loads((ROOT / 'results/marathon7_20261029/SOURCE_AUDIT.json').read_text())
    for q in audit['source_books']:
        p = DATA / q['path']
        assert p.stat().st_size == q['bytes'] and sha(p) == q['sha256']
    p = dict(task='Tracker one-sided kill test', frozen_utc=now().isoformat(),
        launch_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        branch='codex/tracker-onesided-kill-20261029',
        owned_paths=['scripts/tracker_onesided*', 'notes/TRACKER_ONESIDED_KILL_20261029.md',
                     'results/tracker_onesided_kill_20261029/', 'notes/IDEAS.md',
                     'data/research-map.json', 'research-map.html', 'notes/pending/*_IDEAS_ROWS.md'],
        pins=[pin(q) for q in sorted(paths)], source_books=audit['source_books'],
        input_allowlist='Only explicit imported public source/protocol modules and nine named books. No scratch/truth/private fixture/historical answer access. data/derived/messages.json forbidden until Stage4 gate.',
        statistics=[dict(id='S1', definition='Unchanged step80 V: trim first8 aligned positions of every canonical detected passage; sum shared-nonidentity-arrow-triggered common-domain disagreements plus defined noncommuting composition starts over unordered map pairs.'),
                    dict(id='S2', definition='S1 V divided by the number of unordered map pairs sharing at least one nonidentity arrow; exactly0 when denominator0. Use exact rational arithmetic for ranks.'),
                    dict(id='S3', definition='Unchanged V restricted to passages with length-8>=20 aligned positions; trim8 then collapse arrows. No change to detector.')],
        primary=dict(direction='target ABOVE T_v2', n=400, formula='(1 + count(ref >= target))/(n+1)',
                     inclusive=True, add_one=True, reject='p < .05', rejection_count_max=19,
                     floor=1/401, multiplicity_correction=None,
                     reason='One primary comparison after selection on independent synthetic data; no target-based selection.'),
        secondary='T_v4, m8 and full upper-tail inclusive ranks descriptive only; T_v4 never gates.',
        sampler='Unchanged step80 worker, totalEye(trial,.6), forced30/35lags, nine pinned books, reset/opening law, encoders and key priors. full means historical full_xgak prior.',
        oracles='Re-run step80 0/2/165; S2 denominator/zero-denominator and S3 length27/28 boundary hand oracles; all independent/random/label controls must pass or STOP.',
        pilot_a=dict(n_per_law=64, laws=LAWS, base=BASES['pilot_a'], balance='32EN/32FI; shared source hashes per trial',
            power='Same empirical plug-in scheme as step80: one independent deck target against400iid reference draws from64T_v2 values. Integrate binomial reference-count variation exactly: mean BinomCDF(19;400, empirical fraction T_v2>=target). Report m8/full separately.',
            selection='Choose highest minimum power over m8/full; exact numerical ties use S1 then S2 then S3. If maximum minimum<.60 stop.'),
        pilot_b=dict(n_per_law=64, laws=LAWS, base=BASES['pilot_b'], balance='32EN/32FI; fresh and source-paired',
            statistic='Chosen statistic ONLY; same power computation', gate='min(m8,full)>=.80; else too weak at eye length, close tracker cyclic sub-line and forbid Eye access',
            descriptive='Fraction T_v2 packets with chosen value0'),
        purity=dict(eligibility='Every canonical passage length>=28; trim first8; count positions before collapsing duplicate arrows',
            tracker='Fraction whose every tail arrow has one constant modular coordinate difference under the SAME supplied key lab cycle. Pooled passage counts plus packet fractions; empty denominator is null.',
            key_free='Also report exact SINGLE-map extendability to a power of an83cycle: all identity, or injective with no closed cycle shorter83. Eye uses this key-free descriptive check because no true cycle is supplied/fitted. Different maps need not share the same extending cycle; not evidence of a common cycle.'),
        stage4=dict(gate='Only PilotB PASS; freeze adapter receipt then read nine c1bodies once through unchanged detector, chosen score once and seal immediately',
            adapter='scripts/tracker_onesided_eye_20261029.cjs', input='data/derived/messages.json', raw_hashes=0,
            reference_n_per_law=400, reference_base=BASES['reference'], laws=['T_v2','T_v4','m8','full'],
            balance='200EN/200FI; fresh disjoint and shared source hashes per trial',
            interpretation='p<.05 primary: REJECTED for this two-voice tracker AND source law; otherwise COMPATIBLE. No whole-family exclusion.',
            prior_exposure='Published all-nine card, PMG-powers/F3 and earlier notes known; no fresh target holdout claimed. No raw/cached Eye arrays or maps read in Stages1-3.'),
        validation='Supplied-key roundtrip every generated packet; zero doubles; independent chosen statistic on every PilotB packet; rank-tail and source/key/balance checks; research-map build/tests and staged artifact budget.',
        resources='One sequential controller plus one single-threaded Node child; UV/numerical/V8 pools1; <=6total workers/threads. No subagents; helpers awaited. All temp/cache/bulk repository-local.',
        time_cap_seconds=10800, closeout_reserve_seconds=900)
    assert not (OUT / 'PROTOCOL.json').exists()
    put('PROTOCOL.json', p)
    (OUT / 'PROTOCOL.sha256').write_text(sha(OUT / 'PROTOCOL.json') + '\n')
    oracles()
    clock('Stage1 frozen protocol and all oracles PASS checkpoint')


def generation(label, laws, n):
    frozen()
    charged = clock('before ' + label + ' fresh synthetic generation')
    assert read('ORACLES.json')['status'] == 'PASS'
    trials = balanced(BASES[label], n)
    jobs = [dict(id=law, trial=t) for t in trials for law in laws]
    spec, dest = GEN / (label+'_jobs.json'), GEN / (label+'_packets.jsonl')
    spec.write_text(json.dumps(jobs) + '\n')
    seconds = min(2400, 10800-charged-900)
    assert seconds > 30
    with (GEN / 'logs' / (label+'.log')).open('w') as f:
        subprocess.run(NODE + [str(ROOT / 'scripts/tracker_onesided_packets_20261029.cjs'),
            str(spec), str(dest), str(time.time()+seconds)], cwd=ROOT, env=env(),
            stdout=f, stderr=subprocess.STDOUT, timeout=seconds, check=True)
    packets = [json.loads(line) for line in dest.read_text().splitlines()]
    assert len(packets) == len(jobs)
    for t in trials:
        assert len({p['source_sha'] for p in packets if p['trial'] == t}) == 1
    for law in laws:
        group = [p for p in packets if p['id'] == law]
        assert len({p['key_hash'] for p in group}) == n
        assert {l: sum(p['language'] == l for p in group) for l in ['en','fi']} == {'en': n//2, 'fi': n//2}
    assert all(p['roundtrip'] and p['doubles'] == 0 for p in packets)
    clock(label + ' generation/roundtrips/zero doubles checkpoint')
    return packets


def rows_for(packets, statistics):
    rows = []
    for p in packets:
        r = {k:p[k] for k in ['id','trial','language','book','source_sha','key_hash','roundtrip','doubles']}
        r['scores'] = {s: packed(score(p['H'], p['S'], s)) for s in statistics}
        r['characters'] = sum(map(len, p['S']))
        if p['id'] == 'T_v2':
            r['supplied_purity'] = supplied_purity(p['H'], p['S'], p['cycle_lab'])
            r['intrinsic_purity'] = intrinsic_purity(p['H'], p['S'])
        rows.append(r)
    return rows


def purity(rows, field='supplied_purity'):
    a = [r[field] for r in rows if r['id'] == 'T_v2']
    good, total = sum(x['pure'] for x in a), sum(x['eligible'] for x in a)
    return dict(pure=good, eligible=total, fraction=good/total if total else None,
                packets=len(a), packets_without_eligible=sum(x['eligible']==0 for x in a))


def power(target, reference):
    return math.fsum(float(binom.cdf(19, 400, sum(y >= x for y in reference)/len(reference)))
                     for x in target)/len(target)


def measure_power(rows, which):
    groups = {law:[unpacked(r['scores'][which]) for r in rows if r['id']==law] for law in LAWS}
    comparisons = {law:power(groups[law], groups['T_v2']) for law in ['m8','full']}
    return dict(statistic=which, powers=comparisons, minimum_power=min(comparisons.values()),
                tracker_zero_packets=sum(x == 0 for x in groups['T_v2']), n_per_law=64)


def stage2():
    clock('before Stage2 PilotA selection')
    packets = generation('pilot_a', LAWS, 64)
    rows = rows_for(packets, STATS)
    put('PILOT_A_VALUES.json', rows)
    tests = [measure_power(rows, s) for s in STATS]
    chosen = max(tests, key=lambda t:t['minimum_power'])
    status = 'PASS' if chosen['minimum_power'] >= .60 else 'FAIL_STOP'
    put('PILOT_A.json', dict(status=status, comparisons=tests, chosen=chosen['statistic'],
        chosen_minimum_power=chosen['minimum_power'], tracker_map_purity=purity(rows),
        tracker_intrinsic_purity=purity(rows, 'intrinsic_purity'),
        method='Exact one-sided empirical plug-in binomial integration; not a population power guarantee.'))
    clock('Stage2 PilotA selected ' + chosen['statistic'] + ' ' + status + ' checkpoint')


def stage3():
    frozen()
    clock('before Stage3 PilotB confirmation')
    a = read('PILOT_A.json')
    if a['status'] != 'PASS':
        put('PILOT_B.json', dict(status='NOT_RUN', reason='PilotA maximum minimum power below.60'))
        clock('Stage3 skipped checkpoint')
        return
    chosen = a['chosen']
    packets = generation('pilot_b', LAWS, 64)
    rows = rows_for(packets, [chosen])
    put('PILOT_B_VALUES.json', rows)
    result = measure_power(rows, chosen)
    result.update(status='PASS' if result['minimum_power'] >= .80 else 'FAIL_STOP_NO_EYE',
        tracker_zero_fraction=result['tracker_zero_packets']/64,
        tracker_map_purity=purity(rows), tracker_intrinsic_purity=purity(rows,'intrinsic_purity'))
    if result['status'] != 'PASS':
        result['interpretation'] = 'too weak at eye length; tracker cyclic sub-line closes'
    put('PILOT_B.json', result)
    clock('Stage3 PilotB ' + result['status'] + ' checkpoint')


def stage4():
    frozen()
    clock('before Stage4 conditional Eye adapter freeze')
    b = read('PILOT_B.json')
    if b['status'] != 'PASS':
        put('EYE_RESULT.json', dict(status='NOT_COMPUTED', reason='too weak at eye length',
            Eye_reads=0, Eye_statistic_evaluations=0, raw_Eye_hashes=0,
            interpretation='Tracker cyclic sub-line closes; no REJECTED/COMPATIBLE verdict.'))
        clock('Stage4 forbidden by power gate checkpoint')
        return
    put('EYE_ADAPTER_FREEZE.json', dict(utc=now().isoformat(),
        sha256=sha(ROOT / 'scripts/tracker_onesided_eye_20261029.cjs'),
        detector_sha256=sha(ROOT / 'scripts/isomorph_selection_matched_20261028.cjs'),
        statistic=b['statistic'], statistic_sha256=sha(ROOT / 'scripts/tracker_onesided_statistic_20261029.py'),
        operations='Single raw read, c0removed, unchanged detector; chosen score once plus descriptive intrinsic single-map purity; seal immediately. No fitted cycle.'))
    (OUT / 'EYE_ADAPTER_FREEZE.sha256').write_text(sha(OUT / 'EYE_ADAPTER_FREEZE.json')+'\n')
    dest = GEN / 'eye_packet.json'
    subprocess.run(NODE + [str(ROOT / 'scripts/tracker_onesided_eye_20261029.cjs'), str(dest)],
        cwd=ROOT, env=env(), check=True, timeout=60)
    p = json.loads(dest.read_text())
    v = score(p['H'], p['S'], b['statistic'])
    put('EYE_SEALED.json', dict(utc=now().isoformat(), statistic=b['statistic'], value=packed(v),
        intrinsic_map_purity=intrinsic_purity(p['H'],p['S']), passages=len(p['H']),
        Eye_reads=1, Eye_statistic_evaluations=1, raw_Eye_hashes=0))
    clock('Stage4 chosen Eye value sealed checkpoint')
    packets = generation('reference', ['T_v2','T_v4','m8','full'], 400)
    rows = rows_for(packets, [b['statistic']])
    put('REFERENCE_VALUES.json', rows)
    tests = []
    for law in ['T_v2','T_v4','m8','full']:
        ref = [unpacked(r['scores'][b['statistic']]) for r in rows if r['id']==law]
        le, ge = sum(x<=v for x in ref), sum(x>=v for x in ref)
        pv = (1+ge)/401
        tests.append(dict(law=law,n=400,le=le,ge=ge,one_sided_upper_p=pv,
            primary=law=='T_v2',verdict=('REJECTED' if pv<.05 else 'COMPATIBLE') if law=='T_v2' else 'DESCRIPTIVE'))
    put('EYE_RESULT.json', dict(status='COMPLETE', statistic=b['statistic'], value=packed(v), tests=tests,
        map_purity=read('EYE_SEALED.json')['intrinsic_map_purity'], Eye_reads=1,
        Eye_statistic_evaluations=1, raw_Eye_hashes=0, floor=1/401))
    clock('Stage4 fresh references and ranks checkpoint')


def validate():
    clock('before Stage5 independent validation')
    p = frozen()
    labels = ['pilot_a'] + (['pilot_b'] if (GEN/'pilot_b_packets.jsonl').exists() else [])
    if (GEN/'reference_packets.jsonl').exists():
        labels.append('reference')
    total, characters, checks = 0, 0, 0
    alltrials = []
    for label in labels:
        packets = [json.loads(l) for l in (GEN/(label+'_packets.jsonl')).read_text().splitlines()]
        saved = read({'pilot_a':'PILOT_A_VALUES.json','pilot_b':'PILOT_B_VALUES.json','reference':'REFERENCE_VALUES.json'}[label])
        assert len(saved)==len(packets)
        ids = set()
        for packet, row in zip(packets,saved):
            assert packet['trial']==row['trial'] and packet['id']==row['id']
            assert packet['roundtrip'] and not packet['doubles']
            assert not any(x==y for s in packet['S'] for x,y in zip(s,s[1:]))
            total += 1
            characters += sum(map(len,packet['S']))
            ids.add(packet['trial'])
            if label=='pilot_b':
                which=read('PILOT_B.json')['statistic']
                assert independent(packet['H'],packet['S'],which)==unpacked(row['scores'][which])
                checks += 1
        alltrials.append(ids)
        io = json.loads((GEN/(label+'_packets.jsonl.IO.json')).read_text())
        assert not any('/scratch/' in s or s.endswith('/messages.json') or s.endswith('/MAPS.json') for s in io['files'])
    for i, a in enumerate(alltrials):
        for b in alltrials[i+1:]:
            assert not a & b
    assert [k for k in range(401) if (1+k)/401 < .05] == list(range(20))
    errors=[]
    for q in [0,.1,.5,1]:
        direct=math.fsum(math.comb(7,k)*q**k*(1-q)**(7-k) for k in range(3))
        errors.append(abs(direct-float(binom.cdf(2,7,q))))
    assert max(errors)<1e-12
    audit=[]
    for q in p['pins']:
        if q['path'].startswith('scripts/tracker_onesided'):
            continue
        raw=subprocess.check_output(['git','show',p['launch_commit']+':'+q['path']],cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest()==q['sha256']
        audit.append(q)
    for q in p['source_books']:
        assert sha(DATA/q['path'])==q['sha256']
    put('SOURCE_AUDIT.json',dict(status='PASS', historical_pins_unchanged=audit,
        source_books=p['source_books'], AGENTS_unchanged=True, new_corpora=0))
    put('VALIDATION.json',dict(status='PASS',supplied_key_roundtrip_packets=total,
        characters=characters,adjacent_doubles=0,independent_pilot_b_statistic_checks=checks,
        trial_ranges_disjoint=True,source_pairing_and_key_uniqueness=True,
        language_balance_per_law=True,rank_rejection_count_max=19,
        independent_binomial_checks=4,max_binomial_error=max(errors),
        Eye_statistic_recomputations=0,all_compute_children_awaited=True))
    clock('Stage5 validation PASS checkpoint')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
