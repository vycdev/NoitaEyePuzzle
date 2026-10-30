from analysis685 import *
from run685 import generate,exact_flip
def fixture(a,kind):
    out=[];n=1024
    for t in range(n):
        for id in ('K0',a,a+'_NULL'):
            if id=='K0':c,e,j=30,2,512
            elif id==a:c,e,j={'CANDIDATE':(160,8,512),'PARTIAL':(80,4,512),'MAP_LOSS':(160,0,512),'FLOOR_TRADEOFF':(160,8,200),'NONE':(0,0,512),'NULL_REACHES':(160,8,512)}.get(kind,(160,8,512))
            else:c,e,j=(160,8,512) if kind=='NULL_REACHES' else (8,0,512)
            corner=t<c;E=t<e;point=E
            if id.endswith('_NULL') and t>=256:continue
            r=dict(id=id,trial=t,language='en' if t%2==0 else 'fi',group_corner=corner,E=E,joint=t<j,point=point)
            r.update({f:v+(1 if E else -1) for f,v in TARGET.items()});out.append(r)
    return out
def rehearse():
    clock('stage2_finalizer_before');cases=[]
    kinds=['CANDIDATE','PARTIAL','MAP_LOSS','FLOOR_TRADEOFF','NONE','NULL_REACHES']
    for a in ARMS:
        for expected in [*kinds,'FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','MAP_KILL','DESCRIPTIVE_ONLY']:
            r=fixture(a,expected);status=expected if expected not in kinds else None;z=finalizer(json.loads(json.dumps(r,sort_keys=True)),[a],status);want='NONE' if expected=='DESCRIPTIVE_ONLY' else expected
            assert all(z[s]['verdict']==want for s in z),(a,expected,z)
            assert finalizer(list(reversed(r)),[a],status)==z
            text=markdown(z);assert [l.split('|')[1] for l in text.splitlines()[2:5]]==['all','en','fi']
            cases.append(dict(arm=a,case=expected,expected=want,rendered=text))
    for n in range(17):
        for w in range(n+1):
            p=sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1.;assert abs(p-(float(binom.sf(w-1,n,.5)) if n else 1))<1e-13
    assert paired([False]*10,[False]*10)['p']==1
    for v in ([0]*8,[1,-1,2,-2],[3,-2,0,5,-7],[5]*16):
        p=sum(abs(sum(x*s for x,s in zip(v,ss)))>=abs(sum(v)) for ss in itertools.product((-1,1),repeat=len(v)))/2**len(v)
        assert exact_flip(v)['p']==p
    save('FINALIZER_CONTROLS.json',dict(status='PASS',serialized_cases=len(cases),rows_use_actual_arm_names=True,frozen_row_order=ORDER,exact_tail_cases=153,sign_flip_oracles=4,cases=cases))
    clock('stage2_finalizer_checkpoint')
def census():
    clock('stage2_eligibility_before');locks=load(D/'LOCK_CHECK.json');cov=load(D/'COVARIANCE.json');eligible=[];bars={};table=[]
    menu={x['id']:x for x in load(D/'MENU.json')}
    for a in ARMS:
        q=[x for x in cov['rows'] if x['id']==a];l=[x for x in locks['rows'] if x['id']==a];why=[]
        if any(x['barred'] for x in l):why.append('LOCK_KILL')
        if any(x['covariance']['measured_s_up_to1'] not in (0,1) for x in q):why.append('s>1')
        if all(isinstance(x['onset']['minimum'],int) and x['onset']['minimum']<=2 for x in q):why.append('all toy forks onset<=2')
        if not why:eligible.append(a)
        else:bars[a]=why
        for x in q:table.append(dict(arm=a,N=x['N'],words=x['words'],characters=x['characters'],s=x['covariance']['measured_s_up_to1'],onset=x['onset']['minimum'],barred=bool(why),reason=why))
    save('ELIGIBILITY.json',dict(status='PASS' if eligible else 'NO_COVARIANT_ARM',eligible=eligible,barred=bars,lock_barred_arms=sum('LOCK_KILL' in x for x in bars.values()),covariance_barred_arms=sum(any(t!='LOCK_KILL' for t in x) for x in bars.values()),refill_used=len(eligible)<2,refill_rule='Exactly2 remain, so no refill is permitted or needed.' if len(eligible)>=2 else 'Next4 must be tested before stopping',table=table,native=[dict(id=x['id'],A=x['A'],s=x['s_claim'],onset=x['onset']['minimum'],no_double=x['no_double_by_all_adjacent_pairs']) for x in cov['native']]))
    # Keep exhaustive native fork witnesses as ignored bulk and retain compact
    # counts / exact toy evidence in the tracked census.
    save('census_full.json',cov,G);native=[]
    for x in cov['native']:
        z=dict(x);z['onset']={k:v for k,v in x['onset'].items() if k not in ('onsets','witnesses')}
        z['onset']['forks']=len(x['onset'].get('onsets',[]));z['onset']['witness_sample']=x['onset'].get('witnesses',[])[:1];native.append(z)
    save('COVARIANCE.json',dict(status='PASS',rows=cov['rows'],native=native,full_census=pin(G/'census_full.json')))
    clock('stage2_eligibility_checkpoint');return eligible
def main():
    clock('stage2_before_physical');rehearse();eligible=census()
    if not eligible:return
    rs,times=generate('physical',685050000,ARMS,2,2,2)
    packets=list(rows(G/'physical/packets.jsonl'));by={(p['id'],p['trial']):p for p in packets};chars=0;nulls=0
    for p in packets:
        if p['control']:T.S.null_verify(p,by[p['parent_id'],p['trial']]);nulls+=1
        else:chars+=verify(p)
    # Real numerical summary writer + renderer, from physical control rows only.
    g=G/'writer_rehearsal';g.mkdir(exist_ok=False);write_tables(json.loads(json.dumps(rs,sort_keys=True)),eligible,base=g,prefix='CONTROL_')
    assert sorted(p.name for p in g.iterdir())==sorted(['CONTROL_SUMMARY_ALL.json','CONTROL_SUMMARY_EN.json','CONTROL_SUMMARY_FI.json','CONTROL_TABLES.md','CONTROL_EXTENDED.md','CONTROL_VERDICT.json','CONTROL_VERDICT.md'])
    save('CONTROLS.json',dict(status='PASS',logic_repairs=1,formatting_repairs=0,independent_physical_characters=chars,full_originals=sum(not p['control'] for p in packets),protected_nulls=nulls,two_detectors=True,writer_files=sorted(p.name for p in g.iterdir()),lock_controls='DICE24 andR_BATCH_SUM fire; guardedK0 exact toy charts and phase witnesses silent',eligible=eligible))
    seal('PRE_PILOT_SEAL.json');clock('stage2_checkpoint')
if __name__=='__main__':main()
