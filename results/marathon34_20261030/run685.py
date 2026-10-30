from analysis685 import *
def generate(stage,base,arms,n,null_n=0,reference_n=0,independent=False):
    clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);jobs=[]
    for i,t in enumerate(balanced(base,n)):
        for a in ['K0',*arms]:jobs.append(dict(id=a,trial=t,stage=stage,null=i<null_n))
        if i<reference_n:jobs.append(dict(id='R_6_3',trial=t,stage=stage,null=False))
        if independent:jobs.append(dict(id='K0_INDEPENDENT',trial=t,stage=stage,null=False))
    save('jobs.json',jobs,g);t0=time.monotonic();node('worker685.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE-900,timeout=clock(stage+'_worker'))
    generation=time.monotonic()-t0;t0=time.monotonic();rs=[]
    with (g/'rows.jsonl').open('w') as f:
        for p in rows(g/'packets.jsonl'):
            r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
            if len(rs)%512==0:print('scored',stage,len(rs),flush=True)
    scoring=time.monotonic()-t0
    save(stage.upper()+'_CHECKPOINT.json',dict(n=n,arms=arms,null_n=null_n,reference_n=reference_n,independent=independent,packets=len(rs),generation_seconds=generation,scoring_seconds=scoring,packets_pin=pin(g/'packets.jsonl'),rows_pin=pin(g/'rows.jsonl')));clock(stage+'_checkpoint')
    return rs,dict(generation=generation,scoring=scoring,total=generation+scoring)
def exact_flip(ds):
    assert all(int(x)==x for x in ds);obs=abs(sum(ds));w=[abs(int(x)) for x in ds if x];total=sum(w)
    if not obs:return dict(n=len(ds),nonzero=len(w),p=1.,observed_sum=sum(ds),method='exact integer subset-sum sign-flip distribution')
    dp=[1]+[0]*total;used=0
    for x in w:
        for s in range(used,-1,-1):dp[s+x]+=dp[s]
        used+=x
    numerator=sum(c for s,c in enumerate(dp) if abs(2*s-total)>=obs)
    return dict(n=len(ds),nonzero=len(w),p=numerator/2**len(w),numerator=numerator,denominator=2**len(w),observed_sum=sum(ds),mean_difference=sum(ds)/len(ds),method='exact integer subset-sum sign-flip distribution over all64 paired whole groups; zero differences factored out')
def pilot():
    clock('stage3_pilot_before');elig=load(D/'ELIGIBILITY.json')['eligible'];checkseal('PRE_PILOT_SEAL.json')
    rs,times=generate('pilot',685100000,elig,256,64,256,True);by={(r['id'],r['trial']):r for r in rs};ts=balanced(685100000,256)
    flip=exact_flip([by['K0',t]['noncommuting']-by['K0_NULL',t]['noncommuting'] for t in ts[:64]])
    med=lambda a:statistics.median(by[a,t]['J']-by['K0',t]['J'] for t in ts)
    mapctrl=dict(R63_paired_median_J_difference=med('R_6_3'),independent_K0_paired_median_J_difference=med('K0_INDEPENDENT'))
    instrument=flip['p']<=.05 and mapctrl['R63_paired_median_J_difference']< -10 and mapctrl['independent_K0_paired_median_J_difference']>=-10
    save('INSTRUMENTS.json',dict(status='PASS' if instrument else 'FAILED_CONTROL',K0_null_noncommutation=flip,MAP_KILL=mapctrl))
    kills={};kj=sum(by['K0',t]['joint'] for t in ts)
    for a in elig:
        doubles=sum(by[a,t]['doubles'] for t in ts);joints=sum(by[a,t]['joint'] for t in ts)
        kills[a]='DOUBLES_KILL' if doubles else 'FLOOR_KILL' if not joints and kj>=32 else 'MAP_KILL' if med(a)<-10 else None
    alive=[a for a in elig if not kills[a]];ranking=sorted(alive,key=lambda a:(-sum(by[a,t]['group_corner'] for t in ts),-statistics.median(by[a,t]['J'] for t in ts),ARMS.index(a)));kept=ranking[:2]
    nd=[a for a in ranking if a.startswith('EDGE')]
    if nd and nd[0] not in kept:kept=(kept[:1]+[nd[0]])
    status='FAILED_CONTROL' if not instrument else 'SELECTED' if kept else 'ALL_KILLED'
    selection=dict(status=status,kills=kills,ranking=ranking,kept=kept,pilot_n=256,pilot_joints_K0=kj,paired_median_J_differences={a:med(a) for a in elig},runtime=times,rule='No retuning; weak arms do not stop others. Pilot exposed and excluded from main.')
    save('SELECTION.json',selection);write_tables(rs,elig,prefix='PILOT_',status='FAILED_CONTROL' if not instrument else None)
    clock('stage3_pilot_checkpoint');return selection
def main_run():
    clock('stage4_before');sel=load(D/'SELECTION.json');assert sel['status']=='SELECTED';kept=sel['kept'];n=4096;null_n=1024;ref_n=1024;changes=[]
    # Component forecasts separate source setup, original arm work, null, scoring,
    # and independent validation. Pilot generation itself includes extra refs.
    t=load(D/'PILOT_CHECKPOINT.json');physical=load(D/'PHYSICAL_CHECKPOINT.json')
    detail=load(G/'pilot/packets.jsonl.TIMING.json');per_original=detail['original_seconds']/detail['originals'];per_null=detail['null_seconds']/detail['nulls'];per_source=detail['source_seconds']/detail['blocks']
    per_score=t['scoring_seconds']/t['packets'];fixed=physical['generation_seconds'];validation=900
    def forecast():
        packets=n*(len(kept)+1)+null_n*(len(kept)+1)+ref_n
        originals=n*(len(kept)+1)+ref_n;nulls=null_n*(len(kept)+1)
        return dict(fixed_setup=fixed,source_generation=per_source*n,per_group_generation=per_original*n*(len(kept)+1),null_generation=per_null*nulls,reference_generation=per_original*ref_n,scoring=per_score*packets,validation=validation,total_doubled=2*(fixed+per_source*n+per_original*originals+per_null*nulls+per_score*packets+validation),packets=packets)
    if forecast()['total_doubled']>clock('forecast_with_reference'):
        ref_n=0;changes.append('drop R63 reference')
    while forecast()['total_doubled']>clock('forecast_null_or_main'):
        if null_n>512:null_n//=2;changes.append('halve nulls')
        elif n>256:n//=2;null_n=min(null_n,n//4);changes.append('halve main')
        else:raise TimeoutError('Doubled forecast does not fit even n256 after prescribed pruning')
    from power685 import power
    pw=power(n,null_n);allocation=dict(n=n,null_n=null_n,reference_n=ref_n,kept=kept,changes=changes,forecast=forecast(),power=pw['status'],remaining=clock('allocation_freeze'))
    save('ALLOCATION.json',allocation);seal('MAIN_FREEZE.json');rs,_=generate('main',685200000,kept,n,null_n,ref_n)
    status=None if pw['status']=='PASS' else 'DESCRIPTIVE_ONLY';write_tables(rs,kept,status=status,kills={k:v for k,v in sel['kills'].items() if v});seal('NUMERICAL_SEAL.json');clock('stage4_checkpoint')
if __name__=='__main__':
    {'pilot':pilot,'main':main_run}[sys.argv[1]]()
