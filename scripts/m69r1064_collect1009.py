"""Read-only, terminal-only collector and independent grader for Noita job1009.

Never imports its runner (whose ledger reader repairs files). No engine is
launched. The 1050 timing canonicalizer and separate physical-card codec are
reused. Production entry requires terminal scheduler status before *any* job
path is opened. Step1064 invokes only readiness and owned fake directories.
"""
from m69r1064_audit import *
import argparse
import collections
import math
import re
from lj1050_canonical import parse_raw, canonical_sha256, split
from fw1009_physical import encrypt, decode

FROZEN = ROOT/'results/finnish_wordstart_1009_20261104'
DRAFT = FROZEN/'REQUEST_DRAFT_1009.json'
BUNDLE = FROZEN/'generated/LONGJOB_BUNDLE1009.json'
JOB = 'finnish_r1_a27_1009'
ABC = 'abcdefghijklmnopqrstuvwxyz '
LENGTHS = [98,102,117,101,136,123,118,119,113]
SHAPE = [30,30,30,6,11,6,25,25,25]
KINDS = ('real','D1','D2')

def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def ledger(path):
    """Read only complete JSON lines. A truncated terminal tail earns no credit."""
    if not path.exists():
        return [], False
    rows = []
    with path.open() as f:
        for line in f:
            try:
                objects = parse_raw(line)
            except (ValueError, UnicodeError):
                assert not f.read(), 'CORRUPT_COMMITTED_LEDGER'
                return rows, True
            assert len(objects)==1
            rows.append(objects[0])
    return rows, False

def tasks(spec, data):
    expected = {}
    for phase, plant, menu, ct in [
        *[('NULL',i,n['menu'],n['ct']) for i,n in enumerate(data['nulls'])],
        ('EYE',0,data['menu'],data['ct'])]:
        assert list(map(len,ct)) == LENGTHS
        for kind in KINDS:
            for index, entry in enumerate(menu[kind]):
                assert list(map(len,entry['prefixes'])) == SHAPE
                name = f'{spec["id"]}_{phase}_p{plant}_{kind}_{index:06d}'
                expected[name] = dict(phase=phase,plant=plant,kind=kind,index=index,
                                      entry=entry,ct=ct,A=spec['A'])
    assert len(expected)==spec['total_calls'], 'FROZEN_TASK_COUNT'
    return expected

def input_hash(task, cap):
    """Independent construction of the frozen exact nine-body native packet."""
    A = task['A']
    assert A == 27 and cap in [60,600]
    values = [83,A,9,A,cap,1000,0,0,-1]
    for domain in [list(range(A)),list(range(A)),[0],[0]]:
        values.extend([len(domain),*domain])
    values.extend([-1]*83)
    for body, prefix in zip(task['ct'],task['entry']['prefixes']):
        letters = [ABC.index(c) for c in prefix]
        values.extend([len(body),len(letters),*body,*letters])
    return text_sha(' '.join(map(str,values))+'\n')

def witness(task, h):
    assert len(h['w'])==4 and all(type(v) is int for v in h['w'])
    assert 0<=h['w'][0]<27 and 0<=h['w'][1]<27 and h['w'][2:]==[0,0]
    assert sorted(h['q'])==list(range(83))
    assert list(map(len,h['text']))==LENGTHS
    assert all(type(v) is int and 0<=v<27 for b in h['text'] for v in b)
    assert all(b[:len(p)]==[ABC.index(c) for c in p]
               for b,p in zip(h['text'],task['entry']['prefixes']))
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],27)==task['ct']
    assert decode('M61_A4',h['w'],h['q'],task['ct'],27)==h['text']
    return dict(phase=task['phase'],kind=task['kind'],entry=task['entry']['id'],
                w=h['w'],q=h['q'],text=[''.join(ABC[v] for v in b) for b in h['text']],
                physical_characters=1027,reencrypts_all_nine=True,
                readable='REQUIRES_TEXT_REVIEW',solved=False)

