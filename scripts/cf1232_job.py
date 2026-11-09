"""Read-only collection of the frozen crib-menu puzzle job; never submits work."""
from cf1232_common import *
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-cribmenu_job_1220')
OUT=JOB/'results/cribmenu_job_1220/generated'
ALIGN=[54,57,60,50,52,54,56,58,60]
def summary(rows):
    prefix=0;real=decoy=0;pairs={}
    for v in rows.values():
        if v['kind'] in ('real','decoy'):pairs.setdefault(v['index'],{})[v['kind']]=v['status']
    while prefix in pairs and len(pairs[prefix])==2 and all(v in ('SAT','UNSAT')for v in pairs[prefix].values()):
        real+=pairs[prefix]['real']=='SAT';decoy+=pairs[prefix]['decoy']=='SAT';prefix+=1
    counts={kind:dict(collections.Counter(v['status'] for v in rows.values()if v['kind']==kind)) for kind in ('real','decoy','parent')}
    return dict(completed=len(rows),by_kind=counts,complete_equal_prefix=prefix,prefix_real_SAT=real,prefix_decoy_SAT=decoy,MENU_EXCESS='MENU_EXCESS'if real>=decoy+4 else'NO_MENU_EXCESS'if prefix else'UNRESOLVED',caps_are_UNKNOWN=True)
def replay(o):
    cfg=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model'];key=o['key'];tau=o['tau'];sig=o['sigma'];pt=o['plaintext']
    assert sorted(sig)==list(range(83)) and len(tau)==27 and all(0<=x<6 for x in tau)
    assert list(map(len,pt))==L
    for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert key[k]in cfg[v]
    assert len(key['offsets'])==9 and all(x in vv for x,vv in zip(key['offsets'],cfg['body_offsets']))
    out=[]
    for b,row in enumerate(pt):
        rr=[]
        for t,a in enumerate(row):
            assert 0<=a<27
            base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
            h=(base+(tau[row[t-1]]if t else 0))%key['period']+key['period']*key['rank']
            x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83
            shifted=(x+7*h+5)%83;target=(shifted.bit_count()%(1+h%6),shifted)
            rank=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<target for y in range(83))
            if t>=49 and b:
                exp=2*b+1
                while math.gcd(exp,82)!=1:exp+=1
                rank=(pow((rank+3*b)%83,exp,83)+b*b)%83
            rr.append(sig[rank])
        out.append(rr)
    return out
def precheck():
    clock('stage4_collection_precheck')
    tests=[]
    for n,real,decoy,cap,expect in [(4,'SAT','UNSAT',None,'MENU_EXCESS'),(3,'SAT','UNSAT',None,'NO_MENU_EXCESS'),(4,'SAT','UNSAT',2,'NO_MENU_EXCESS')]:
        rows={f'{k}{i}':dict(kind=k,index=i,status=real if k=='real'else'CAPPED'if i==cap else decoy) for i in range(n)for k in ('real','decoy')}
        got=summary(rows);assert got['MENU_EXCESS']==expect;tests.append(got)
    from cf1232_readability import prepare
    prepare()
    dump('JOBCOLLECT_PRECHECK1232',dict(utc=utc(),prefix_checks=tests,Eye_job_outputs_read=0,gate_credit=False))
    freeze=read(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json')
    dump('JOBCOLLECT_FREEZE1232',dict(utc=utc(),original_job_freeze=pin(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json'),original_gate=pin(ROOT/'results/cribjob2_1220_20261109/PILOT1220.json'),collector=pin(Path(__file__)),replay='Independent literal AF/Prouhet rank count, scalar body chart and legal parameter audit, all1027cells',readability=pin(R/'READABILITY1232.json'),job_root=str(JOB),rules='Only after runner reports ended. Verify every SAT output hash, legal key, full independent ciphertext re-encryption and unchanged A27v3; compare complete equal real/decoy prefixes only, any cap/unrun blocks prefix; count parent controls separately. No solver rerun, job intervention or submission.',required_job_calls=freeze['total_calls'],precheck=pin(R/'JOBCOLLECT_PRECHECK1232.json')))
    checkpoint('stage4 push collection protocol and unchanged A27v3 before job results')
def collect():
    clock('stage4_job_collection');status=job_status('stage4_collect');assert ' running,' not in status,'JOB_STILL_RUNNING'
    pushed('JOBCOLLECT_FREEZE1232');checkpoint_data=read(OUT/'CHECKPOINT.json');rows=checkpoint_data['rows'];result=read(OUT/'RESULT.json');ss=summary(rows)
    assert result['completed']==ss['completed'] and result['complete_equal_prefix']==ss['complete_equal_prefix']
    assert result['MENU_EXCESS']==ss['MENU_EXCESS']
    sats=[];eye=None;parents=None
    for id,r in rows.items():
        if r['status']!='SAT':continue
        p=JOB/r['output']['path'];raw=p.read_bytes();assert sha(raw)==r['output']['sha256'] and len(raw)==r['output']['bytes'];o=json.loads(raw)
        if r['kind']in('real','decoy'):
            if eye is None:
                ep=read(R/'PINS1232.json')['Eye_metadata_only'];p=Path(ep['path']);raw=p.read_bytes();assert sha(raw)==ep['sha256'];x=json.loads(raw);eye=x.get('ct',x.get('ciphertext'))
            ct=eye
        else:
            if parents is None:parents=read(JOB/'generated/cj1220/jobrun/parents.json')
            ct=parents[r['parent']]['ct']
        assert replay(o)==ct,(id,'REENCRYPTION')
        from cf1232_readability import score
        sf=score(o['plaintext']);sats.append(dict(id=id,kind=r['kind'],index=r['index'],output=r['output'],independent_reencryption=True,characters=1027,A27_v3=sf,readable=bool(sf['accepted_v3'])))
        if sf['accepted_v3']:
            dump('ALERT1232_'+id,dict(utc=utc(),id=id,kind=r['kind'],plaintext=[''.join(ABC[a]for a in row)for row in o['plaintext']],key=o['key'],tau=o['tau'],sigma=o['sigma'],independent_reencryption=True,A27_v3=sf))
            print('READABLE_JOB_OUTPUT',id,flush=True)
    dump('JOBCOLLECT1232',dict(utc=utc(),status='COLLECTED',runner=status,progress=result,summary=ss,SAT_verifications=sats,all_SAT_independently_verified=True,readable_real=[r['id']for r in sats if r['kind']=='real'and r['readable']],readable_decoy=[r['id']for r in sats if r['kind']=='decoy'and r['readable']],readable_parent=[r['id']for r in sats if r['kind']=='parent'and r['readable']],checkpoint_pin=pin(OUT/'CHECKPOINT.json'),result_pin=pin(OUT/'RESULT.json'),no_job_writes=True,no_solver_calls=True))
    checkpoint('stage4 JOBCOLLECT1232 every SAT replayed and complete-prefix menu contrast')
    return ss
def snapshot(reason):
    clock('stage4_running_snapshot');status=job_status('stage4_snapshot');p=read(OUT/'PROGRESS.json');p.pop('prefix_labels',None)
    dump('JOBCOLLECT1232',dict(utc=utc(),status='NOT_COLLECTED_RUNNING_JOB',reason=reason,runner=status,progress=p,job_files_read_only=True,SAT_payloads_read=0,result_is_not_final=True,readable_Eye_claim=False))
    return p
if __name__=='__main__':
    setup()
    if sys.argv[1]=='precheck':precheck()
    elif sys.argv[1]=='collect':collect()
    elif sys.argv[1]=='snapshot':snapshot('Explicit task cutoff: job still running at40minutes before hard deadline')
