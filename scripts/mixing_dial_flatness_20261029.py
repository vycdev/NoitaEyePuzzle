"""Frozen, bounded mixing-dial experiment; no unknown-key inference."""
import os
for _n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_n]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, itertools, json, math, pathlib, subprocess, time
import numpy as np
from scipy.stats import rankdata, mannwhitneyu

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/mixing_dial_flatness_20261029'
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T05:43:47+00:00')
GRID=[1,2,4,8,16,32,'full']
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
CAPS=[1200,1800,1200,3600,2400]
def now(): return dt.datetime.now(dt.timezone.utc)
def put(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n): return json.loads((OUT/n).read_text())
def pin(p):
    p=ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json')
    elapsed=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),awake_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>=10800: raise RuntimeError('total cap')
    return elapsed
def trials(base,n):
    en=[];fi=[]
    for t in range(base,base+10000):
        a=en if t%9<3 else fi
        if len(a)<n//2:a.append(t)
        if len(en)+len(fi)==n:return en+fi
    raise AssertionError('trials')
def freeze():
    OUT.mkdir(exist_ok=False)
    for p in ['tmp','cache','logs','build']:(GEN/p).mkdir(parents=True)
    put('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='max UTC elapsed and persistent monotonic elapsed plus initial charge; owner-declared never-sleep Mac'))
    clock('0 before freeze')
    books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    for b in books: assert pin(b['path'])=={k:b[k] for k in ['path','bytes','sha256']}
    deps=['AGENTS.md','scripts/related_text_models_20261025.cjs','scripts/anomaly_scan_20261025.cjs','scripts/near_class_hybrid_20261025.cjs','scripts/family_discrimination_20261027.cjs','scripts/isomorph_selection_matched_20261028.cjs','scripts/repetition_structure_20261029.cjs','scripts/repeat_map_redteam_synthetic_20261029.cjs','scripts/fingerprint_catalogue_20261029.cjs','scripts/matched_dose_redteam_20261029.cjs','scripts/repetition_counter_20261029.cpp','results/matched_dose_redteam_20261029/PROTOCOL.json']
    put('PROTOCOL.json',dict(task='Mixing dial and flatness decomposition',start_utc=START.isoformat(),frozen_utc=now().isoformat(),total_cap_seconds=10800,stage_caps_seconds=CAPS,delivery_reserve_seconds=600,
        source=dict(law='Exact step68 eyeVariant at nominal dose1; step74 generalizedEye only for nominal .3/.9 sensitivity (multipliers .5/1.5); four forced copies fixed, optional memberships varied; no replacement of failed plants.',books=books,languages='Balanced EN/FI in each cohort; trial%9 chooses pinned book; all9books required. With replacement; no unseen-book claim.'),
        grid=GRID,key=dict(finite='Use existing cycle83_swap1_100 key as common-base factory, retaining its deck/read/S but discarding its perturbations. Emit D[r_b] then update D[p]=D[S(T_b(p))]. Each T_b is a product of m independent uniformly drawn transpositions (distinct endpoints per draw; overlap/reversal allowed), drawn once per letter/key. Redraw the complete letter product until S(T_b(R)) excludes r_b, exactly the historical universal no-double condition. Every letter active. Common S is one83-cycle with S(R) outside R, as step74 cycle3.',full='Unchanged step74 full_xgak encoder and prior, distinct nonzero update images of slot0, emit after update; full is a separate reference endpoint, not an asserted m->infinity limit of the constrained common-base prior.',rng='Finite key RNG R.A.rng(202610290543+400000000+trial*109), same base RNG across finite m at paired trials; full and cycle3 use existing P.makeKey(B.cells[4/3],A,trial+3000000). Rejection cap10000 per letter, stop on failure.'),
        seeds=dict(namespace='28,000,000..28,899,999; new disjoint trial namespace from steps66–74. Existing deterministic source RNG formulas retained.',stage1=trials(28000000,64),packing=trials(28100000,200),pilot2=trials(28200000,32),pilot16=trials(28210000,32),sweep=trials(28300000,128),confirm=[trials(28400000+i*10000,400) for i in range(4)],sensitivity=trials(28500000,128),permutation=202610290543,permutations=999),
        statistics=dict(flatness='83-bin Pearson X2=(83*sum counts^2-N^2)/N; every c1 body, c0 excluded. Per-body expectation length/83; main pooled includes openings.',opening='For each body remove t<max pairwise shared-prefix length (OPEN=[24,24,24,5,9,5,20,20,20]); fork characters retained. b=pooled X2 after this mask.',repeat='c=pooled X2 after excluding all endpoints in nontrivial passage_only repeat-map classes. Eye exact EYE_REPEAT_MAP.json; plants frozen detector canonical endpoints, identical mask/statistics code. Auxiliary bc excludes union of openings and repeat endpoints. No claim that detector endpoints are true plaintext repeats.',persistence='Spearman tied-midrank correlation across83label counts; E indices0,2,4,6,8 versus W1,3,5,7; first floor(L/2) positions of each body pooled versus rest pooled. Also both correlations after union-mask removal.999 independent permutations of second count-vector labels; one-sided positive add-one p; baseline median/central90; same deterministic permutation matrices for all packets. This tests label alignment conditional on counts, not a no-copy source null.',top10='Pooled and each-body label/count pairs, descending counts then ascending label ID; stage1 only.',quantiles='Inverse empirical CDF index ceil(p*n)-1; lower median for even n; central90 q.05–q.95.',ranks='All stage1 ranks descriptive inclusive <= and >= and two-sided add-one p, no significance claims/multiplicity selection. Stage4 raw p=min(1,2*(1+min(#<=Eye,#>=Eye))/(n+1)); Bonferroni4 min(1,4p); floor8/401=.0199501246882793.',fingerprint='Frozen step58 detector; canonical passages sorted i,j,start,other_start. Count body pairs with>=4distinct offsets, max_offsets, extras/passages (exclude exact A–E only); unchanged length8 C++ counter120s/2e9nodes, ABOVE at1381closures or2381relations. Retain censored bounds; never treat partial counts as exact. Same cap logic as step74; no joint lookup or reference-cohort stability rerun.'),
        stage1=dict(n_per_family=64,gate='If Eye is inside full_xgak central90 for BOTH b and c, record flatness excess is copy/opening-driven; stage2 short descriptive n32/m only, no full sweep or stage4. Otherwise persistent excess under this source law; proceed with full planned study.',eye_access=['data/derived/messages.json (c1 only; one stage1 read)','results/repeat_map_20261029/EYE_REPEAT_MAP.json (passage_only classes only; stage1 read)'],prior_exposure='All9messages and155.447 already exposed; new decomposition descriptive, no unexamined heldout prediction.'),
        stage2=dict(packing='200 fresh source plans must fit geometry and copies; roundtrip all32plants at2 and16; all emitted bodies no doubles, all key permutations/bank no-double conditions valid. MW two-sided asymptotic continuity/tie correction p<.01 between independent32/cohort flatness distributions; unequal medians required, else STOP.'),
        stage3=dict(n_per_m=128,short_n_per_m=32,selection='Report all median/central90; smallest/largest ordered grid values containing published155.447; m*=closest median to155.447, ties to smaller ordered grid value. This mandated descriptive scalar selection is the only Eye-based selection; no fitted key or continuous parameter.',references='Stage74 eye-law144per family from saved generated/fresh_rows.jsonl; scalar flatness and fingerprint counts only, never joint lookup. If unavailable, mark fingerprint reference comparison unavailable, do not regenerate historical cohort.',isomorph='Feature survives at m* iff each selected median lies inside union of step74 cycle3/full_xgak central90 intervals for passages,pairs_ge4 if available,max_offsets,extras/passages,closures,relations. For ABOVE use lowerbound true offending count and zero lowerbound otherwise, +infinity upperbound for both counts; report indeterminate overlap explicitly. Per-feature judgement, aggregate only if determinate.'),
        stage4=dict(n=400,cells='m*, immediate lower and upper ordered-grid neighbours, independent full_xgak. At boundary choose two nearest other grid values. Duplicate full cells remain independent and Bonferroni4 includes all4.',sensitivity='128/m* at nominal membership .3 and .9; descriptive, no extra rejection claims. Fixed forced copies retained.',verdict='m* COMPATIBLE iff dose1 Bonferroni4 p>=.05; full_xgak INCOMPATIBLE iff its independent reference cell corrected p<.05; these are conditional predictive compatibility results, not model identification or family-wide exclusions.'),
        stops=['No stage beyond its cap, total10800s including closeout; deadline checked before stages and per job, subprocess timeout bounded by remaining time.','Stage1 copy-driven => short descriptive32/m and skip4; failed stage2 packing/roundtrip/power => no later stages.','Any stage failure/cap => document partial and deliver; no budget extension, plant replacement or parameter tuning.','No unknown-key fitting, no recovery-gate credit, no new SIGNAL or Tier2, no plaintext recovery requested.','At most one compute child plus controller (single-thread BLAS/node/native); no agents. All writes/temp/cache repository-local; no private fixture or broad scratch/results/raw searches.'],
        historical_pins=[pin(p) for p in deps],owned_paths=['scripts/mixing_dial_flatness_20261029.py','scripts/mixing_dial_flatness_20261029.cjs','scripts/mixing_dial_closeout_20261029.py','results/mixing_dial_flatness_20261029/','notes/MIXING_DIAL_FLATNESS_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html']))
    put('PROTOCOL_SHA.json',dict(**pin(OUT/'PROTOCOL.json'),sealed_utc=now().isoformat(),plants_generated=0))
    (OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'  PROTOCOL.json\n')
    put('SOURCE_AUDIT.json',dict(verified=[pin(b['path']) for b in books],downloads=0))
    clock('0 checkpoint frozen')
def verify():
    assert pin(OUT/'PROTOCOL.json')['sha256']==read('PROTOCOL_SHA.json')['sha256']
    for p in read('PROTOCOL.json')['historical_pins']:assert pin(p['path'])==p,p['path']
def env():return dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
def begin(i):
    verify();e=clock(f'{i} before');return time.monotonic()+min(CAPS[i],10800-e-600)
def remaining(deadline):
    r=deadline-time.monotonic()
    if r<=0:raise RuntimeError('stage cap reached')
    return r
def generate(name,jobs,deadline,mode='batch'):
    spec=GEN/(name+'_jobs.json');spec.write_text(json.dumps(jobs))
    with (GEN/'logs'/(name+'.log')).open('w') as log:
        subprocess.run(NODE+[str(ROOT/'scripts/mixing_dial_flatness_20261029.cjs'),mode,str(spec),str(GEN/(name+'_packets.jsonl')),str(int(time.time()+remaining(deadline)))],cwd=ROOT,env=env(),stdout=log,stderr=subprocess.STDOUT,timeout=remaining(deadline),check=True)
    return [json.loads(s) for s in (GEN/(name+'_packets.jsonl')).read_text().splitlines()]
def quant(a):
    a=sorted(a);return dict(n=len(a),median=a[math.ceil(.5*len(a))-1],central90=[a[math.ceil(p*len(a))-1] for p in [.05,.95]])
def rank(a,x):
    le=sum(v<=x for v in a);ge=sum(v>=x for v in a)
    return dict(eye=x,n=len(a),le=le,ge=ge,raw_p=min(1.,2*(1+min(le,ge))/(len(a)+1)),**{k:v for k,v in quant(a).items() if k!='n'})
def pearson(a):
    n=int(a.sum());return float((83*np.dot(a,a)-n*n)/n) if n else None
PERMS=None
def persistence(a,b):
    global PERMS
    if PERMS is None:
        r=np.random.default_rng(read('PROTOCOL.json')['seeds']['permutation']);PERMS=np.array([r.permutation(83) for _ in range(999)])
    a=rankdata(a);b=rankdata(b);a-=a.mean();b-=b.mean();den=np.linalg.norm(a)*np.linalg.norm(b)
    if den==0:return dict(rho=None,positive_p=None,baseline=None)
    rho=float(np.dot(a,b)/den);base=(b[PERMS]@a)/den
    return dict(rho=rho,positive_p=float((1+np.count_nonzero(base>=rho))/1000),baseline=quant(base.tolist()))
def decompose(p,top=False):
    S=[np.array(s,dtype=np.int64) for s in p['S']];counts=[np.bincount(s,minlength=83) for s in S]
    om=[np.arange(len(s))<n for s,n in zip(S,[24,24,24,5,9,5,20,20,20])]
    rm=[np.array(m,dtype=bool) for m in p['repeat_mask']]
    masks=dict(all=[np.zeros(len(s),bool) for s in S],b=om,c=rm,bc=[a|b for a,b in zip(om,rm)])
    result=dict(flatness=pearson(sum(counts)),per_body=[pearson(c) for c in counts],kept={},persistence={})
    for name,mask in masks.items():
        cc=[np.bincount(s[~m],minlength=83) for s,m in zip(S,mask)]
        result['kept'][name]=sum(int((~m).sum()) for m in mask)
        if name!='all':result[name]=pearson(sum(cc))
        if name not in ['all','bc']:continue
        ew=persistence(sum(cc[::2]),sum(cc[1::2]))
        first=sum(np.bincount(s[:len(s)//2][~m[:len(s)//2]],minlength=83) for s,m in zip(S,mask))
        second=sum(np.bincount(s[len(s)//2:][~m[len(s)//2:]],minlength=83) for s,m in zip(S,mask))
        result['persistence'][name]=dict(EW=ew,halves=persistence(first,second))
    if top:
        top10=lambda c:[dict(label=i,count=int(c[i])) for i in sorted(range(83),key=lambda i:(-c[i],i))[:10]]
        result['top10']=top10(sum(counts));result['top10_per_body']=[top10(c) for c in counts]
    return result
def stage1():
    d=begin(1);put('IMPLEMENTATION_SEAL.json',dict(utc=now().isoformat(),code=[pin('scripts/mixing_dial_flatness_20261029.py'),pin('scripts/mixing_dial_flatness_20261029.cjs')]))
    seeds=read('PROTOCOL.json')['seeds']['stage1']
    plants=generate('stage1',[dict(m=m,trial=t,detector=True) for m in ['cycle3','full'] for t in seeds],d)
    eye=generate('eye',[dict(eye=True)],d,'eye')[0]
    er=decompose(eye,True);assert abs(er['flatness']-155.447)<.0005
    rows=[]
    for p in plants:
        remaining(d);rows.append(dict(m=p['m'],trial=p['trial'],book=p['book'],**decompose(p,True)))
    (GEN/'stage1_statistics.json').write_text(json.dumps(rows)+'\n')
    get=lambda r,k: r[k] if k in ['flatness','b','c','bc'] else r['persistence'][k.split('.')[0]][k.split('.')[1]]['rho']
    keys=['flatness','b','c','bc','all.EW','all.halves','bc.EW','bc.halves'];ranks=[]
    for m in ['cycle3','full']:
        a=[r for r in rows if r['m']==m]
        for k in keys:ranks.append(dict(m=m,stat=k,**rank([get(r,k) for r in a],get(er,k))))
        for i in range(9):ranks.append(dict(m=m,stat=f'body{i}',**rank([r['per_body'][i] for r in a],er['per_body'][i])))
    inside=lambda k: next(r for r in ranks if r['m']=='full' and r['stat']==k)['central90'][0]<=er[k]<=next(r for r in ranks if r['m']=='full' and r['stat']==k)['central90'][1]
    copy_driven=inside('b') and inside('c')
    put('STAGE1.json',dict(status='COMPLETE',eye=er,ranks=ranks,copy_driven=copy_driven,verdict='flatness excess is copy/opening-driven' if copy_driven else 'flatness excess persists under the frozen source law',n_per_family=64,scope='Deterministic exposed-Eye decomposition; all ranks descriptive, source-prior conditional.',seconds=CAPS[1]-remaining(d)))
    clock('1 checkpoint')
def stage2():
    d=begin(2);p=read('PROTOCOL.json');packing=generate('packing',[dict(trial=t,dose=q,packing=True) for q in [1,.5,1.5] for t in p['seeds']['packing']],d,'packing')
    assert all(x['status']=='ok' for x in packing)
    put('PACKING.json',dict(rows=[dict(dose=q,n=200,fit=sum(x['dose']==q and x['status']=='ok' for x in packing)) for q in [1,.5,1.5]],all_fit=True))
    jobs=[dict(m=m,trial=t,detector=False) for m,seed in [(2,'pilot2'),(16,'pilot16')] for t in p['seeds'][seed]]
    a=generate('pilot',jobs,d);v={m:[x['flatness'] for x in a if x['m']==m] for m in [2,16]}
    mw=float(mannwhitneyu(v[2],v[16],alternative='two-sided',method='asymptotic',use_continuity=True).pvalue)
    passed=mw<.01 and quant(v[2])['median']!=quant(v[16])['median']
    put('PILOT.json',dict(status='PASS' if passed else 'STOP',MW_p=mw,summaries={str(k):quant(vv) for k,vv in v.items()},roundtrip_packets=len(a),roundtrip_characters=sum(x['roundtrip_characters'] for x in a),doubles=0,legal_keys=True,seconds=CAPS[2]-remaining(d)))
    clock('2 checkpoint');return passed
def counter(p,deadline):
    H=p['H'];lines=[f'9 {len(H)}']+[str(len(s))+' '+' '.join(map(str,s)) for s in p['S']]
    for h in H:lines.append(' '.join(map(str,[h['i'],h['j'],h['start'],h['end'],h['offset'],int(h['ae']),len(h['arrows']),*itertools.chain.from_iterable(h['arrows'])])))
    cp=subprocess.run([str(GEN/'build/counter'),str(min(120,remaining(deadline))), '2000000000','8','above'],input='\n'.join(lines)+'\n',text=True,capture_output=True,timeout=min(125,remaining(deadline)),env=env())
    c=json.loads(cp.stdout)
    return c
def summarize(rows):
    result={}
    for k in ['flatness','b','c','bc','passages','pairs_ge4','max_offsets','extras_ratio','rho_EW','rho_halves']:
        vals=[r[k] for r in rows if k in r]
        if vals:result[k]=quant(vals)
    for k in ['closures','relations']:
        counters=[r['counter'] for r in rows if 'counter' in r]
        if not counters:continue
        lower=[c[k] if c['status']=='ok' or (c['status']=='ABOVE' and c[k]>dict(closures=1380,relations=2380)[k]) else 0 for c in counters]
        upper=[c[k] if c['status']=='ok' else math.inf for c in counters]
        ql,qu=quant(lower),quant(upper)
        result[k]=dict(n=len(counters),median_bounds=[ql['median'],qu['median']],central90_outer=[ql['central90'][0],qu['central90'][1]],exact=sum(c['status']=='ok' for c in counters),ABOVE=sum(c['status']=='ABOVE' for c in counters),caps=sum(c['status'] not in ['ok','ABOVE'] for c in counters))
    # JSON finite encoding; Infinity is an explicit censored bound.
    return json.loads(json.dumps(result).replace('Infinity','"Infinity"'))
def stage3():
    d=begin(3);assert read('PILOT.json')['status']=='PASS'
    short=read('STAGE1.json')['copy_driven'];n=32 if short else 128
    seeds=read('PROTOCOL.json')['seeds']['sweep'];seeds=seeds[:n//2]+seeds[64:64+n//2] if short else seeds
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/repetition_counter_20261029.cpp'),'-o',str(GEN/'build/counter')],env=env(),capture_output=True,check=True,timeout=min(60,remaining(d)))
    packets=generate('sweep',[dict(m=m,trial=t,detector=True) for m in GRID for t in seeds],d)
    rows=[]
    with (GEN/'sweep_rows.jsonl').open('w') as f:
        for i,p in enumerate(packets):
            remaining(d);s=decompose(p);c=counter(p,d)
            r={k:p[k] for k in ['m','trial','book','passages','pairs_ge4','max_offsets','extras_ratio']}
            r.update({k:s[k] for k in ['flatness','b','c','bc']});r.update(rho_EW=s['persistence']['all']['EW']['rho'],rho_halves=s['persistence']['all']['halves']['rho'],counter=c)
            rows.append(r);f.write(json.dumps(r)+'\n');f.flush()
            if i%128==0:print(json.dumps(dict(stage='sweep',done=i,total=len(packets))),flush=True)
    summaries=[dict(m=m,**summarize([r for r in rows if r['m']==m])) for m in GRID]
    star=min(summaries,key=lambda r:(abs(r['flatness']['median']-155.447),GRID.index(r['m'])))['m']
    contain=[r['m'] for r in summaries if r['flatness']['central90'][0]<=155.447<=r['flatness']['central90'][1]]
    oldpath=ROOT/'results/matched_dose_redteam_20261029/generated/fresh_rows.jsonl';refs=[]
    if oldpath.exists():
        old=[json.loads(s) for s in oldpath.read_text().splitlines()]
        for mi in [3,4]:
            rr=[r for r in old if r['mi']==mi and r['law']=='eye']
            for r in rr:r['extras_ratio']=r['extras']/max(1,r['passages'])
            refs.append(dict(m=['cycle3','full'][mi-3],**summarize(rr)))
    put('SWEEP.json',dict(status='COMPLETE',short=short,n_per_m=n,rows=summaries,m_star=star,containing=contain,smallest=contain[0] if contain else None,largest=contain[-1] if contain else None,references=refs,seconds=CAPS[3]-remaining(d)))
    clock('3 checkpoint')
def stage4():
    d=begin(4);s=read('SWEEP.json')
    if s['short']:put('CONFIRM.json',dict(status='SKIPPED_COPY_DRIVEN',floor=8/401));clock('4 skipped checkpoint');return
    star=s['m_star'];i=GRID.index(star);neighbours=[GRID[i-1],GRID[i+1]] if 0<i<len(GRID)-1 else sorted([m for m in GRID if m!=star],key=lambda m:abs(GRID.index(m)-i))[:2]
    cells=[star,*neighbours,'full'];seeds=read('PROTOCOL.json')['seeds'];jobs=[]
    for cell,m in enumerate(cells):jobs += [dict(m=m,cell=cell,trial=t,detector=False) for t in seeds['confirm'][cell]]
    packets=generate('confirm',jobs,d);rows=[]
    for cell,m in enumerate(cells):
        a=[p['flatness'] for p in packets if p['cell']==cell];r=rank(a,155.447);r.update(cell=cell,m=m,corrected_p=min(1.,4*r['raw_p']));rows.append(r)
    sensitivity=generate('sensitivity',[dict(m=star,trial=t,dose=dose,detector=False) for dose in [.5,1.5] for t in seeds['sensitivity']],d)
    sens=[dict(nominal_membership=dose*.6,**quant([r['flatness'] for r in sensitivity if r['dose']==dose])) for dose in [.5,1.5]]
    put('CONFIRM.json',dict(status='COMPLETE',rows=rows,floor=8/401,m_star_compatible=rows[0]['corrected_p']>=.05,full_incompatible=rows[3]['corrected_p']<.05,sensitivity=sens,seconds=CAPS[4]-remaining(d)))
    clock('4 checkpoint')
if __name__=='__main__':
    command=sys.argv[1]
    if command=='freeze':freeze()
    else:
        try:
            if command=='stage1':stage1()
            elif command=='stage2':stage2()
            elif command=='stage3':stage3()
            elif command=='stage4':stage4()
            elif command=='clock':clock(' '.join(sys.argv[2:]))
            else:raise ValueError(command)
        except Exception as e:
            put('FAILURE_'+command+'.json',dict(utc=now().isoformat(),error=repr(e)));clock(command+' FAILURE checkpoint');raise
