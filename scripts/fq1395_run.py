"""Run the bounded FREQ83 synthetic puzzle practice stages, one child at a time."""
import ast
from contextlib import closing
import ctypes
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
import time

from fq1395_build import BULK, FROZEN, RECEIPTS, ROOT

HIST = ROOT / 'results/engladder_1378_20261117'
DECK = ROOT / 'results/deck83_1366_20261117'
FAIR = ROOT / 'results/fairgate_1386_20261117'
MULTI = ROOT / 'results/multicert_1383_20261117'
LANE1 = ROOT.parent / 'NoitaEyePuzzle'
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
TOTAL = sum(LENGTHS)
CARDS = 83
LETTERS = 27
READERS = [3 * x for x in range(LETTERS)]
FLOOR = -2.46
CLOSE_RESERVE = 120


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    temp = BULK / 'tmp' / ('receipt_' + path.name)
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')
    temp.replace(path)


def save(name, value):
    write(RECEIPTS / (name + '.json'), value)


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def pin(path):
    with path.open('rb') as file:
        digest = hashlib.file_digest(file, 'sha256').hexdigest()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=path.stat().st_size, sha256=digest)


def verify_pin(path, expected):
    actual = pin(path)
    assert all(actual[k] == expected[k] for k in ('bytes', 'sha256')), (actual, expected)
    return actual


def append(name, **data):
    with (RECEIPTS / (name + '.jsonl')).open('a') as file:
        file.write(json.dumps(dict(utc=utc(), **data), allow_nan=False) + '\n')


def clock(name, limit=12600, reserve=0):
    elapsed = awake() - read(RECEIPTS / 'START.json')['start_awake']
    free = shutil.disk_usage(ROOT).free
    append('CLOCK', event=name, awake_seconds=elapsed, remaining_seconds=12600-elapsed, free_bytes=free)
    if elapsed + reserve >= limit:
        raise TimeoutError(f'{name}: {elapsed:.3f}s awake + {reserve}s exceeds {limit}s')
    return elapsed


def checkpoint(name, **details):
    save(name, dict(utc=utc(), awake_seconds=clock(name+'_checkpoint'), **details))


def load_helpers():
    # Load the committed verifier and R2 rule functions without running their old drivers.
    for path, names in (
        (ROOT / 'scripts/tq1283_common.py', {'readers', 'inverse', 'defect', 'legal', 'encrypt', 'decrypt'}),
        (ROOT / 'scripts/mc1383_run.py', {'applyrule'}),
    ):
        nodes = [node for node in ast.parse(path.read_text()).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
        assert {node.name for node in nodes} == names
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), globals())


