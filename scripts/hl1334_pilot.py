"""Unchanged 1321 W4 search, with a longer inclusive budget and file-only observations.

python -B scripts/hl1334_pilot.py stage0
python -B scripts/hl1334_pilot.py pilot
"""
from hl1334_common import *
import hl1334_common as frozen

POINTS = [600, 1200, 2400, 4800]

def stage0():
    now = dt.datetime.now(dt.timezone.utc)
    start = dt.datetime.fromisoformat('2026-11-16T17:57:55+00:00')
    assert not (R/'START.json').exists(), 'REFUSE_TO_RESET_TASK_CLOCK'
    write(R/'START.json', dict(start_utc=start.isoformat(),
          start_monotonic=time.monotonic()-(now-start).total_seconds(),
          hard_awake_seconds=12600, workers=2, synthetic_only=True,
          clock='monotonic awake clock; owner states this Mac never sleeps',
          owned=['scripts/hl1334*', 'generated/hl1334', 'results/heavylong_1334_20261116',
                 'notes/HEAVYLONG_20261116.md', 'notes/pending/step1334_IDEAS_ROWS.md'],
          allowlist='1321/1283 solver functions and specified public synthetic development receipts; '
                    '1321 lane2 bulk read-only; historical readability code and compact receipts; '
                    'no Eye inputs, private fixture, current job state or other-lane writes'))
    clock('stage0_before')
    native = ROOT/'scripts/hw1321_search.cpp'
    expected = read(ROOT/'results/heavymove_1321_20261111/SOLVER_PRESERVATION.json')
    assert pin(native)['sha256'] == expected['native_unchanged']['sha256']
    assert pin(ROOT/'scripts/hw1321_run.py')['sha256'] == expected['current']['sha256']
    numerical(['clang++', '-O3', '-std=c++17', '-DHEAVYMOVE_W4', native,
               '-o', G/'wide'], G/'tmp/compile.log')
    for lang in ('en', 'fi'):
        for ext in ('npz', 'bin'):
            src = OLD/f'lm_{lang}.{ext}'
            shutil.copyfile(src, G/src.name)
        expected_lm = next(x for x in read(ROOT/'results/heavymove_1321_20261111/PROTOCOL.json')['LM']
                           if x['path'].endswith(f'lm_{lang}.bin'))
        assert pin(G/f'lm_{lang}.bin')['sha256'] == expected_lm['sha256']
    S, V, T = move_enum(29)
    assert len(S) == 221474
    np.savez(G/'moves.npz', sites=S, images=V, types=T)
    controls = []
    for lang in ('en', 'fi'):
        tag = 'w4_'+lang+'0'
        p, a = read(OLD/'inputs'/(tag+'.json')), read(OLD/'answers'/(tag+'.json'))
        p['crib'] = a['plaintext']
        assert certificate(p, a['key'], a['plaintext']) and physical(p, a['key'], a['plaintext'])
        native_input(p, G/'tmp'/(lang+'.in'))
        keyfile(G/'tmp'/(lang+'.warm'), a['key'])
        numerical([G/'wide', G/'tmp'/(lang+'.in'), G/f'lm_{lang}.bin',
                   G/'tmp'/(lang+'.native'), 0, 1283, G/'tmp'/(lang+'.warm')],
                  G/'tmp'/(lang+'.log'), 20)
        o = parse(G/'tmp'/(lang+'.native'))
        assert o['key'] == a['key'] and o['plaintext'] == a['plaintext']
        assert certificate(p, o['key'], o['plaintext'])
        controls.append(dict(language=lang, characters=1027, roundtrip=True))
    replay = []
    witnesses = read(ROOT/'results/heavymove_1321_20261111/KEY_WITNESSES.json')['rows']
    for tag in ('p75_w4_en0', 'p50_w4_en0'):
        p = read(OLD/'inputs'/(tag+'.json'))
        o = read(OLD/'outputs'/(tag+'.json'))
        a = read(OLD/'answers'/(p['answer_tag']+'.json'))
        w = next(w for w in witnesses if w['tag'] == tag)
        text, hits, known, score, lm = projected(p, o['key'], np.load(G/'lm_en.npz'))
        assert text == o['plaintext'] and abs(score-o['objective']) < 1e-7
        assert abs(lm-o['lm']) < 1e-7 and hits == w['reader_hits'] and known == w['crib_hits']
        g = selected_grade(p, a, o)
        assert g['correct'] == w['correct'] and g['certificate'] == w['certificate']
        assert g['correct'] == (1027 if tag.startswith('p75') else 618)
        assert g['certificate'] == tag.startswith('p75')
        replay.append(dict(tag=tag, input=pin(OLD/'inputs'/(tag+'.json')),
                           output=pin(OLD/'outputs'/(tag+'.json')), **g))
    readability_paths = [
        'results/heavymove_1321_20261111/READABILITY_REVIEW.json',
        'results/tcladder_1283_20261110/READABILITY.json',
        'scripts/fs1076_readability.py', 'scripts/m74g_1014_v3.py',
        'scripts/tc1326_grade.py', 'scripts/tt1298_run.py']
    write(R/'READABILITY_PINS.json', dict(pins=[pin(ROOT/p) for p in readability_paths],
          inherited_manual_rule=read(ROOT/readability_paths[0])['manual_review'],
          discrepancy='1321 used sealed manual review, with no selected threshold. '
                      '1326 grades physical recovery and accuracy; it does not invoke an automatic '
                      'readability check. The 1298 lineage additionally pins A27v3, diagnostic only '
                      'on Finnish. There is no shared validated bilingual automatic rule to reuse.',
          resolution='Preserve original manual coherence review; retain A27v3 as the frozen EN '
                     'diagnostic with its explicit Finnish limitation. No new thresholds or tuning.'))
    write(R/'STAGE0.json', dict(status='PASS', known_key_roundtrips=controls,
          saved_replays=replay, W4_moves=221474, binary=pin(G/'wide'),
          code_pins=[pin(ROOT/p) for p in ('scripts/hw1321_run.py', 'scripts/hw1321_search.cpp',
                     'scripts/tq1283_soft.py', 'scripts/rx1254_soft.py', 'scripts/nh1266_soft.py')],
          mathematical_solver_changed=False, readability_protocol_discrepancy=True))
    clock('stage0_checkpoint')
    print('STAGE0_PASS', flush=True)

