"""Owned fake-job transcript tests, never a live1009 read or engine run.

Empty summaries and miniature null certificates below are schema fixtures,
not search results or gate/null evidence. The key-bearing fixture is freshly
constructed under the physical puzzle law and independently decoded.
"""
from m69r1064_collect1009 import *
import copy
import random
import shutil
import ast

TESTROOT=G/'collector_tests_v3'

def jsonl(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))

def native(task,name,rung=1,hits=None,cap=False):
    hits=[] if hits is None else hits
    summary=dict(summary=True,status='UNKNOWN' if cap else 'KEY' if hits else 'EMPTY',
                 exhaustive=not cap,words=25 if cap else 729,hits=len(hits),
                 seconds=60.0 if cap and rung==1 else 600.0 if cap else 0.012,
                 joint_seconds=0.003,nodes=42,fixture_unknown_field={'kept':True})
    out=''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in [*hits,summary])
    return dict(name=name+f'_r{rung}',attempt_id=name+f'_r{rung}_1064100000',
                input_sha256=input_hash(task,60 if rung==1 else 600),output_sha256=text_sha(out),
                output=out,summary=summary,witnesses=hits,wall_seconds=summary['seconds']+0.01,
                cap_seconds=60 if rung==1 else 600)

def logical(task,name,attempts):
    return dict(name=name,phase=task['phase'],plant=task['plant'],kind=task['kind'],
        index=task['index'],entry=task['entry']['id'],attempts=[r['name'] for r in attempts],
        physical_calls=len(attempts),rung1_cap=not attempts[0]['summary']['exhaustive'],
        cap=not attempts[-1]['summary']['exhaustive'],keys=sum(r['summary']['hits'] for r in attempts),
        seconds=sum(r['summary']['seconds'] for r in attempts),
        wall_seconds=sum(r['wall_seconds'] for r in attempts))

def fixture():
    assert not TESTROOT.exists(),'FRESH_OWNED_TEST_DIRECTORY_REQUIRED'
    TESTROOT.mkdir()
    rng=random.Random(1064100000)
    phrase='this is a synthetic puzzle message for the local collector test '
    pt=[[ABC.index(c) for c in (phrase*4)[i:i+n]] for i,n in enumerate(LENGTHS)]
    naming=list(range(83))
    rng.shuffle(naming)
    word=[rng.randrange(27),rng.randrange(27),0,0]
    ct=encrypt('M61_A4',word,naming,pt,27)
    assert decode('M61_A4',word,naming,ct,27)==pt
    truth=dict(w=word,q=naming,text=pt)
    prefixes=[''.join(ABC[v] for v in b[:n]) for b,n in zip(pt,SHAPE)]
    menu={k:[dict(id=k+':1064100000',prefixes=prefixes,kind=k)] for k in KINDS}
    nulls=[dict(ct=ct,menu=menu,certificate=dict(label='NULL_CERTIFIED',
                  parent_sha256=digest(ct),null_sha256=digest(ct)),schema_fixture_only=True)
           for _ in range(4)]
    base=TESTROOT/'baseline'
    base.mkdir()
    specs=[]
    completions=[]
    for i in range(2):
        data=dict(ct=ct,menu=menu,nulls=nulls,nulls_first=True,synthetic_schema_only=True)
        path=TESTROOT/f'shard_{i}.json'
        write(path,data)
        spec=dict(id=f'fake_{i}',A=27,path=str(path.relative_to(ROOT)),sha256=sha(path),
                  total_calls=15,real=1,D1=1,D2=1,null_calls=12,eye_calls=3)
        specs.append(spec)
        work=base/spec['id']
        expected=tasks(spec,data)
        ph=[]
        ll=[]
        for name,task in expected.items():
            p=native(task,name)
            ph.append(p)
            ll.append(logical(task,name,[p]))
        jsonl(work/'PHYSICAL.jsonl',ph)
        jsonl(work/'COVERAGE.jsonl',ll)
        done=dict(id=spec['id'],complete=True,calls=15,physical_calls=15,keys=0,caps=0,
            rung1_caps=0,classes=dict(collections.Counter(r['phase']+'_'+r['kind'] for r in ll)),
            coverage_sha256=sha(work/'COVERAGE.jsonl'),physical_sha256=sha(work/'PHYSICAL.jsonl'),
            menu_sha256=spec['sha256'],resumed_committed_calls=0)
        write(work/'DONE.json',done)
        completions.append(done)
    bundle=dict(synthetic_only=True,shards=specs,dependencies=[],test_seed=1064100000)
    write(TESTROOT/'FAKE_BUNDLE.json',bundle)
    write(base/'RESULT.json',dict(shards_total=2,shards_done=2,logical_calls_done=30,
        physical_calls_done=30,blocked=[],live_shards={},completed=completions,
        stopped=False,final=True,synthetic_only=True))
    write(TESTROOT/'PLANT_TRUTH.json',truth)
    return bundle,truth

