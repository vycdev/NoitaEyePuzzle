"""Prospective TC/K0 near-copy sensitivity, nulls and structural calls."""
from tk1231_closure import *
from concurrent.futures import ThreadPoolExecutor
WS16=[w for i,w in enumerate(W) if i not in (10,11)]
def skel(name):return W if name=='all18' else WS16
def freeze():
    pushed('RESERVATIONS1231');assert read(R/'ORACLE1231.json')['status']=='PASS';assert read(R/'REPLAY1231.json')['status']=='PASS';clock('stage2_freeze',True)
    old=read(ROOT/'results/tknear_1229_20261109/PILOT_FREEZE1229.json')
    dump('PILOT_FREEZE1231',dict(utc=utc(),code=[pin(ROOT/p) for p in ['scripts/tk1231_common.py','scripts/tk1231_model.py','scripts/tk1231_completion.py','scripts/tk1231_closure.py','scripts/tk1231_stage2.py']],source=pin(R/'SOURCES1231.json'),seed_ranges=read(R/'RESERVATIONS1231.json')['seeds'],pilot=old['pilot'],continuation_rule=old['continuation_rule'],full=old['full_if_pilot_passes'],labels=old['labels'],semantics=old['definition'],skeletons=['all18','skel16'],full_cap_seconds=4,null_cap_seconds=4,workers=2,full_POWERED='For each skeleton and pool: allzero minima0; every physical upper<=count; at least18/20 per language at1and2 certified planted mask optimal. Unknown counts as failure.',quantiles='Empirical nearest-rank1%/5%, interval bounds from exact lower and replayed upper; fit only if all bounds certify it. Clause-pattern null generator unchanged1229, restricted to selected windows. Realizable null=unchanged1229 unrelated TC natural texts.',Eye_parent_bytes_read=0,stop_rule='Pilot failure withholds structural fit labels; proceed to decoder.'))
    checkpoint('stage2 fresh sensitivity and null freeze')
def pilot():
    pushed('PILOT_FREEZE1231');clock('stage2_pilot',True);rows=[]
    for pool in POOLS:
      for lang in ['EN','FI']:
       for count in [0,1]:
        for i in range(10):
            seed=4231000000+list(POOLS).index(pool)*1000+['EN','FI'].index(lang)*100+count*20+i
            ct,a,states=plant(lang,seed,count,pool);obs=observations(ct);assert replay_physical(obs,a['V'],states)
            tag=f'pilot_{pool}_{lang}_{count}_{i}';ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(ciphertext=ct,obs=obs));write(ap,a)
            rr=solve(obs,POOLS[pool],8,known=a['V']);write(G/f'outputs/{tag}.json',rr)
            rows.append(dict(pool=pool,language=lang,count=count,i=i,seed=seed,planted_V=a['V'],localized=rr['status']=='OPTIMAL' and rr['k_min']==count,minimum=rr['k_min'],status=rr['status'],lower=rr['lower'],upper=rr['upper'],seconds=rr['seconds'],input=pin(ip),answer=pin(ap),physical_witness=True))
        print(pool,lang,count,[r['minimum'] for r in rows[-10:]],flush=True);dump('PILOT_PROGRESS1231',dict(rows=rows))
    powers=[]
    for pool in POOLS:
      for lang in ['EN','FI']:
        z=[r for r in rows if r['pool']==pool and r['language']==lang and r['count']==0];o=[r for r in rows if r['pool']==pool and r['language']==lang and r['count']==1]
        powers.append(dict(pool=pool,language=lang,zero_exact=sum(r['minimum']==0 for r in z),one_localized=sum(r['localized'] for r in o),POWERED=all(r['minimum']==0 for r in z) and sum(r['localized'] for r in o)>=8))
    dump('PILOT1231',dict(rows=rows,powers=powers,POWERED=all(r['POWERED'] for r in powers)));print('POWERED',all(r['POWERED'] for r in powers),powers,flush=True)
    checkpoint('stage2 sensitivity pilot complete')