def physical(task, row):
    cap=row['cap_seconds']
    assert row['input_sha256']==input_hash(task,cap), 'INPUT_BINDING'
    assert text_sha(row['output'])==row['output_sha256'], 'OUTPUT_HASH'
    raw=parse_raw(row['output'])
    assert raw and raw[-1].get('summary')
    summary=raw[-1]
    assert summary==row['summary'] and raw[:-1]==row['witnesses']
    assert not any(h.get('summary') for h in raw[:-1])
    assert summary['hits']==len(raw)-1 and 0<=summary['hits']<=1000
    assert type(summary['exhaustive']) is bool
    assert 0<=summary['words']<=729
    if summary['exhaustive']:
        assert summary['words']==729
        if not summary['hits']:
            assert summary['status']=='EMPTY'
    elif not summary['hits']:
        assert summary['status']=='UNKNOWN'
    assert math.isfinite(row['wall_seconds']) and row['wall_seconds']>=0
    canonical_sha256(raw)  # Retains all unknown fields, flags and counters.
    for h in raw[:-1]:
        witness(task,h)
    return raw

def grade(bundle, source, output, synthetic=False):
    """No writes beneath source. Memory bounded to one frozen shard's ledgers."""
    assert bool(bundle.get('synthetic_only'))==synthetic
    source,output=Path(source),Path(output)
    assert output.is_relative_to(G) and not output.is_relative_to(source)
    assert not output.exists(), 'COLLECTOR_OUTPUT_NO_RETRY'
    output.mkdir(parents=True)
    expected_ids={s['id'] for s in bundle['shards']}
    assert len(expected_ids)==len(bundle['shards'])
    manifest=[]
    candidates={}
    groups=collections.defaultdict(collections.Counter)
    shard_rows=[]
    missing=[]
    interrupted_total=0
    physical_total=0
    complete_total=0
    incomplete_physical=0
    tail_total=0
    stop_path=source/'STOP.json'
    stop=read(stop_path) if stop_path.exists() else None
    stop_checked=False
    timings_path=output/'REMOVED_TIMINGS.jsonl'

    def remember(path):
        if path.exists():
            manifest.append(dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path)))

    def add_candidate(task,h,location):
        row=witness(task,h)
        identity=digest([task['ct'],h['w'],h['q']])
        if identity not in candidates:
            candidates[identity]=dict(row,sources=[])
        candidates[identity]['sources'].append(location)

    with timings_path.open('w') as timings:
        for spec in bundle['shards']:
            assert spec['A']==27
            payload=ROOT/spec['path']
            assert sha(payload)==spec['sha256'], 'FROZEN_SHARD_HASH'
            data=read(payload)
            expected=tasks(spec,data)
            work=source/spec['id']
            if not work.is_dir():
                missing.append(spec['id'])
                shard_rows.append(dict(id=spec['id'],status='MISSING_SHARD',planned=len(expected),done=0))
                continue
            ph,ptail=ledger(work/'PHYSICAL.jsonl')
            logical,ltail=ledger(work/'COVERAGE.jsonl')
            interruptions,itail=ledger(work/'INTERRUPTED.jsonl')
            tail_total+=ptail+ltail+itail
            physical_by={x['name']:x for x in ph}
            assert len(physical_by)==len(ph), 'DUPLICATED_PHYSICAL_CALL'
            logical_by={x['name']:x for x in logical}
            assert len(logical_by)==len(logical), 'DUPLICATED_LOGICAL_CALL'
            expected_order=list(expected)
            assert list(logical_by)==expected_order[:len(logical)], 'NONCONTIGUOUS_LOGICAL_COVERAGE'
            attempt_ids={x['attempt_id'] for x in ph+interruptions}
            assert len(attempt_ids)==len(ph)+len(interruptions), 'DUPLICATED_ATTEMPT'
            for n in data['nulls']:
                assert n['certificate']['label']=='NULL_CERTIFIED'
                assert n['certificate']['parent_sha256']==digest(data['ct'])
                assert n['certificate']['null_sha256']==digest(n['ct'])
            for row in ph:
                stem,rung=row['name'].rsplit('_r',1)
                assert stem in expected and rung in ['1','2'], 'UNKNOWN_PHYSICAL_CALL'
                assert row['cap_seconds']==(60 if rung=='1' else 600)
                raw=physical(expected[stem],row)
                if rung=='2':
                    assert stem+'_r1' in physical_by, 'RUNG2_WITHOUT_RUNG1'
                    previous=physical_by[stem+'_r1']['summary']
                    assert previous['status']=='UNKNOWN' and not previous['exhaustive'] and not previous['hits'], 'ILLEGAL_RUNG2'
                for h in row['witnesses']:
                    add_candidate(expected[stem],h,row['name'])
                timings.write(json.dumps(dict(call=row['name'],removed=split(raw)[1]),
                                         separators=(',',':'))+'\n')
            used=set()
            for name,row in logical_by.items():
                assert name in expected, 'UNKNOWN_LOGICAL_CALL'
                task=expected[name]
                for key in ['phase','plant','kind','index']:
                    assert row[key]==task[key], 'LOGICAL_BINDING'
                assert row['entry']==task['entry']['id']
                names=row['attempts']
                assert names in [[name+'_r1'],[name+'_r1',name+'_r2']], 'RUNG_ORDER'
                attempts=[physical_by[n] for n in names]
                assert not used.intersection(names), 'REUSED_PHYSICAL_CALL'
                used.update(names)
                first,last=attempts[0]['summary'],attempts[-1]['summary']
                if len(attempts)==2:
                    assert first['status']=='UNKNOWN' and not first['exhaustive'] and not first['hits'], 'ILLEGAL_RUNG2'
                elif not first['exhaustive']:
                    assert first['hits'], 'UNRESOLVED_RUNG1_NOT_LOGICAL'
                assert row['physical_calls']==len(attempts)
                assert row['rung1_cap']==(not first['exhaustive'])
                assert row['cap']==(not last['exhaustive'])
                assert row['keys']==sum(a['summary']['hits'] for a in attempts)
                assert row['seconds']==sum(a['summary']['seconds'] for a in attempts)
                assert row['wall_seconds']==sum(a['wall_seconds'] for a in attempts)
                g=groups[task['phase']+'_'+task['kind']]
                g.update(calls=1,keys=row['keys'],caps=int(row['cap']),
                    exhaustive_empty=int(last['exhaustive'] and last['status']=='EMPTY' and not row['keys']))
                g['native_seconds']+=row['seconds']
            # Completed physical rows without logical commits are retained, never
            # promoted to a completed logical call or silently retried.
            incomplete_physical+=len(set(physical_by)-used)
            if set(physical_by)-used:
                assert len(logical)<len(expected_order), 'EXTRA_PHYSICAL_AFTER_COMPLETE'
                assert all(n.rsplit('_r',1)[0]==expected_order[len(logical)]
                           for n in set(physical_by)-used), 'NONCONTIGUOUS_UNCOMMITTED_PHYSICAL'
            active_path=work/'ACTIVE.json'
            active=read(active_path) if active_path.exists() else None
            if active and active['attempt_id'] not in attempt_ids:
                stem,rung=active['name'].rsplit('_r',1)
                assert rung in ['1','2'] and active['cap_seconds']==(60 if rung=='1' else 600)
                assert stem in expected and active['input_sha256']==input_hash(expected[stem],active['cap_seconds'])
                interrupted_total+=1
            for row in interruptions:
                stem,rung=row['name'].rsplit('_r',1)
                assert stem in expected and rung in ['1','2']
                assert row['cap_seconds']==(60 if rung=='1' else 600)
                assert row['input_sha256']==input_hash(expected[stem],row['cap_seconds'])
                raw=row.get('partial_output','')
                for line in raw.splitlines(keepends=True):
                    try:
                        objects=parse_raw(line)
                    except ValueError:
                        assert not line.endswith('\n'), 'CORRUPT_PARTIAL_TRANSCRIPT'
                        continue
                    for h in objects:
                        if not h.get('summary'):
                            add_candidate(expected[stem],h,'interrupted:'+row['attempt_id'])
                interrupted_total+=1
            done_path=work/'DONE.json'
            done=read(done_path) if done_path.exists() else None
            blocked_path=work/'BLOCKED.json'
            blocked=read(blocked_path) if blocked_path.exists() else None
            if done:
                assert done['id']==spec['id'] and done['complete'] is True
                assert len(logical)==len(expected) and set(logical_by)==set(expected), 'FALSE_SHARD_COMPLETION'
                assert done['calls']==len(logical) and done['physical_calls']==len(ph)
                assert done['keys']==sum(r['keys'] for r in logical)
                assert done['caps']==sum(r['cap'] for r in logical)
                assert done['rung1_caps']==sum(r['rung1_cap'] for r in logical)
                assert done['classes']==dict(collections.Counter(r['phase']+'_'+r['kind'] for r in logical))
                assert done['menu_sha256']==spec['sha256']
                assert done['coverage_sha256']==sha(work/'COVERAGE.jsonl')
                assert done['physical_sha256']==sha(work/'PHYSICAL.jsonl')
                complete_total+=1
            if blocked:
                assert blocked['call']['name'] in logical_by
                assert logical_by[blocked['call']['name']]==blocked['call'] and blocked['call']['cap']
            if stop and stop['shard']==spec['id']:
                call=stop['call']
                n=call['name'] if isinstance(call,dict) else call
                stem=n.rsplit('_r',1)[0] if re.search(r'_r[12]$',n) else n
                assert stem in expected
                add_candidate(expected[stem],stop['witness'],'STOP.json')
                assert stop['rule']=='STOP_ANY_LEGAL_KEY'
                assert stop['label']==('EYE_CANDIDATE' if expected[stem]['phase']=='EYE' and expected[stem]['kind']=='real' else 'CONSUMER_LOOSE')
                if 'decoded_text' in stop:
                    assert stop['decoded_text']==[''.join(ABC[v] for v in b) for b in stop['witness']['text']]
                assert stop.get('solved') is False
                stop_checked=True
            physical_total+=len(ph)
            shard_rows.append(dict(id=spec['id'],status='COMPLETE' if done else 'BLOCKED_CAP' if blocked else 'PARTIAL',
                                   planned=len(expected),done=len(logical),physical=len(ph)))
            for filename in ['PHYSICAL.jsonl','COVERAGE.jsonl','INTERRUPTED.jsonl',
                             'ACTIVE.json','ACTIVE.in','DONE.json','BLOCKED.json']:
                remember(work/filename)
    if stop:
        assert stop_checked, 'STOP_SHARD_MISSING'
    planned=sum(s['total_calls'] for s in bundle['shards'])
    done_calls=sum(g['calls'] for g in groups.values())
    caps=sum(g['caps'] for g in groups.values())
    result_path=source/'RESULT.json'
    result=read(result_path) if result_path.exists() else None
    result_count_difference=None
    if result:
        assert result['shards_total']==len(bundle['shards'])
        assert result['shards_done']==complete_total
        # A blocked shard is dropped from Runner.slots, so production RESULT
        # can undercount its durable physical/logical rows. Never discard them.
        visible_logical=sum(s['done'] for s in shard_rows if s['status']!='BLOCKED_CAP')
        visible_physical=sum(s.get('physical',0) for s in shard_rows if s['status']!='BLOCKED_CAP')
        assert result['logical_calls_done']==visible_logical, 'RESULT_LOGICAL_COUNT'
        assert result['physical_calls_done']==visible_physical, 'RESULT_PHYSICAL_COUNT'
        result_count_difference=dict(logical=done_calls-visible_logical,
                                     physical=physical_total-visible_physical,
                                     reason='Runner progress omits dropped blocked shards; durable ledgers are authoritative.')
        completed=result.get('completed',[])
        assert {d['id'] for d in completed}=={s['id'] for s in shard_rows if s['status']=='COMPLETE'}
        for d in completed:
            assert d==read(source/d['id']/'DONE.json')
        assert set(result['blocked'])=={s['id'] for s in shard_rows if s['status']=='BLOCKED_CAP'}
    for filename in ['RESULT.json','PROGRESS.json','STOP.json']:
        remember(source/filename)
    negative_keys=[c for c in candidates.values() if c['phase']=='NULL' or c['kind']!='real']
    real_keys=[c for c in candidates.values() if c['phase']=='EYE' and c['kind']=='real']
    all_empty=(done_calls==planned and not caps and not candidates and not missing and not tail_total)
    status=('CONSUMER_LOOSE' if negative_keys else 'EYE_CANDIDATE' if real_keys else
            'EYE_EMPTY' if all_empty else 'UNKNOWN_PARTIAL_OR_CAP')
    write(output/'CANDIDATES.json',list(candidates.values()))
    write(output/'SOURCE_MANIFEST.json',manifest)
    receipt=dict(status=status,synthetic_only=synthetic,planned=planned,done=done_calls,
        remaining=planned-done_calls,shards=shard_rows,missing_shards=missing,
        completed_shards=complete_total,physical_calls=physical_total,
        interrupted_attempts=interrupted_total,uncommitted_physical_calls=incomplete_physical,
        truncated_ledger_tails=tail_total,caps=caps,unique_legal_keys=len(candidates),
        real_keys=len(real_keys),negative_control_keys=len(negative_keys),
        physical_characters=1027*len(candidates),groups={k:dict(v) for k,v in groups.items()},
        candidates_sha256=sha(output/'CANDIDATES.json'),source_manifest_sha256=sha(output/'SOURCE_MANIFEST.json'),
        removed_timings_sha256=sha(timings_path),production_result_present=result is not None,
        runner_count_difference=result_count_difference,
        readable='TEXT_REVIEW_REQUIRED' if candidates else 'NO_EMITTED_TEXT',
        solved=False,family_exclusion=False,
        rule='Only exhaustive EMPTY completed logical calls earn absence credit. Missing shards, caps, interrupted/uncommitted calls and truncated tails remain UNKNOWN. Any negative-control key is CONSUMER_LOOSE; any actual real key requires Tier2 review. No search or retries occur.')
    write(output/'COLLECTED1009.json',receipt)
    return receipt