def setup():
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[key] = '1'
    os.environ.update(TMPDIR=str(BULK/'tmp'), TMP=str(BULK/'tmp'), TEMP=str(BULK/'tmp'),
                      XDG_CACHE_HOME=str(BULK/'cache'),
                      CLANG_MODULE_CACHE_PATH=str(BULK/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
    if sys.platform == 'darwin':
        ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    load_helpers()


def init():
    assert os.environ.get('FQ1395_REPLAY'), 'use a new FQ1395_REPLAY tag'
    assert not BULK.exists(), BULK
    for name in ('tmp', 'cache', 'inputs', 'outputs', 'receipts'):
        (BULK/name).mkdir(parents=True)
    save('START', dict(start_utc=utc(), start_awake=awake(), awake_cap=12600,
                       stage0_awake_cap=1800, workers=1, threads_each=1, synthetic_only=True))


def replay():
    original = read(HIST/'STAGE3_FREEZE.json')
    verify_pin(ROOT/original['binary']['path'], original['binary'])
    verify_pin(FROZEN, original['source'])
    built = BULK/'fq1395_decode.cpp'
    compile_args = ['clang++', '-O3', '-std=c++17', '-Wno-deprecated-declarations',
                    '-I', ROOT/'scripts', built, '-o', BULK/'decode']
    timed(compile_args, 'build', 40, 1800)
    save('BUILD', dict(original=original['binary'], resized=pin(BULK/'decode'),
                       original_source=original['source'], resized_source=pin(built),
                       capacity_diff=pin(RECEIPTS/'CAPACITY.diff')))
    history = read(HIST/'SEAL_DECODE_en0.json')
    historical_input = next(row for row in history['files'] if row['path'].endswith('.txt'))
    source = ROOT/historical_input['path']
    verify_pin(source,historical_input)
    lines = source.read_text().splitlines()
    header = lines[0].split()
    assert header[3]=='900'
    header[3] = '300'
    lines[0] = ' '.join(header)
    replay_input = BULK/'inputs/replay29.txt'
    replay_input.write_text('\n'.join(lines)+'\n')
    timed([BULK/'decode', replay_input, BULK/'outputs/replay29.json'], 'replay29', 300, 1800)


def timed(args, tag, cap, limit=12600):
    timeout = cap + 12
    clock('before_'+tag, limit, timeout)
    start = awake()
    expired = False
    log = BULK / 'tmp' / (tag+'.log')
    with log.open('w') as file, subprocess.Popen(args, cwd=ROOT, stdout=file,
                                                 stderr=subprocess.STDOUT) as child:
        append('CHILDREN', event='launch', tag=tag, pid=child.pid,
               native_cap=cap, watchdog=timeout, args=[str(x) for x in args])
        try:
            with closing(select.kqueue()) as queue:
                registration = [select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                              flags=select.KQ_EV_ADD|select.KQ_EV_ONESHOT,
                                              fflags=select.KQ_NOTE_EXIT)]
                try:
                    ready = queue.control(registration, 1, max(0, timeout-(awake()-start)))
                except ProcessLookupError:
                    ready = True
            if not ready:
                expired = True
                try:
                    os.kill(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            _, wait_status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(wait_status)
        finally:
            if child.returncode is None and child.poll() is None:
                child.kill()
                child.wait()
            append('CHILDREN', event='reap', tag=tag, pid=child.pid,
                   returncode=child.returncode, awake_seconds=awake()-start, watchdog_timeout=expired)
    duration = awake()-start
    clock('after_'+tag)
    if child.returncode and not expired:
        raise RuntimeError((tag, child.returncode, log.read_text()[-2000:]))
    return dict(awake_seconds=duration, watchdog_timeout=expired,
                returncode=child.returncode, peak_rss_bytes=usage.ru_maxrss)


def prepare():
    clock('before_packet_preparation', 1800)
    control = read(DECK/'STAGE0.json')
    bindings = {}
    for row in control['plants']:
        lang = row['language']
        bindings[lang+'75'] = row['input']
        bindings[lang+'_answer'] = row['answer']
    bindings['null75'] = control['null']['input']
    copies = {}
    for name, expected in bindings.items():
        original = LANE1 / expected['path']
        actual = verify_pin(original, expected)
        target = BULK / 'inputs' / (name+'.json')
        shutil.copyfile(original, target)
        copies[name] = dict(source=actual, copy=verify_pin(target, expected))

    plant = read(BULK/'inputs/en75.json')
    null = read(BULK/'inputs/null75.json')
    assert plant['crib'] == null['crib']
    unsupplied = [(b,t) for b,row in enumerate(plant['crib']) for t,x in enumerate(row) if x is None]
    assert len(unsupplied) == 261
    assert sorted(plant['ciphertext'][b][t] for b,t in unsupplied) == sorted(
        null['ciphertext'][b][t] for b,t in unsupplied)
    assert all(plant['ciphertext'][b][t] == null['ciphertext'][b][t]
               for b,row in enumerate(plant['crib']) for t,x in enumerate(row) if x is not None)

    tuner = read(FAIR/'GATE_FREEZE.json')
    tables = {}
    for row in tuner['tables']:
        base = Path(row['path']).name
        source = ROOT / 'generated/fb1367' / base if base.startswith('lm_') else Path(row['path'])
        tables[base] = verify_pin(source, row)
    rule = tuner['rule']
    verify_pin(ROOT/rule['path'], rule)
    r2 = read(MULTI/'RULE_FREEZE.json')
    assert r2['chosen_rule']=='R2' and r2['k']==20
    assert r2['R2_agreement']==.98 and r2['readability_floor']==FLOOR

    stage3 = read(HIST/'STAGE3_FREEZE.json')
    assert stage3['mode']=='frequent' and stage3['frontier_width']==20000
    assert stage3['frontier_bytes']==256<<20
    assert read(FAIR/'DECODER_CHOICE.json')['chosen']=='unchanged1378_binary'
    save('FREEZE', dict(model='L1249', card_count=CARDS, readers=READERS,
                        lengths=LENGTHS, move_support=4, mode='frequent', frontier_width=20000,
                        frontier_bytes=256<<20, corpus_tables=tables, crib_cases=copies,
                        full_known_cap=600, partial_known_cap=2400, correct_threshold=1007,
                        acceptance='any independently verified certificate at 1007/1027 or higher',
                        r2='frozen 1383 rule reported at partial rungs', r2_rule=rule,
                        old4_floor=FLOOR, null_rule='readable if any certificate reaches the floor',
                        roundtrip_control='planted key supplied, zero text characters supplied',
                        fixed_seed_field=1350, workers=1, threads_each=1,
                        fresh_gate=False, utc=utc()))
    return tables


def physical(packet, key, text):
    n, a = packet['n'], packet['a']
    assert packet['readers'] == readers(n, a)
    assert legal(key, n, a)
    assert list(map(len, text)) == list(map(len, packet['ciphertext']))
    assert all(0<=x<a for row in text for x in row)
    assert encrypt(text, key, n, a) == packet['ciphertext']
    assert decrypt(packet['ciphertext'], key, n, a) == text
    assert all(c is None or c==x for cr,row in zip(packet['crib'],text) for c,x in zip(cr,row))


def packet(tag, fraction, truth=None):
    base = tag if tag == 'null75' else tag[:2]+'75'
    data = read(BULK/'inputs'/(base+'.json'))
    assert list(map(len, data['ciphertext'])) == list(map(len, data['crib'])) == LENGTHS
    assert data['readers']==READERS and data['n']==CARDS and data['a']==LETTERS
    assert sum(c is not None for row in data['crib'] for c in row)==766
    if fraction == 100:
        data['crib'] = truth
    elif fraction < 75:
        for row in data['crib']:
            stop = len(row)*fraction//100
            assert None not in row[:stop]
            row[stop:] = [None]*(len(row)-stop)
    return data


def serialize(data, tag, cap, tables, key):
    # Same prefix trie and pre-update emission observations as the 29-card packet.
    ids = {(): 0}
    edges = []
    observations = []
    for crib, cipher in zip(data['crib'], data['ciphertext']):
        prefix = ()
        known = next((i for i,x in enumerate(crib) if x is None), len(crib))
        assert all(x is None for x in crib[known:])
        for i in range(known):
            x = crib[i]
            observations.append((ids[prefix], READERS[x], cipher[i]))
            if i+1<known:
                following = prefix+(x,)
                if following not in ids:
                    ids[following] = len(ids)
                    edges.append((ids[prefix], ids[following], x))
                prefix = following
    supplied = key or dict(q=[-1]*CARDS, T=[[-1]*CARDS]*LETTERS)
    lines = [[CARDS, LETTERS, 4, cap, int(key is not None), 1350, 0], supplied['q'],
             *supplied['T'], [len(ids),len(edges),len(observations)], *edges, *observations,
             [0], [len(data['ciphertext'])]]
    for cipher, crib in zip(data['ciphertext'],data['crib']):
        lines.append([len(cipher), *cipher, *(-1 if x is None else x for x in crib)])
    lang = data['language']
    path = BULK/'inputs'/(tag+'.txt')
    options = [ROOT/tables[f'lm_{lang}.bin']['path'], 0, '-',
               ROOT/tables[f'S_{lang}.bin']['path'], 20000, '-', 0, 'frequent']
    path.write_text('\n'.join(' '.join(map(str, row)) for row in lines)
                    +'\n'+'\n'.join(map(str, options))+'\n')
    return path, dict(states=len(ids), links=len(edges), known=len(observations),
                      names_supplied=key is not None, moves_supplied=key is not None)


def jsonlines(path):
    if path.is_file():
        with path.open() as file:
            for line in file:
                yield json.loads(line)


def native(data, tag, cap, tables, key=None, limit=12600):
    inp, framing = serialize(data,tag,cap,tables,key)
    out = BULK/'outputs'/(tag+'.json')
    assert not out.exists()
    child = timed([BULK/'decode',inp,out],tag,cap,limit)
    raw = read(out) if out.is_file() else {}
    if child['watchdog_timeout'] and not raw:
        # The native decoder always writes its first receipt before entering the frontier.
        assert not out.with_suffix('.json.certificates.jsonl').exists()
        raw = dict(nodes=0, distinct_texts=0, elapsed_seconds=child['awake_seconds'],
                   root_complete=False)
    fields = {name: value for name,value in raw.items() if not isinstance(value, list)}
    files = [pin(inp)] + [pin(path) for path in sorted(out.parent.glob(out.name+'*')) if path.is_file()]
    detail = dict(files=files, child=child, framing=framing, native=fields, cap_seconds=cap)
    if child['watchdog_timeout']:
        detail['status'] = 'WATCHDOG_CAPPED'
    else:
        assert fields, tag
        detail['status'] = fields['status']
    if fields:
        detail['nodes_per_second'] = fields['nodes']/fields['elapsed_seconds']
    save('SEAL_'+tag, detail)
    print(json.dumps(dict(tag=tag, status=detail['status'], nodes=fields.get('nodes'),
                          seconds=fields.get('elapsed_seconds'), certificates=fields.get('distinct_texts'))),
          flush=True)
    return detail


def verify_replay():
    clock('verify_29_card_prefix', 1800)
    history = read(HIST/'SEAL_DECODE_en0.json')
    historical_log = next(row for row in history['files'] if row['path'].endswith('.expansions.jsonl'))
    historical_path = ROOT/historical_log['path']
    verify_pin(historical_path, historical_log)
    output = BULK/'outputs/replay29.json'
    decision_log = output.with_suffix('.json.expansions.jsonl')
    native = read(output)
    assert native['status']=='CAPPED' and 300<=native['elapsed_seconds']<=312
    digest = hashlib.sha256()
    count = 0
    with decision_log.open('rb') as new, historical_path.open('rb') as old:
        for count,line in enumerate(new, 1):
            expected = old.readline()
            if line != expected:
                save('REPLAY_MISMATCH',dict(record=count,new=line.decode(),historical=expected.decode()))
                raise AssertionError(f'historical branch record {count} differs')
            digest.update(line)
        assert count and old.readline(), 'no strict historical prefix'
    summary = {k:native[k] for k in ('elapsed_seconds','nodes','maximum_depth','peak_rss_bytes',
                                     'first_certificate_seconds','distinct_texts')}
    scores = list(jsonlines(output.with_suffix('.json.certificates.jsonl')))
    summary.update(branch_records=count,branch_prefix_sha256=digest.hexdigest(),
                   nodes_per_second=native['nodes']/native['elapsed_seconds'],
                   historical_log=historical_log, historical_nodes=history['nodes'],
                   historical_seconds=history['elapsed_seconds'],
                   historical_nodes_per_second=history['nodes']/history['elapsed_seconds'],
                   certificates_at_floor=sum(row['old4']>=FLOOR for row in scores))
    checkpoint('REPLAY29',status='PASS',**summary)
    return summary


def score(text, data, table_path, order):
    import numpy as np

    model = np.memmap(ROOT/table_path,dtype='<f8',mode='r')
    total = 0.
    count = 0
    for body, crib in zip(text, data['crib']):
        for t,c in enumerate(crib):
            if c is not None:
                continue
            width = min(order, t+1)
            offset = sum(27**k for k in range(1,width))
            code = 0
            for x in body[t-width+1:t+1]:
                code = 27*code + x
            total += float(model[offset+code])
            count += 1
    return total/max(1,count)


def grade(tag, data, seal, tables, truth=None, partial=False):
    for item in seal['files']:
        verify_pin(ROOT/item['path'], item)
    out = BULK/'outputs'/(tag+'.json')
    fields = seal['native']
    all_scores = list(jsonlines(out.with_suffix('.json.certificates.jsonl')))
    witnesses = list(jsonlines(out.with_suffix('.json.texts.jsonl')))
    by_rank = {row['rank']:row for row in all_scores}
    assert len(all_scores)==len(by_rank)==fields.get('distinct_texts',0)
    if truth is not None:
        physical(data,truth['key'],truth['plaintext'])
    comparable = []
    flattened = []
    for row in witnesses:
        witness = row['witness']
        text = witness['plaintext']
        physical(data,dict(q=witness['q'],T=witness['T']),text)
        flattened.append(sum(text,[]))
        meta = by_rank[row['rank']]
        digest = hashlib.sha256(bytes(flattened[-1])).hexdigest()
        assert meta['text_sha256']==digest
        lang = data['language']
        s5 = score(text,data,tables[f'S_{lang}.bin']['path'],5)
        old4 = score(text,data,tables[f'lm_{lang}.bin']['path'],4)
        assert abs(s5-meta['S'])<1e-10 and abs(old4-meta['old4'])<1e-10
        differences = ([(b+1,t+1) for b,(candidate,target) in enumerate(zip(text,truth['plaintext']))
                        for t,(x,y) in enumerate(zip(candidate,target)) if x!=y]
                       if truth is not None else None)
        comparable.append(dict(rank=row['rank'],S=s5,old4=old4,differences=differences,
                               correct=TOTAL-len(differences) if differences is not None else None,
                               all_nine_exact=True,text_sha256=digest))
    assert len(witnesses)==min(1000,len(all_scores))
    best = max(comparable,key=lambda r:(r['correct'],r['S'])) if comparable and truth is not None else None
    selected = None
    if partial and comparable:
        import numpy as np
        index = applyrule('R2',np.asarray(flattened,dtype=np.uint8),
                          [r['S'] for r in comparable],[r['old4'] for r in comparable])
        if index is not None:
            selected = comparable[index]
    readable = sum(item['old4']>=FLOOR for item in all_scores) if partial or truth is None else None
    summary = dict(tag=tag,status=seal['status'],capacity_verified_witnesses=len(witnesses),
                   distinct_certificates=len(all_scores),all_scores_retained=True,
                   known=seal['framing']['known'],best=best,first_certificate_seconds=fields.get('first_certificate_seconds'),
                   peak_rss_bytes=max(fields.get('peak_rss_bytes',0),seal['child']['peak_rss_bytes']),nodes=fields.get('nodes'),
                   nodes_per_second=seal.get('nodes_per_second'),max_depth=fields.get('maximum_depth'),
                   root_complete=fields.get('root_complete'),root_seconds=fields.get('root_seconds'),
                   root_fixed=fields.get('root_fixed'),best_search_fixed=fields.get('best_search_fixed'),
                   propagator_operations=fields.get('propagator_operations'),frontier_cap=fields.get('frontier_cap'),
                   beam_pruned=fields.get('beam_pruned'),seconds=fields.get('elapsed_seconds'),
                   cap_seconds=seal['cap_seconds'],r2_verdict=('return' if selected else 'abstain' if comparable else 'none') if partial else None,
                   r2_selected=selected,certificates_at_readability_floor=readable,
                   null_clean=(readable==0) if truth is None else None,
                   pass_rule=bool(best and best['correct']>=(1007 if partial else TOTAL)),
                   equivalence_proof='both independently legal keys re-encrypt all nine to identical ciphertext' if best else None)
    save('GRADE_'+tag,summary)
    return summary


def controls(tables):
    clock('before_83_card_roundtrips',1800)
    summaries = []
    for lang in ('en','fi'):
        tag = lang+'_round'
        answer = read(BULK/'inputs'/(lang+'_answer.json'))
        data = packet(lang,0)
        seal = native(data,tag,300,tables,key=answer['key'],limit=1800)
        summary = grade(tag,data,seal,tables,answer)
        assert summary['pass_rule'], (tag, summary)
        summaries.append(summary)
    return summaries


def rung(tags, fraction, cap, tables):
    seals = {}
    for tag in tags:
        truth = read(BULK/'inputs'/(tag[:2]+'_answer.json'))['plaintext'] if fraction==100 else None
        data = packet(tag,fraction,truth)
        seals[tag] = native(data,tag,cap,tables)
    save(f'SEALED_{fraction}',dict(utc=utc(),tags=list(tags),files=[
        pin(RECEIPTS/('SEAL_'+tag+'.json')) for tag in tags]))
    summaries = {}
    for tag, seal in seals.items():
        answer = None if tag.startswith('null') else read(BULK/'inputs'/(tag[:2]+'_answer.json'))
        data = packet(tag,fraction,answer['plaintext'] if answer else None)
        summaries[tag] = grade(tag,data,seal,tables,answer,partial=fraction<100)
    return summaries


def stages():
    tables = read(RECEIPTS/'FREEZE.json')['corpus_tables']
    if (RECEIPTS/'STAGE0.json').exists():
        assert read(RECEIPTS/'STAGE0.json')['status']=='PASS'
    else:
        replay = verify_replay()
        rounds = controls(tables)
        assert clock('stage0_complete', 1800) < 1800
        checkpoint('STAGE0',status='PASS',replay=replay,roundtrips=rounds)
    clock('before_stage1',reserve=1200+2*12+CLOSE_RESERVE)
    full = rung(('en100','fi100'),100,600,tables)
    languages = [tag[:2] for tag,row in full.items() if row['pass_rule']]
    checkpoint('STAGE1',results=full,qualified_languages=languages)
    if not languages:
        checkpoint('STAGE2',status='SKIPPED_RULE',reason='neither language certified at 100% known')
        checkpoint('STAGE3',status='SKIPPED_RULE',reason='75% bilingual pass required')
        return

    tags = [lang+'75' for lang in languages]+['null75']
    clock('before_stage2',reserve=len(tags)*(2400+12)+CLOSE_RESERVE)
    partial = rung(tags,75,2400,tables)
    checkpoint('STAGE2',results=partial,eligible_languages=languages)
    both = all(partial.get(tag,{}).get('pass_rule') for tag in ('en75','fi75'))
    clean = partial['null75']['null_clean']
    if not both:
        checkpoint('STAGE3',status='SKIPPED_RULE',reason='75% bilingual pass required')
        return
    try:
        clock('before_stage3',reserve=2*(2400+12)+CLOSE_RESERVE)
    except TimeoutError as exc:
        checkpoint('STAGE3',status='SKIPPED_TIME',reason=str(exc))
        lower = {}
    else:
        lower = rung(('en50','fi50'),50,2400,tables)
        checkpoint('STAGE3',results=lower)
    if clean:
        level = 50 if lower and all(row['pass_rule'] for row in lower.values()) else 75
        checkpoint('HANDOFF',lowest_bilingual_passing_known_percent=level,
                   recommend='Freeze an alias-checked fresh 83-card two-English/two-Finnish gate with a matched null, then seal outputs before revealing answers.',
                   cases_needed=4,required_successes=3,correct_minimum=1007,per_case_seconds=2400,
                   long_job_requested=False,eye_authorization=False)


def main():
    setup()
    command = sys.argv[1]
    if command=='init':
        init()
    elif command=='replay':
        replay()
    elif command=='prepare':
        prepare()
    elif command=='stages':
        try:
            stages()
        except Exception as exc:
            save('STOP',dict(utc=utc(),error=type(exc).__name__,detail=str(exc)))
            raise
    else:
        raise ValueError(command)


if __name__ == '__main__':
    main()