def full_job(job):
    name,pool,lang,count,i=job;ws=skel(name);seed=4231100000+(['all18','skel16'].index(name)*10000)+list(POOLS).index(pool)*1000+['EN','FI'].index(lang)*300+[0,1,2,4].index(count)*30+i
    clock('full:'+str(seed),True);ct,a,states=plant(lang,seed,count,pool,windows=ws);obs=observations(ct,ws);assert replay_physical(obs,a['V'],states,ws)
    tag=f'full_{name}_{pool}_{lang}_{count}_{i}';write(G/f'inputs/{tag}.json',dict(ciphertext=ct,obs=obs));write(G/f'answers/{tag}.json',a)
    rr=solve(obs,POOLS[pool],4,known=a['V'],windows=ws);write(G/f'outputs/{tag}.json',rr)
    return dict(skeleton=name,pool=pool,language=lang,count=count,i=i,seed=seed,minimum=rr['k_min'],lower=rr['lower'],upper=rr['upper'],seconds=rr['seconds'],localized=rr['k_min']==count,status=rr['status'])
def null_job(job):
    name,pool,kind,i=job;ws=skel(name);seed=4231200000+['all18','skel16'].index(name)*10000+list(POOLS).index(pool)*1000+['clause','realizable'].index(kind)*300+i
    clock('null:'+str(seed),True)
    if kind=='clause':
        ct,a,states=plant(['EN','FI'][i%2],seed+50000,0,pool,windows=ws)
        whole=clause_null(ct,seed);obs=whole if name=='all18' else [r for j,r in enumerate(whole) if j not in (10,11)]
    else:ct,a=unrelated(['EN','FI'][i%2],seed);obs=observations(ct,ws)
    tag=f'null_{name}_{pool}_{kind}_{i}';write(G/f'inputs/{tag}.json',dict(obs=obs));rr=solve(obs,POOLS[pool],4,windows=ws);write(G/f'outputs/{tag}.json',rr)
    return dict(skeleton=name,pool=pool,kind=kind,i=i,seed=seed,status=rr['status'],minimum=rr['k_min'],lower=rr['lower'],upper=rr['upper'],seconds=rr['seconds'])
def quant(rows,p):
    k=math.ceil(len(rows)*p)-1
    lows=sorted(float('inf') if r['status']=='INFEASIBLE_POOL' else r['lower'] for r in rows);ups=sorted(float('inf') if r['upper'] is None else r['upper'] for r in rows)
    return [x if math.isfinite(x) else 'infinity' for x in [lows[k],ups[k]]]
def full():
    pushed('PILOT_FREEZE1231');assert read(R/'PILOT1231.json')['POWERED'];clock('stage2_full',True)
    jobs=list(itertools.product(['all18','skel16'],POOLS,['EN','FI'],[0,1,2,4],range(25)));rows=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
      for r in ex.map(full_job,jobs):
        rows.append(r)
        if len(rows)%20==0:dump('FULL_PROGRESS1231',dict(rows=rows));print('full',len(rows),flush=True)
    powers=[]
    for name,pool in itertools.product(['all18','skel16'],POOLS):
        cohort=[r for r in rows if r['skeleton']==name and r['pool']==pool];checks=[]
        for lang,count in itertools.product(['EN','FI'],[1,2]):checks.append(dict(language=lang,count=count,localized=sum(r['localized'] for r in cohort if r['language']==lang and r['count']==count and r['i']<20)))
        powers.append(dict(skeleton=name,pool=pool,checks=checks,POWERED=all(r['minimum']==0 for r in cohort if r['count']==0) and all(r['upper'] is not None and r['upper']<=r['count'] for r in cohort) and all(r['localized']>=18 for r in checks)))
    dump('FULL1231',dict(rows=rows,powers=powers))
    jobs=[(name,pool,kind,i) for name,pool in itertools.product(['all18','skel16'],POOLS) for kind,num in [('clause',200),('realizable',100)] for i in range(num)];rows=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
      for r in ex.map(null_job,jobs):
        rows.append(r)
        if len(rows)%20==0:dump('NULL_PROGRESS1231',dict(rows=rows));print('null',len(rows),flush=True)
    qs=[]
    for name,pool,kind in itertools.product(['all18','skel16'],POOLS,['clause','realizable']):
        rr=[r for r in rows if r['skeleton']==name and r['pool']==pool and r['kind']==kind];qs.append(dict(skeleton=name,pool=pool,kind=kind,n=len(rr),exact=sum(r['minimum'] is not None for r in rr),q01=quant(rr,.01),q05=quant(rr,.05)))
    dump('NULLS1231',dict(rows=rows,quantiles=qs));checkpoint('stage2 full controls and null distributions')