def freeze():
    clock('stage1_before')
    assert read(R/'STAGE0.json')['status'] == 'PASS'
    if (R/'PILOT_FREEZE.json').exists():
        assert (R/'PRELAUNCH_CORRECTION.json').exists()
        assert not list((G/'outputs').glob('*.soft.npz'))
        assert not list((G/'outputs').glob('*.native'))
        return
    specs = []
    for lang in ('en', 'fi'):
        tag = 'w4_'+lang+'0'
        a = read(OLD/'answers'/(tag+'.json'))
        p = read(OLD/'inputs'/(tag+'.json'))
        p['crib'] = [[x if i < len(row)//2 else None for i, x in enumerate(row)]
                     for row in a['plaintext']]
        p.pop('answer_tag', None)
        assert sum(x is not None for row in p['crib'] for x in row) == 511
        assert certificate(p, a['key'], a['plaintext'])
        write(G/'inputs'/(lang+'.json'), p)
        write(G/'answers'/(lang+'.json'), a)
        specs.append(dict(tag=lang, development_book=a['book'], plant_seed=a['seed'],
                          input=pin(G/'inputs'/(lang+'.json')),
                          answer=pin(G/'answers'/(lang+'.json'))))
    write(R/'PILOT_FREEZE.json', dict(utc=utc(), specs=specs, budget_per_case=4800,
          workers=2, supplied=511, names='unknown; no names or moves supplied',
          solver='Verbatim 1321 smoother <=120s/480 iterations, exhaustive221474 W4 rounding, '
                 'single uninterrupted original annealer, seed1283, 3-second end reserve.',
          points=POINTS, go_rule='GO iff at least one final selected output certifies and has '
                 '>=1007 correct, OR both cases gain >=100 correct from1200 to4800; otherwise STOP.',
          observation='At600/1200/2400 seal latest atomic native incumbent file, whose save interval '
                      'is30s. Record actual age; final4800 is native final selection. '
                      'Correct/names/moves grade the solver-selected objective incumbent, '
                      'not an answer-selected candidate. Native cert-priority final selection unchanged.',
          repeats='Each development plant runs once for4800 inclusive seconds; no restarts by wrapper.',
          credit='Development only, no fresh/owner-gate or p83 credit. Synthetic only.'))
    clock('stage1_frozen_checkpoint')

def worker(tag):
    priority()
    beg = time.monotonic()
    p = read(G/'inputs'/(tag+'.json'))
    stem = G/'outputs'/tag
    native_input(p, str(stem)+'.in')
    setup_soft()
    frozen.prepare(p, stem, 120)
    round_w4(str(stem)+'.soft.npz', str(stem)+'.warm')
    numerical([G/'wide', str(stem)+'.in', G/f'lm_{tag}.bin', str(stem)+'.initial',
               0, 1283, str(stem)+'.warm'], G/'tmp'/(tag+'_initial.log'), 15)
    remaining = 4800-(time.monotonic()-beg)-3
    assert remaining > 1
    numerical([G/'wide', str(stem)+'.in', G/f'lm_{tag}.bin', str(stem)+'.native',
               remaining, 1283, str(stem)+'.warm'], G/'tmp'/(tag+'_anneal.log'), remaining+2)
    o = parse(str(stem)+'.native')
    o.update(seconds=time.monotonic()-beg, certificate=certificate(p, o['key'], o['plaintext']))
    assert o['seconds'] <= 4800 and legal(o['key'], 29)
    write(str(stem)+'.json', o)

def pilot():
    freeze()
    active = []
    seen = set()
    try:
        for tag in ('en', 'fi'):
            fd = (G/'tmp'/(tag+'_worker.log')).open('w')
            beg = time.monotonic()
            c = subprocess.Popen([PY, '-B', __file__, 'worker', tag], stdout=fd,
                                 stderr=subprocess.STDOUT, start_new_session=True)
            active.append(dict(tag=tag, c=c, fd=fd, beg=beg))
            event('WORKERS', dict(event='launch', tag=tag, pid=c.pid))
        while any(s['c'].poll() is None for s in active):
            for s in active:
                age = time.monotonic()-s['beg']
                assert age < 4815, 'PILOT_WORKER_OVERRUN'
                for t in POINTS[:-1]:
                    if age >= t and (s['tag'], t) not in seen:
                        src = G/'outputs'/(s['tag']+'.native')
                        assert src.exists(), 'MISSING_NATIVE_CHECKPOINT'
                        dst = G/'outputs'/f'{s["tag"]}.at{t}.native'
                        shutil.copyfile(src, dst)
                        event('SNAPSHOTS', dict(tag=s['tag'], nominal_seconds=t,
                              sampled_seconds=age, file_age_seconds=time.time()-src.stat().st_mtime,
                              snapshot=pin(dst)))
                        seen.add((s['tag'], t))
            time.sleep(1)
        for s in active:
            assert s['c'].returncode == 0, (s['tag'], (G/'tmp'/(s['tag']+'_worker.log')).read_text()[-2000:])
    finally:
        for s in active:
            if s['c'].poll() is None:
                os.killpg(s['c'].pid, signal.SIGINT)
                try:
                    s['c'].wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(s['c'].pid, signal.SIGKILL)
            s['c'].wait()
            s['fd'].close()
            event('WORKERS', dict(event='reap', tag=s['tag'], pid=s['c'].pid,
                                 returncode=s['c'].returncode))
    outputs = [G/'outputs'/f'{lang}.{suffix}' for lang in ('en','fi')
               for suffix in ('at600.native','at1200.native','at2400.native','json')]
    write(R/'PILOT_SEAL.json', dict(utc=utc(), outputs=[pin(p) for p in outputs],
                                  before_pilot_grading=True))
    rows = []
    for lang in ('en', 'fi'):
        p, a = read(G/'inputs'/(lang+'.json')), read(G/'answers'/(lang+'.json'))
        for t in POINTS:
            o = read(G/'outputs'/(lang+'.json')) if t == 4800 else parse(G/'outputs'/f'{lang}.at{t}.native')
            rows.append(dict(language=lang, seconds=t, **selected_grade(p, a, o)))
    gains = {lang: next(r['correct'] for r in rows if r['language']==lang and r['seconds']==4800)
             -next(r['correct'] for r in rows if r['language']==lang and r['seconds']==1200)
             for lang in ('en', 'fi')}
    cert_go = any(r['seconds']==4800 and r['passes_accuracy_and_physics'] for r in rows)
    go = cert_go or all(g >= 100 for g in gains.values())
    write(R/'PILOT.json', dict(status='COMPLETE', rows=rows, gains_1200_to_4800=gains,
          GO=go, decision='GO' if go else 'STOP', certificate_branch=cert_go,
          historical_1200_correct=618, historical_1200_certificate=False,
          observer_notes='Snapshots are latest30-second published incumbents; no extra solver calls. '
                         'Final certificate priority is the unchanged native behavior.'))
    clock('stage1_checkpoint')
    print(json.dumps(read(R/'PILOT.json')), flush=True)

if __name__ == '__main__':
    priority()
    if sys.argv[1] == 'stage0':
        stage0()
    elif sys.argv[1] == 'worker':
        worker(sys.argv[2])
    elif sys.argv[1] == 'pilot':
        pilot()