def readiness(record_task_clock=True):
    if record_task_clock:
        clock('collector_pins_before')
    draft=read(DRAFT)
    assert draft['name']==JOB and draft['validation_passed'] and draft['workers']==2
    assert sha(BUNDLE)==draft['bundle_sha256']
    bundle=read(BUNDLE)
    assert not bundle['synthetic_only'] and len(bundle['shards'])==42
    assert sum(s['real'] for s in bundle['shards'])==draft['real']==822367
    assert sum(s['D1'] for s in bundle['shards'])==draft['D1']==822367
    assert sum(s['D2'] for s in bundle['shards'])==draft['D2']==82237
    assert sum(s['total_calls'] for s in bundle['shards'])==draft['total_calls']==2079771
    assert sum(s['null_calls'] for s in bundle['shards'])==draft['null_calls']==352800
    assert sum(s['eye_calls'] for s in bundle['shards'])==draft['eye_calls']==1726971
    rows=[]
    for x in [*bundle['dependencies'],*bundle['shards']]:
        p=ROOT/x['path']
        actual=sha(p)
        assert actual==x['sha256'], ('COLLECTOR_PIN',x['path'])
        if 'bytes' in x:
            assert p.stat().st_size==x['bytes']
        rows.append(dict(path=x['path'],sha256=actual,bytes=p.stat().st_size))
    for path,expected in [
        (FROZEN/'INPUTS1009.json',draft['frozen_input_pins_sha256']),
        (ROOT/'results/finnish_natural_1004_20261104/MENU1004.json',draft['frozen_menu_metadata_sha256']),
        (ROOT/'results/finnish_natural_1004_20261104/GATE1004.json',bundle['gate_sha256']),
        (ROOT/'results/finnish_natural_1004_20261104/CAPS1004.json',bundle['cap_rule_sha256'])]:
        assert sha(path)==expected
        rows.append(dict(path=str(path.relative_to(ROOT)),sha256=expected,bytes=path.stat().st_size))
    write(R/'COLLECT1009_PINS1064.json',dict(status='PASS',draft_sha256=sha(DRAFT),
        bundle_sha256=sha(BUNDLE),files=rows,shards=42,planned_calls=2079771,
        protected_job_outputs_read=False,engines_launched=0))
    if record_task_clock:
        clock('collector_pins_checkpoint',status='PASS',checks=len(rows))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--readiness',action='store_true')
    p.add_argument('--source')
    p.add_argument('--output')
    args=p.parse_args()
    if args.readiness:
        assert not args.source
        readiness()
        return
    assert args.source and args.output
    # Scheduler read is the sole live operation. No Path.resolve/stat/open of
    # source precedes the exact terminal observation.
    observation=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True)
    assert re.search(r'long job: '+JOB+r' (finished|failed|expired|stopped),',observation), 'RUNNING_JOB_REFUSED_WITHOUT_OUTPUT_READ'
    readiness(record_task_clock=False)
    receipt=grade(read(BUNDLE),Path(args.source),Path(args.output),False)
    write(Path(args.output)/'TERMINAL_OBSERVATION.json',dict(utc=utc().isoformat(),status=observation))
    print(json.dumps(receipt),flush=True)

if __name__=='__main__':
    main()
