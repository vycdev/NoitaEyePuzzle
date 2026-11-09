"""Ordered TC/K0 synthetic-only tail and separately frozen structural calls."""
from tk1231_decoder import *
from tk1231_fastclosure import solve,audit
from tk1231_audit import replay_assignment
from tk1231_stage2 import quant
TAIL_STOP=DEADLINE-dt.timedelta(minutes=20)
def available(cap,extra=60):return (TAIL_STOP-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+extra
def copyfree_freeze():
    clock('stage4a_freeze',True)
    dump('COPYFREE_FREEZE1231',dict(utc=utc(),code=[pin(ROOT/'scripts/tk1231_tail.py'),pin(ROOT/'scripts/tk1231_decoder.py')],source=pin(R/'SOURCES1231.json'),model='Unchanged pinned TC/K0 joint decoder; only109opening and17mask plaintext equalities; no S3copy windows; no cribs, supplied keys or language objective.',plant_seeds=[4231500000,4231500001],languages=['EN','FI'],null_seed=4231500200,cap_seconds=900,workers=2,POWERED='Both plants>=98% with certified residual equivalence/exact legal re-encryption; null UNSAT or capped without any output.',next='OnPOWERED use separately pushed4plant/4null owner gate under same model before any Eye recovery call.'))
    checkpoint('stage4a copy-free TC K0 pilot freeze')
def copyfree():
    pushed('COPYFREE_FREEZE1231');clock('stage4a_pilot',True);f=read(R/'COPYFREE_FREEZE1231.json');packets=[];cs=extra_windows()
    for i,lang in enumerate(f['languages']):
        ct,a,_=decoder_plant(lang,f['plant_seeds'][i],[],[]);write(G/f'answers/copyfree{i}.json',a);packets.append(dict(ciphertext=ct))
    nc,cert=make_null(packets[0]['ciphertext'],cs,f['null_seed']);packets.append(dict(ciphertext=nc));dump('COPYFREE_INPUT1231',dict(null_certificate=cert))
    with ThreadPoolExecutor(max_workers=2) as ex:outputs=[x.result() for x in [ex.submit(call,'copyfree'+str(i),p,cs,'joint',900) for i,p in enumerate(packets)]]
    dump('COPYFREE_SEAL1231',dict(rows=[r for o,r in outputs],all_sealed_before_grading=True));checkpoint('stage4a copy-free pilot outputs sealed')
    rows=[]
    for i,(o,r) in enumerate(outputs):
        if i<2:
            a=read(G/f'answers/copyfree{i}.json');correct=sum(x==y for rr,ss in zip(o['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss)) if o['keys'] else None;rows.append(r|dict(correct=correct,total=1027,success=correct is not None and correct>=1007))
        else:rows.append(r|dict(null=True,no_output=not o['keys']))
    powered=all(r['success'] for r in rows[:2]) and rows[2]['no_output'] and rows[2]['status'] in ['UNSAT','CAPPED'];dump('COPYFREE1231',dict(rows=rows,POWERED=powered));checkpoint('stage4a copy-free pilot graded');return powered

def drop_freeze():
    clock('stage4b_freeze',True);assert read(R/'FAST_SUPPORT_CHECK1231.json')['status']=='PASS';assert read(R/'CONTAINMENT_CHECK1231.json')['status']=='PASS'
    dump('DROP_NULL_FREEZE1231',dict(utc=utc(),code=[pin(ROOT/'scripts/tk1231_tail.py'),pin(ROOT/'scripts/tk1231_containment.py'),pin(ROOT/'scripts/tk1231_audit.py'),pin(ROOT/'scripts/tk1231_fastclosure.py'),pin(ROOT/'scripts/tk1231_closure.py'),pin(ROOT/'scripts/tk1231_completion.py')],source=pin(R/'SOURCES1231.json'),models=[dict(name='drop'+str(i),removed=[i]) for i in range(18)]+[dict(name='skel16_reference',removed=[10,11])],pools=list(POOLS),nulls=20,reference_clause_nulls=200,reference_realizable_nulls=100,solver_equivalence=pin(R/'FAST_SUPPORT_CHECK1231.json'),containment_control=pin(R/'CONTAINMENT_CHECK1231.json'),seed_base=4231600000,null_cap=4,actual_cap=120,quantile_rule='Order-statistic lower/upper intervals;20samples have empirical1% equal to minimum; no population1% resolution claim. Reference16skeleton gets200clause and100realizable nulls per pool.',known_zero_release_deduction='No single window drop can yield zero: dropping10or11retains the known16window lower2; any otherdrop retains the independently proved10/11zero-release contradiction. The new unexamined quantities are exact positive minima and null comparisons, not this zero-admission fact.',labels='Diagnostic bounds only if Stage2pilot unpowered; no FIT or significance promotion. All null distributions pushed before separate actual freeze.'))
    checkpoint('stage4b window-drop and sixteen-window reference null freeze')
def drop_ws(model):return [w for i,w in enumerate(W) if i not in model['removed']]
def drop_null_job(job):
    model,pool,kind,i=job;ws=drop_ws(model);idx=int(model['name'].replace('drop','')) if model['name'].startswith('drop') else 18;seed=4231600000+idx*2000+list(POOLS).index(pool)*500+(300 if kind=='realizable' else 0)+i
    clock('drop_null:'+str(seed),True)
    if kind=='clause':
        ct,a,_=plant(['EN','FI'][i%2],seed+50000,0,pool,windows=ws);whole=clause_null(ct,seed);obs=[r for j,r in enumerate(whole) if j not in model['removed']]
    else:ct,a=unrelated(['EN','FI'][i%2],seed);obs=observations(ct,ws)
    tag=f'dropnull_{model["name"]}_{pool}_{kind}_{i}';write(G/f'inputs/{tag}.json',dict(obs=obs));rr=solve(obs,POOLS[pool],4,windows=ws);write(G/f'outputs/{tag}.json',rr)
    return dict(model=model['name'],pool=pool,kind=kind,i=i,seed=seed,status=rr['status'],minimum=rr['k_min'],lower=rr['lower'],upper=rr['upper'],seconds=rr['seconds'])
def drop_nulls():
    pushed('DROP_NULL_FREEZE1231');clock('stage4b_nulls',True);f=read(R/'DROP_NULL_FREEZE1231.json');jobs=[(m,p,'clause',i) for m in f['models'][:18] for p in POOLS for i in range(20)]
    jobs += [(f['models'][18],p,kind,i) for p in POOLS for kind,num in [('clause',200),('realizable',100)] for i in range(num)]
    rows=[]
    # Bounded two-call waves permit a clean stop before the reserved closeout.
    for start in range(0,len(jobs),2):
        if not available(8):break
        with ThreadPoolExecutor(max_workers=2) as ex:rows.extend(x.result() for x in [ex.submit(drop_null_job,j) for j in jobs[start:start+2]])
        if len(rows)%20==0:dump('DROP_NULL_PROGRESS1231',dict(rows=rows));print('drop nulls',len(rows),'of',len(jobs),flush=True)
    qs=[]
    for name,pool,kind in sorted({(r['model'],r['pool'],r['kind']) for r in rows}):
        rr=[r for r in rows if (r['model'],r['pool'],r['kind'])==(name,pool,kind)];qs.append(dict(model=name,pool=pool,kind=kind,n=len(rr),exact=sum(r['minimum'] is not None for r in rr),q01=quant(rr,.01),q05=quant(rr,.05)))
    dump('DROP_NULLS1231',dict(rows=rows,quantiles=qs,expected=len(jobs),completed=len(rows)));checkpoint('stage4b window-drop and skeleton null distributions')
def drop_actual_freeze():
    clock('stage4b_actual_freeze',True);f=read(R/'DROP_NULL_FREEZE1231.json')
    dump('DROP_ACTUAL_FREEZE1231',dict(utc=utc(),model_freeze=pin(R/'DROP_NULL_FREEZE1231.json'),nulls=pin(R/'DROP_NULLS1231.json'),models=f['models'],schedule='Sixteen-window reference first, then every single-window drop, two workers.',pools=list(POOLS),cap=120,workers=2,Eye=read(R/'PINS1231.json')['Eye_metadata_only'],code=[pin(ROOT/'scripts/tk1231_tail.py'),pin(ROOT/'scripts/tk1231_containment.py'),pin(ROOT/'scripts/tk1231_audit.py'),pin(ROOT/'scripts/tk1231_fastclosure.py'),pin(ROOT/'scripts/tk1231_closure.py'),pin(ROOT/'scripts/tk1231_completion.py')],postprocessing='Pure containment: full18lower=max subset lower; each subset witness plus all omitted-window target releases gives a full18upper; infeasible subset implies full18infeasible in the same pool. No new Eye fit or input read.',scope='One structural equality-law minimum for each single-window drop and pool plus sixteen-window reference. No decode or parents. Exploratory scan; all18coordinates and known16minimum calibrated. Withhold fit labels if pilot failed.'))
    checkpoint('stage4b window-drop Eye structural freeze')
def drop_actual_job(job):
    m,pool,ct,qs=job
    if not available(120):return dict(model=m['name'],pool=pool,status='NOT_RUN_TIME_LIMIT')
    clock('drop_actual:'+m['name']+pool,True);ws=drop_ws(m);obs=observations(ct,ws);r=solve(obs,POOLS[pool],120,windows=ws);tag=f'dropactual_{m["name"]}_{pool}';write(G/f'outputs/{tag}.json',r)
    if r.get('V') is not None:
        wit=audit(obs,r['V'],ws,need_witness=True,deadline=time.monotonic()+120);assert 'assignment' in wit;wit['independent_scalar_checks']=replay_assignment(obs,ws,r['V'],wit['assignment']);write(G/f'outputs/{tag}_witness.json',wit)
    qq=[q for q in qs if q['model']==m['name'] and q['pool']==pool];below=r['upper'] is not None and bool(qq) and all(q['q01'][0]=='infinity' or r['upper']<q['q01'][0] for q in qq)
    return dict(model=m['name'],pool=pool,status=r['status'],minimum=r['k_min'],lower=r['lower'],upper=r['upper'],V=r.get('V'),seconds=r['seconds'],zero_consistent=r['k_min']==0,below_empirical_null_min=below,null_quantiles=qq,label=None)
def drop_actual():
    pushed('DROP_ACTUAL_FREEZE1231');clock('stage4b_actual',True);f=read(R/'DROP_ACTUAL_FREEZE1231.json');meta=f['Eye'];p=Path(meta['path']);p=p if p.is_absolute() else ROOT/p;assert pin(p)==meta;packet=read(p);ct=packet.get('ciphertext',packet.get('ct'));rows=[];qs=read(R/'DROP_NULLS1231.json')['quantiles'];jobs=[(m,pool,ct,qs) for m in sorted(f['models'],key=lambda m:(m['name']!='skel16_reference',m['name'])) for pool in POOLS]
    with ThreadPoolExecutor(max_workers=2) as ex:
      for row in ex.map(drop_actual_job,jobs):
        rows.append(row);dump('DROP_ACTUAL_PROGRESS1231',dict(rows=rows));print(row,flush=True)
    dump('DROP_ACTUAL1231',dict(rows=rows,labels_withheld=not read(R/'PILOT1231.json')['POWERED'],readable=False));checkpoint('stage4b window-drop Eye minima and diagnostic null comparison')
if __name__=='__main__':globals()[sys.argv[1]]()