def freeze_actual():
    pushed('PILOT_FREEZE1231');clock('stage2_actual_freeze',True)
    dump('TKNEAR1231',dict(utc=utc(),code=read(R/'PILOT_FREEZE1231.json')['code'],input_seals=read(R/'PINS1231.json'),full_power=read(R/'FULL1231.json')['powers'],null_quantiles=read(R/'NULLS1231.json')['quantiles'],actual_cap=120,skeletons=['all18','skel16'],calls='One Eye structural minimum per skeleton/pool and eight direct parents per pool on all18; equality law only. No decoding or plaintext access.',labels=read(R/'PILOT_FREEZE1231.json')['labels'],skel_label='SKEL_FEW only if powered for skeleton/pool and Eye upper strictly below both1% null lower bounds. No significance label if unpowered.'))
    checkpoint('stage2 TKNEAR1231 actual structural freeze')
def label(rr,name,pool):
    p=next(r for r in read(R/'FULL1231.json')['powers'] if r['skeleton']==name and r['pool']==pool)
    if not p['POWERED']:return 'WITHHELD_UNPOWERED'
    qs=[r for r in read(R/'NULLS1231.json')['quantiles'] if r['skeleton']==name and r['pool']==pool]
    few=rr['upper'] is not None and rr['upper']<=6 and all(q['q01'][0]=='infinity' or rr['upper']<q['q01'][0] for q in qs)
    if few:return 'FIT_FEW' if name=='all18' else 'SKEL_FEW'
    if rr['k_min'] is None:return 'UNRESOLVED'
    if rr['k_min']>6 and all(q['q05'][0]=='infinity' or rr['k_min']<q['q05'][0] for q in qs):return 'FIT_MANY'
    return 'NULLLIKE'
def actual():
    pushed('TKNEAR1231');clock('stage2_actual',True);pins=read(R/'PINS1231.json');rows=[]
    for who,meta in [('Eye',pins['Eye_metadata_only'])]+[(f'parent{i}',m) for i,m in enumerate(pins['parents_metadata_only'])]:
        p=Path(meta['path']);p=p if p.is_absolute() else ROOT/p;assert pin(p)==meta
        packet=read(p);ct=packet.get('ciphertext',packet.get('ct'));assert list(map(len,ct))==L
        for name in (['all18','skel16'] if who=='Eye' else ['all18']):
          for pool in POOLS:
            clock('actual:'+who+name+pool,True);rr=solve(observations(ct,skel(name)),POOLS[pool],120,windows=skel(name));tag=f'actual_{who}_{name}_{pool}';write(G/f'outputs/{tag}.json',rr)
            if rr['V'] is not None:
                wit=audit(observations(ct,skel(name)),rr['V'],skel(name),need_witness=True,deadline=time.monotonic()+120);assert 'assignment' in wit;write(G/f'outputs/{tag}_witness.json',wit)
            row=dict(who=who,skeleton=name,pool=pool,status=rr['status'],minimum=rr['k_min'],lower=rr['lower'],upper=rr['upper'],V=rr['V'],label=label(rr,name,pool),seconds=rr['seconds']);rows.append(row);print(row,flush=True);dump('ACTUAL_PROGRESS1231',dict(rows=rows))
    dump('ACTUAL1231',dict(rows=rows,readable=False,scope='Structural equality chart witness only, not full TC plaintext/key.'));checkpoint('stage2 frozen Eye and parent structural comparisons')
if __name__=='__main__':globals()[sys.argv[1]]()