def main():
    clock('collector_tests_before')
    bundle,truth=fixture()
    outcomes=[]
    base=TESTROOT/'baseline'
    z=grade(bundle,base,TESTROOT/'grade_baseline',True)
    assert z['status']=='EYE_EMPTY' and z['done']==30 and z['remaining']==0
    outcomes.append(dict(test='two complete fake shards',passed=True,calls=30))

    missing=TESTROOT/'missing_shard'
    shutil.copytree(base,missing)
    shutil.rmtree(missing/'fake_1')
    (missing/'RESULT.json').unlink()
    z=grade(bundle,missing,TESTROOT/'grade_missing',True)
    assert z['status']=='UNKNOWN_PARTIAL_OR_CAP' and z['missing_shards']==['fake_1'] and z['remaining']==15
    outcomes.append(dict(test='missing shard',passed=True,status=z['status'],uncredited_calls=15))

    duplicate=TESTROOT/'duplicate_call'
    shutil.copytree(base,duplicate)
    path=duplicate/'fake_0/COVERAGE.jsonl'
    with path.open('a') as f:
        f.write(path.read_text().splitlines()[0]+'\n')
    try:
        grade(bundle,duplicate,TESTROOT/'grade_duplicate',True)
        raise RuntimeError('DUPLICATE_NOT_CAUGHT')
    except AssertionError as e:
        assert str(e)=='DUPLICATED_LOGICAL_CALL'
    outcomes.append(dict(test='duplicated logical call',passed=True,refusal='DUPLICATED_LOGICAL_CALL'))

    for mode in ['plant','null_key','decoy_key','cap']:
        source=TESTROOT/mode
        source.mkdir()
        spec=bundle['shards'][0]
        work=source/spec['id']
        work.mkdir()
        expected=tasks(spec,read(ROOT/spec['path']))
        target=next(n for n,t in expected.items() if
                    (t['phase']=='NULL' if mode=='null_key' else t['phase']=='EYE') and
                    t['kind']==('D1' if mode=='decoy_key' else 'real'))
        task=expected[target]
        # Preserve the exact null-first prefix before the key/cap under test.
        prior_ph=[]
        prior_ll=[]
        for n,t in expected.items():
            if n==target:
                break
            p=native(t,n)
            prior_ph.append(p)
            prior_ll.append(logical(t,n,[p]))
        jsonl(work/'PHYSICAL.jsonl',prior_ph)
        jsonl(work/'COVERAGE.jsonl',prior_ll)
        if mode=='cap':
            # The final600second cap is committed and blocked, never EMPTY.
            attempts=[native(task,target,1,cap=True),native(task,target,2,cap=True)]
            row=logical(task,target,attempts)
            jsonl(work/'PHYSICAL.jsonl',prior_ph+attempts)
            jsonl(work/'COVERAGE.jsonl',prior_ll+[row])
            write(work/'BLOCKED.json',dict(rule='Unresolved600secondcap UNKNOWN; no shardabsencecredit',call=row))
            # Reproduce Runner.progress's documented omission of blocked rows.
            write(source/'RESULT.json',dict(shards_total=2,shards_done=0,logical_calls_done=0,
                physical_calls_done=0,blocked=['fake_0'],live_shards={},completed=[],stopped=False,final=True))
        else:
            p=native(task,target,hits=[truth])
            # Match the real early-stop path: the witness is durable in an
            # interrupted transcript and STOP, without a logical completion.
            partial=p['output'].splitlines()[0]+'\n'
            jsonl(work/'INTERRUPTED.jsonl',[dict(name=p['name'],attempt_id=p['attempt_id'],
                input_sha256=p['input_sha256'],cap_seconds=60,partial_output=partial,
                status='STOP_AFTER_VERIFIED_KEY',elapsed_seconds=0.01)])
            write(source/'STOP.json',dict(rule='STOP_ANY_LEGAL_KEY',shard='fake_0',call=p['name'],
                label='EYE_CANDIDATE' if mode=='plant' else 'CONSUMER_LOOSE',witness=truth,
                decoded_text=[''.join(ABC[v] for v in b) for b in truth['text']],solved=False))
        z=grade(bundle,source,TESTROOT/f'grade_{mode}',True)
        if mode=='cap':
            assert z['status']=='UNKNOWN_PARTIAL_OR_CAP' and z['caps']==1
            assert z['groups']['EYE_real']['exhaustive_empty']==0
            assert z['runner_count_difference']['logical']==len(prior_ll)+1
            assert z['runner_count_difference']['physical']==len(prior_ph)+2
            outcomes.append(dict(test='two-rung final cap',passed=True,caps=1,absence_credit=0,
                                 durable_logical_rows_recovered=len(prior_ll)+1,
                                 durable_physical_rows_recovered=len(prior_ph)+2))
        else:
            assert z['status']==('EYE_CANDIDATE' if mode=='plant' else 'CONSUMER_LOOSE')
            assert z['unique_legal_keys']==1 and z['physical_characters']==1027 and z['done']==len(prior_ll)
            outcomes.append(dict(test=mode,passed=True,status=z['status'],keys=1,
                                 reencrypted_characters=1027,uncommitted_call_absence_credit=0))

    # Identity faults preserve every field except measured native timings.
    spec=bundle['shards'][0]
    t=next(iter(tasks(spec,read(ROOT/spec['path'])).values()))
    row=native(t,'canonical')
    raw=parse_raw(row['output'])
    timed=copy.deepcopy(raw)
    timed[-1]['seconds']+=5
    assert canonical_sha256(raw)==canonical_sha256(timed)
    faults=[]
    for field in ['nodes','exhaustive','fixture_unknown_field']:
        changed=copy.deepcopy(raw)
        changed[-1][field]={'changed':True}
        assert canonical_sha256(raw)!=canonical_sha256(changed)
        faults.append(field)
    outcomes.append(dict(test='timing identity and deterministic-field faults',passed=True,
                         ignored=['seconds','joint_seconds'],caught=faults))
    # Compile only the already pinned input_text function from the frozen
    # runner. Its module (and its repairing ledger reader) is never imported.
    tree=ast.parse((ROOT/'scripts/fw1009_longrun.py').read_text())
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='input_text')
    namespace=dict(ALPH={27:ABC},catalog=lambda A:[dict(id='M61_A4',
                   domains=[list(range(A)),list(range(A)),[0],[0]])])
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'pinned_input_text_only','exec'),namespace)
    for cap in [60,600]:
        native_packet=namespace['input_text'](27,t['ct'],t['entry'],cap)
        assert text_sha(native_packet)==input_hash(t,cap)
    outcomes.append(dict(test='frozen native packet compiler identity',passed=True,
                         caps=[60,600],native_engine_launches=0))

    dup_ph=TESTROOT/'duplicate_physical'
    shutil.copytree(base,dup_ph)
    path=dup_ph/'fake_0/PHYSICAL.jsonl'
    with path.open('a') as f:
        f.write(path.read_text().splitlines()[0]+'\n')
    try:
        grade(bundle,dup_ph,TESTROOT/'grade_dup_physical',True)
        raise RuntimeError('DUPLICATE_PHYSICAL_NOT_CAUGHT')
    except AssertionError as e:
        assert str(e)=='DUPLICATED_PHYSICAL_CALL'
    outcomes.append(dict(test='duplicated physical call',passed=True,
                         refusal='DUPLICATED_PHYSICAL_CALL'))

    gap=TESTROOT/'coverage_gap'
    shutil.copytree(base,gap)
    path=gap/'fake_0/COVERAGE.jsonl'
    rows,_=ledger(path)
    jsonl(path,rows[1:])
    try:
        grade(bundle,gap,TESTROOT/'grade_gap',True)
        raise RuntimeError('GAP_NOT_CAUGHT')
    except AssertionError as e:
        assert str(e)=='NONCONTIGUOUS_LOGICAL_COVERAGE'
    outcomes.append(dict(test='missing null-first logical prefix',passed=True,
                         refusal='NONCONTIGUOUS_LOGICAL_COVERAGE'))
    receipt=dict(status='READY',job=JOB,protected_job_outputs_read=False,engines_launched=0,
        fake_control_seed=1064100000,tests=outcomes,tests_passed=len(outcomes),
        planned_production_calls=2079771,production_shards=42,
        production_contract_sha256=sha(DRAFT),production_bundle_sha256=sha(BUNDLE),
        pins_sha256=sha(R/'COLLECT1009_PINS1064.json'),
        collector_sha256=sha(ROOT/'scripts/m69r1064_collect1009.py'),
        tests_script_sha256=sha(ROOT/'scripts/m69r1064_collecttests.py'),
        canonicalizer_sha256=sha(ROOT/'scripts/lj1050_canonical.py'),
        physical_codec_sha256=sha(ROOT/'scripts/fw1009_physical.py'),
        limitations='Fake empty summaries and null labels are schema fixtures, not native search/gate evidence. Fresh key fixtures prove physical replay only. Live job outputs remain unopened.',
        future_command=f'{sys.executable} -B scripts/m69r1064_collect1009.py --source <terminal-job-generated-directory> --output results/m69run_1064_20261105/generated/collected1009',
        terminal_guard='Exact named job finished/failed/expired/stopped scheduler status required before any source path is opened.',
        no_source_writes=True,no_search_or_retry=True)
    write(R/'COLLECT1009_READY.json',receipt)
    clock('collector_tests_checkpoint',status='READY',tests=len(outcomes))

if __name__=='__main__':
    main()
