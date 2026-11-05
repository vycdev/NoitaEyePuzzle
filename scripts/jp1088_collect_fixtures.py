"""Synthetic-only terminal collector tests, independent of M69 execution."""
from jp1088_common import *
import jp1088_collect as C
import shutil
def fixture(name,partial=False,key=False):
    base=G/'collector_fixtures'/name;base.mkdir(parents=True,exist_ok=True)
    plan=dict(ids=C.IDS,domain=[0,64],split=32,state=dict(fixture=True),machines={},retained={})
    write(base/'STATE.json',plan['state']);machines={};hits=[]
    for mi,id in enumerate(C.IDS):
        eye=[[mi,mi+1,mi+2]];packets=[]
        for n in range(4):
            ct=[[mi,n,7]];seed=1088000000+mi*4+n
            rr=[[8*n,8*n+4]] if n<3 else [[60,64],[0,4]]
            packets.append(dict(seed=seed,ciphertext=ct,ranges=rr,input_sha256=digest(ct),
                                independent=dict(label='NULL_CERTIFIED')))
        inp=dict(proposal=dict(id=id,j=mi,W=4),eye=eye,parent_sha256=digest(eye),nulls=packets)
        ip=base/id/'INPUTS.json';write(ip,inp)
        plan['machines'][id]=dict(proposal=inp['proposal'],input_sha256=sha(ip),
                                  nulls=[dict(seed=p['seed'],ranges=p['ranges']) for p in packets])
        nullrows=[];nulls=[]
        for n,pkt in enumerate(packets):
            kind=f'null{n}'
            for lo,hi in pkt['ranges']:
                z=dict(begin=lo,end=hi,requested_end=hi,seed_count=hi-lo,hits=[],seconds=.001,
                       depth_histogram={'1':hi-lo},complete=True,input_sha256=pkt['input_sha256'],
                       machine=id,kind=kind,utc='2026-11-05T00:00:00+00:00')
                p=base/id/kind/f'chunk_{lo:010d}.json';write(p,z);nullrows.append(pin(p))
            nulls.append(dict(seed=pkt['seed'],covered=pkt['ranges'],requested=pkt['ranges'],
                              complete=True,seeds=sum(b-a for a,b in pkt['ranges']),keys=0))
        write(base/id/'NULL_SEAL.json',dict(before_eye=True,input=pin(ip),nulls=nulls,chunks=nullrows))
        eye_cov=[]
        for part in range(2):
            lo=32*part;end=lo+(12 if partial else 32);kind=f'eye{part}'
            for a,b in [(lo,lo+4),(lo+4,end)]:
                kk=[a] if key and mi==0 and part==0 and a==4 else []
                z=dict(begin=a,end=b,requested_end=b,seed_count=b-a,hits=kk,seconds=.001,
                       depth_histogram={'2':b-a},complete=True,input_sha256=digest(eye),
                       machine=id,kind=kind,utc='2026-11-05T00:01:00+00:00')
                p=base/id/kind/f'chunk_{a:010d}.json';write(p,z)
                hits.extend(dict(id=id,kind=kind,key=k) for k in kk)
            eye_cov.append([lo,end])
        plan['retained'][f'{id}/eye0/chunk_0000000000.json']=sha(base/id/'eye0/chunk_0000000000.json')
        count=sum(b-a for a,b in eye_cov)
        machines[id]=dict(nulls=nulls,eye_coverage=eye_cov,eye_seeds=count,eye_complete=count==64)
    write(base/'RESULT.json',dict(status='CHECKPOINTED_STOP' if partial else 'KEY_SEALED' if key else 'EYE_EMPTY',
          machines=machines,keys=hits,scope_end=64,remaining_eye_seeds=sum(64-v['eye_seeds'] for v in machines.values())))
    return base,plan
def main():
    clock('stage1_before');write(R/'COLLECT_PLAN1088.json',C.make_plan());rows=[]
    for name in ['complete','partial_two_half','gap','overlap','missing_seal','key_in_chunk',
                 'nonterminal','bad_result','retained_changed','null_order','key_sealed']:
        base,plan=fixture(name,partial=name=='partial_two_half',key=name in ['key_in_chunk','key_sealed'])
        if name in ('gap','overlap'):
            p=base/C.IDS[0]/'eye1/chunk_0000000036.json';z=read(p);p.unlink()
            z['begin']+=1 if name=='gap' else -1;z['seed_count']=z['end']-z['begin'];z['depth_histogram']={'2':z['seed_count']}
            write(p.with_name(f'chunk_{z["begin"]:010d}.json'),z)
        if name=='missing_seal':(base/C.IDS[0]/'NULL_SEAL.json').unlink()
        if name=='bad_result':
            z=read(base/'RESULT.json');z['remaining_eye_seeds']=1;write(base/'RESULT.json',z)
        if name=='retained_changed':
            p=base/C.IDS[0]/'eye0/chunk_0000000000.json';z=read(p);z['seconds']=.002;write(p,z)
        if name=='null_order':
            p=base/C.IDS[0]/'null0/chunk_0000000000.json';z=read(p);z['utc']='2026-11-05T01:00:00+00:00';write(p,z)
        if name=='key_sealed':
            id=C.IDS[0];p=base/id/'eye0/chunk_0000000004.json';z=read(p)
            write(base/f'KEY_SEAL_{id}_eye0.json',dict(before_decoding=True,machine=id,kind='eye0',chunk=pin(p),keys=z['hits'],input_sha256=z['input_sha256']))
        terminal='long job: m69_queue_1082 running, accepted 11-05 22:11Z' if name=='nonterminal' else 'long job: m69_queue_1082 expired, cap 44.0 h'
        should_pass=name in ('complete','partial_two_half','key_in_chunk','key_sealed')
        out=G/'collector_outputs'/name/'COLLECTED.json'
        before={str(p.relative_to(base)):sha(p) for p in base.rglob('*') if p.is_file()}
        try:
            result=C.collect(base,plan,terminal,out)
            assert should_pass, ('MISSED_FAULT',name)
            assert result['verdict']==('KEY' if name.startswith('key_') else 'EYE_PARTIAL' if name=='partial_two_half' else 'EYE_EMPTY')
            if name=='partial_two_half':
                assert result['remaining_eye_seeds']==120
                assert all(m['remainder']==[[12,32],[44,64]] for m in result['machines'].values())
            if name=='key_in_chunk':assert sum(x['recovered'] for x in result['key_seals'])==1
            rows.append(dict(name=name,status='PASS',grade=result['verdict'],remaining=result['remaining_eye_seeds']))
        except (AssertionError,ValueError) as e:
            if should_pass:raise
            rows.append(dict(name=name,status='PASS_CAUGHT',error=str(e)))
        after={str(p.relative_to(base)):sha(p) for p in base.rglob('*') if p.is_file()}
        assert after==before, 'COLLECTOR_MODIFIED_SOURCE'
    class NoAccess:
        def __fspath__(self):raise AssertionError('ACCESSED_BEFORE_TERMINAL_CHECK')
    try:C.collect(NoAccess(),{},'long job: m69_queue_1082 running',G/'unused.json')
    except ValueError as e:assert str(e)=='REFUSE_NONTERMINAL_OR_WRONG_JOB'
    else:raise AssertionError('NONTERMINAL_NOT_REFUSED')
    write(R/'COLLECT_FIXTURES1088.json',dict(passed=True,rows=rows,nonterminal_preaccess_refusal=True,
          source_unchanged=True,live_tree_never_read=True))
    write(R/'COLLECT1088_READY.json',dict(status='READY_TERMINAL_ONLY_NOT_RUN_ON_LIVE_TREE',
          files=[pin(ROOT/'scripts/jp1088_collect.py'),pin(ROOT/'scripts/jp1088_common.py'),
                 pin(R/'COLLECT_PLAN1088.json'),pin(R/'COLLECT_FIXTURES1088.json')],
          command=[PY,'-B','scripts/jp1088_collect.py','--base','<terminal-job-repository>/results/m69_queue_1082/generated',
                   '--output','generated/jp1088/terminal_collection/COLLECTED.json'],
          guard='Only runner status finished/failed/expired for exact m69_queue_1082, checked before source access. No job collector/driver import. Never run while live.',
          key_recovery='Missing seal reconstructed in owned output from a saved key chunk; source remains read-only.',
          fixture_cases=len(rows),live_tree_access=False))
    clock('stage1_checkpoint',fixtures=len(rows),passed=True,collector='COLLECT1088_READY')
if __name__=='__main__':main()
