"""Pre-registered deterministic Eye statistics and fixed synthetic comparisons."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, json, math, pathlib, subprocess, time
from collections import Counter
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu
import mixing_dial_confirmation_20261029 as old
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=pathlib.Path(os.environ.get('NOITA_DATA_ROOT',str(ROOT)))
OUT=ROOT/'results/transition_flatness_eye_rank_20261029'; GEN=OUT/'generated'
PREV=ROOT/'results/mixing_dial_confirmation_20261029'
START=dt.datetime.fromisoformat('2026-10-29T06:15:18+00:00')
CELLS=[4,8,16,'full']; OPEN=old.OPEN
NODE=old.NODE

def now():return dt.datetime.now(dt.timezone.utc)
def put(n,x):(OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(p):
    p=pathlib.Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json');e=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),awake_seconds=e,remaining_seconds=10800-e)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if e>=10800:raise RuntimeError('total time cap')
    return e

def begin(stage,cap):return time.monotonic()+min(cap,10800-clock(stage+' before')-600)
def check(deadline):
    if time.monotonic()>=deadline:raise RuntimeError('stage cap')
def verify():
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for p in read('PROTOCOL.json')['pins']:
        assert pin(ROOT/p['path'])==p,p['path']
def allocate(base,n,lang=None):
    if lang is None:return old.balanced(base,n)
    return [t for t in range(base,base+10000) if (t%9<3)==(lang=='en')][:n]
def feature(p):
    # T_b and EW_b reuse the exact frozen step76 code paths.
    z=old.features(p if 'repeat_mask' in p else dict(p,repeat_mask=[[False]*len(s) for s in p['S']]))
    counts=np.zeros((83,83),dtype=np.int64);n=0;diag=0
    for s,o,rm in zip(p['S'],OPEN,p.get('repeat_mask',[[False]*len(s) for s in p['S']])):
        for t in range(o,len(s)-1):
            if not rm[t] and not rm[t+1]:
                a,b=s[t:t+2];counts[a,b]+=1
    diag=int(np.trace(counts));off=counts[~np.eye(83,dtype=bool)];n=int(sum(off))
    return dict(T_b=z['transition'],T_bc=old.pearson(off),EW_b=z['EW'],pairs_b=sum(len(s)-o-1 for s,o in zip(p['S'],OPEN)),pairs_bc=n,diagonal_bc=diag,flatness=z['flatness'],b=z['b'],bc=z['bc'])
def independent(p):
    # Scalar counters + direct expected-count formula + scipy Spearman, no old helpers.
    S=p['S'];rm=p.get('repeat_mask',[[False]*len(s) for s in S]);out={};meta={}
    for name,clean in [('T_b',False),('T_bc',True)]:
        counts=Counter()
        for i,s in enumerate(S):
            for t in range(OPEN[i],len(s)-1):
                if not clean or not (rm[i][t] or rm[i][t+1]):
                    if s[t]!=s[t+1]:counts[s[t],s[t+1]]+=1
        N=sum(counts.values());expect=N/(83*82)
        out[name]=math.fsum((counts[a,b]-expect)**2/expect for a in range(83) for b in range(83) if a!=b) if N else None
    groups=[[0]*83,[0]*83]
    for i,s in enumerate(S):
        for t,v in enumerate(s):
            if t>=OPEN[i]:groups[i%2][v]+=1
    out['EW_b']=float(spearmanr(*groups).statistic)
    for k in ['flatness','b','bc']:
        counts=[0]*83
        for i,s in enumerate(S):
            for t,v in enumerate(s):
                if k=='flatness' or t>=OPEN[i] and (k=='b' or not rm[i][t]):counts[v]+=1
        N=sum(counts);expect=N/83
        out[k]=math.fsum((c-expect)**2/expect for c in counts)
    return out

def transition_only(p):
    # Also handles the predeclared unconstrained law: diagonal bins excluded from N.
    c=Counter((s[t],s[t+1]) for s,o in zip(p['S'],OPEN) for t in range(o,len(s)-1) if s[t]!=s[t+1]);n=sum(c.values())
    return (83*82*sum(x*x for x in c.values())-n*n)/n

def rank(a,x,mult=4):
    z=old.rank(a,x);z.update(corrected_p=min(1.,mult*z['raw_p']),compatible=mult*z['raw_p']>=.05,central90_compatible=z['central90'][0]<=x<=z['central90'][1]);return z

def packets(p):return [json.loads(s) for s in p.read_text().splitlines()]
def generate(name,jobs,deadline,prior=False):
    check(deadline);jp=GEN/(name+'_jobs.json');dest=GEN/(name+'_packets.jsonl');jp.write_text(json.dumps(jobs)+'\n')
    env=dict(os.environ,NOITA_DATA_ROOT=str(DATA),TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
    args=NODE+[str(ROOT/'scripts/mixing_dial_confirmation_20261029.cjs'),'generate',str(jp),str(dest),str(time.time()+deadline-time.monotonic())] if prior else NODE+[str(ROOT/'scripts/transition_flatness_eye_rank_20261029.cjs'),str(jp),str(dest),str(time.time()+deadline-time.monotonic())]
    with (GEN/(name+'.log')).open('w') as f:subprocess.run(args,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=max(.1,deadline-time.monotonic()),check=True)
    return packets(dest)

def freeze():
    OUT.mkdir(exist_ok=True)
    assert not (OUT/'PROTOCOL.json').exists(),'already frozen'
    for n in ['tmp','cache']:(GEN/n).mkdir(parents=True,exist_ok=True)
    if not (OUT/'CLOCK_BASE.json').exists():put('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='max UTC elapsed and persistent monotonic elapsed, including setup/closeout; owner says Mac never sleeps'))
    clock('Stage0 before freeze')
    prev=json.loads((PREV/'PROTOCOL.json').read_text());pins=prev['historical_pins']+[pin(ROOT/n) for n in ['scripts/mixing_dial_confirmation_20261029.py','scripts/mixing_dial_confirmation_20261029.cjs','scripts/mixing_dial_flatness_20261029.cjs','scripts/transition_flatness_eye_rank_20261029.py','scripts/transition_flatness_eye_rank_20261029.cjs','results/mixing_dial_confirmation_20261029/PROTOCOL.json','results/mixing_dial_confirmation_20261029/SECOND_ORDER.json','results/mixing_dial_confirmation_20261029/SECOND_PILOT.json']]
    arms=[]
    for i,name in enumerate(['no_copies','en_only','fi_only','second_half']):
        lang='en' if name=='en_only' else 'fi' if name=='fi_only' else None
        arms.append(dict(arm=name,language=lang or 'balanced EN/FI',pilot=[dict(m=m,trials=allocate(30100000+i*100000+j*10000,32,lang)) for j,m in enumerate([8,'full'])],full=[dict(m=m,trials=allocate(30600000+i*100000+j*10000,200,lang)) for j,m in enumerate([8,'full'])]))
    protocol=dict(task='Fixed transition flatness Eye ranks, step77',start_utc=START.isoformat(),frozen_utc=now().isoformat(),total_seconds=10800,stage_caps=[1200,1800,4500,1800],delivery_reserve=600,scope='No key search, Eye fit, decryption or parameter tuning; fixed statistics only. All9 Eye bodies previously exposed; new scalars have no heldout status.',features=dict(T_b='Reuse step76 features().transition: pooled ordered within-body adjacent labels; both endpoints t>=OPEN;83*82 offdiagonal bins; Pearson (6806*sum(count^2)-N^2)/N. Never bridge bodies or removed positions.',T_bc='Same statistic excluding any adjacent pair if either endpoint is in the union of opening mask and frozen-detector repeat endpoint mask. Eye uses passage_only nontrivial classes in frozen EYE_REPEAT_MAP, plants use their own step76 repeat_mask.',EW_b='Reuse step76 features().EW/rho_b: tied-midrank Spearman across83 pooled E vs W label-count bins after opening removal;E indices0,2,4,6,8;W1,3,5,7.',OPEN=OPEN,c1='values.slice(1), c0 excluded',controls='Reproduce exact historical155.4469328...,b110.904109589...,bc92.269005848... to1e-9 AND published3decimal values155.447,110.904,92.269.'),primary=dict(feature='T_b',cells=CELLS,n=400,rank='inclusive le/ge;raw=min(1,2*(1+min(le,ge))/(n+1));corrected=min(1,4*raw)',floor=8/401,reject='corrected_p<.05',compatible='corrected_p>=.05'),secondary='T_bc,EW_b same Bonferroni4 within feature;descriptive across features;also central90 sets/intersection separately.',stored_packets=dict(confirm='results/mixing_dial_confirmation_20261029/generated/confirm_packets.jsonl',pilot='results/mixing_dial_confirmation_20261029/generated/second_pilot_packets.jsonl',fallback='Regenerate exact frozen jobs from step76 PROTOCOL into own generated storage if absent. Verify all published transition/EW median+central90 values and pilot medians to1e-9 before Eye;any mismatch STOP.'),source_books=prev['source_books'],key=prev['key'],source_arms=arms,source_definitions=dict(no_copies='P.source(trial,0):no inserted motif copies;common manufactured opening tree and12%background substitutions kept. T_b still removes openings,identical to primary mask.',en_only='totalEye unchanged;only3pinnedENbooks;language-balance requirement intentionally inapplicable.',fi_only='totalEye unchanged;only6pinnedFIbooks;language-balance requirement intentionally inapplicable.',second_half='Same totalEye source,RNG and key laws;all background400char and motif windows sampled uniformly only within normalized text[floor(L/2):] of each pinned book;no newbooks.32adapter checks vs inherited source before truncation.'),source_rule='Pilot32/cell/arm (64per arm),MWtwo-sidedasymptoticcontinuity/ties p<.01 then independent200/cell/arm. Compare Eye T_b with raw inclusive two-sided rank p<.0125:rejected;otherwise compatible. SOURCE-ROBUST iff every completed arm matches Stage1 verdict for both8/full. A flip is SOURCE-SENSITIVE. Weak pilot -> TOO_WEAK and full skipped;allskipped -> robustness not established;pilot selection descriptive.',narrowing=dict(condition='any primary cell rejected',arms=[dict(m=m,trials=allocate(31100000+i*10000,200)) for i,m in enumerate([2,6,12,24])],rule='T_b only;raw ranks and central90 compatibility on ordered tested grid2,4,6,8,12,16,24,full. Discrete set and finite hull;full separate prior,not infinity. No extrapolation beyond grid.',bits='12*m approximation to log2(number of distinct products);rough upper encoding scale,not an entropy estimate;overlaps/cancellations/no-double conditioning reduce distinct counts;not recovered key information.',anomaly='Only if Eye outside all tested cells incl full central90:200balanced fresh totalEye plants under unconstrained full independent uniform83-permutations per letter,randomdeck,updatebeforeemit slot0,no no-double bank restrictions. Same offdiagonal statistic excludes diagonal pairs from N;report number of doubles. ANOMALY only,not family verdict.',anomaly_trials=allocate(31200000,200)),input_allowlist=['data/derived/messages.json [Stage1 only]','results/repeat_map_20261029/EYE_REPEAT_MAP.json passage_only [Stage1 only]','step76 named protocols,scalars,packets','9exactpinnedpublicbooks','namedimplementationdependencies'],owned_paths=['scripts/transition_flatness_eye_rank_20261029*','results/transition_flatness_eye_rank_20261029/','notes/TRANSITION_FLATNESS_EYE_RANK_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html'],pins=pins,stops='Any verification mismatch>1e-9 STOP before further research;generation failure stops affected stage,no replacement/tuning;preserve partials. No private fixture or broad scratch/results search.',workers='one single-thread compute child plus controller;no agents')
    for b in protocol['source_books']:
        path=DATA/b['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==b['sha256']
    put('PROTOCOL.json',protocol);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage0 frozen checkpoint')

def stage0():
    verify();deadline=START.timestamp()+1200-time.time()+time.monotonic();clock('Stage0 verification before');p=read('PROTOCOL.json');prev=json.loads((PREV/'PROTOCOL.json').read_text())
    paths={k:DATA/v for k,v in p['stored_packets'].items() if k in ['confirm','pilot']}
    groups={}
    for k,path in paths.items():
        if path.exists():groups[k]=packets(path)
        else:
            arms=[dict(cell=i,m=m,trials=t) for i,(m,t) in enumerate(zip(prev['cells'],prev['confirm_trials']))] if k=='confirm' else prev['pilot_trials']
            groups[k]=generate('regenerated_'+k,old.interleave(arms),deadline,True)
    rows=[dict(trial=x['trial'],m=x['m'],cell=x.get('cell'),**feature(x)) for x in groups['confirm']]
    assert len(rows)==1600 and all(sum(r['m']==m for r in rows)==400 for m in CELLS)
    checks=[]
    for e in json.loads((PREV/'SECOND_ORDER.json').read_text())['rows']:
        key={'transition':'T_b','EW':'EW_b'}[e['feature']];z=old.summary([r[key] for r in rows if r['m']==e['m']]);err=max(abs(z['median']-e['median']),*(abs(a-b) for a,b in zip(z['central90'],e['central90'])));assert err<=1e-9;checks.append(dict(m=e['m'],feature=key,error=err,**z))
    pilots=[dict(trial=x['trial'],m=x['m'],**feature(x)) for x in groups['pilot']]
    for e in json.loads((PREV/'SECOND_PILOT.json').read_text())['rows']:
        if e['feature'] not in ['transition','EW']:continue
        for m,k in [(2,'m2'),('full','full')]:
            key={'transition':'T_b','EW':'EW_b'}[e['feature']];s=old.summary([r[key] for r in pilots if r['m']==m]);err=abs(s['median']-e[k]['median']);assert err<=1e-9;checks.append(dict(pilot=True,m=m,feature=key,error=err,**s))
    (GEN/'stored_statistics.json').write_text(json.dumps(rows)+'\n');(GEN/'pilot_statistics.json').write_text(json.dumps(pilots)+'\n')
    put('STORED_VALIDATION.json',dict(status='PASS',plants=1600,pilot_plants=len(pilots),published_summary_checks=checks,packets=[pin(paths[k]) for k in paths if paths[k].exists()]))
    check(deadline);clock('Stage0 checkpoint PASS')

def stage1():
    verify();assert read('STORED_VALIDATION.json')['status']=='PASS';deadline=begin('Stage1',1800)
    data=json.loads((ROOT/'data/derived/messages.json').read_text())['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];S=[data[n]['values'][1:] for n in names]
    rm=[[False]*len(s) for s in S];mapping=json.loads((ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json').read_text())['passage_only']['classes']
    for c in mapping:
        if len(c)>1:
            for n in c:rm[n['body']][n['position']]=True
    p=dict(S=S,repeat_mask=rm);a=feature(p);b=independent(p);errs={k:abs(a[k]-b[k]) for k in b};assert max(errs.values())<=1e-9,errs
    prior=json.loads((ROOT/'results/mixing_dial_flatness_20261029/STAGE1.json').read_text())['eye']
    # Prior shape is inspected as scalar metadata, never substitute target arrays.
    control={k:prior[k] for k in ['flatness','b','bc']}
    for k in control:assert abs(a[k]-control[k])<=1e-9,(k,a[k],control[k])
    assert [round(a[k],3) for k in ['flatness','b','bc']]==[155.447,110.904,92.269]
    put('EYE_SCALARS.json',dict(status='PASS',values=a,independent_values=b,absolute_errors=errs,controls=control,lengths=list(map(len,S)),opening_positions=sum(OPEN),repeat_positions=sum(map(sum,rm)),bc_kept=sum(len(s)-o-sum(r[o:]) for s,o,r in zip(S,OPEN,rm)),scope='Once-only fixed feature computation + independent verification;no fit,decryption,parameter tuning.'))
    rows=json.loads((GEN/'stored_statistics.json').read_text());out=[]
    for key in ['T_b','T_bc','EW_b']:
        for m in CELLS:out.append(dict(feature=key,m=m,**rank([r[key] for r in rows if r['m']==m],a[key])))
    compat={k:[r['m'] for r in out if r['feature']==k and r['compatible']] for k in ['T_b','T_bc','EW_b']};central={k:[r['m'] for r in out if r['feature']==k and r['central90_compatible']] for k in compat}
    pilots=json.loads((GEN/'pilot_statistics.json').read_text());pr=[dict(feature=k,m=m,**rank([r[k] for r in pilots if r['m']==m],a[k],1)) for k in compat for m in [2,'full']]
    put('RANKS.json',dict(status='COMPLETE',rows=out,compatible=compat,intersection=[m for m in CELLS if all(m in v for v in compat.values())],central90_compatible=central,central90_intersection=[m for m in CELLS if all(m in v for v in central.values())],pilot_descriptive=pr,primary_rejected=[r['m'] for r in out if r['feature']=='T_b' and not r['compatible']]))
    (GEN/'eye_packet.json').write_text(json.dumps(p)+'\n');check(deadline);clock('Stage1 checkpoint PASS');print(json.dumps(dict(eye=a,compatible=compat,primary_p={str(r['m']):r['corrected_p'] for r in out if r['feature']=='T_b'})),flush=True)

def stage2():
    verify();assert read('RANKS.json')['status']=='COMPLETE';deadline=begin('Stage2',4500);eye=read('EYE_SCALARS.json')['values']['T_b'];results=[];seen=set()
    for arm in read('PROTOCOL.json')['source_arms']:
        clock('Stage2 '+arm['arm']+' pilot before');jobs=old.interleave([dict(arm=arm['arm'],**r) for r in arm['pilot']]);pp=generate(arm['arm']+'_pilot',jobs,deadline)
        vals={m:[transition_only(p) for p in pp if p['m']==m] for m in [8,'full']};pv=float(mannwhitneyu(vals[8],vals['full'],alternative='two-sided',method='asymptotic',use_continuity=True).pvalue)
        result=dict(arm=arm['arm'],pilot_p=pv,pilot=[dict(m=m,**old.summary(v)) for m,v in vals.items()],status='TOO_WEAK',full_n=0)
        if pv<.01:
            clock('Stage2 '+arm['arm']+' full before');jobs=old.interleave([dict(arm=arm['arm'],**r) for r in arm['full']]);pp+=generate(arm['arm']+'_full',jobs,deadline);full=pp[64:];rr=[]
            for m in [8,'full']:
                group=[p for p in full if p['m']==m];r=rank([transition_only(p) for p in group],eye,1);rejected=r['raw_p']<.0125;primary=next(x for x in read('RANKS.json')['rows'] if x['feature']=='T_b' and x['m']==m);rr.append(dict(m=m,**r,rejected_at_0125=rejected,stage1_rejected=not primary['compatible'],same_verdict=rejected==(not primary['compatible']),languages=dict(Counter(p['book']['language'] for p in group)),books=dict(Counter(str(p['book']['id']) for p in group))))
            result.update(status='SOURCE-ROBUST' if all(r['same_verdict'] for r in rr) else 'SOURCE-SENSITIVE',full_n=400,rows=rr)
        assert not seen.intersection(p['trial'] for p in pp);seen.update(p['trial'] for p in pp)
        result['packet_count']=len(pp);result['unique_key_hashes']=len({p['key_hash'] for p in pp});assert result['unique_key_hashes']==len(pp)
        results.append(result);put('SOURCE_ARMS.json',dict(status='IN_PROGRESS',arms=results));clock('Stage2 '+arm['arm']+' checkpoint')
    completed=[r for r in results if r['full_n']];put('SOURCE_ARMS.json',dict(status='COMPLETE',arms=results,overall='SOURCE-SENSITIVE' if any(r['status']=='SOURCE-SENSITIVE' for r in completed) else 'SOURCE-ROBUST' if completed else 'NOT_ESTABLISHED',completed_arms=len(completed),skipped_arms=[r['arm'] for r in results if not r['full_n']],plants=len(seen)));clock('Stage2 checkpoint')

def stage3():
    verify();deadline=begin('Stage3',1800)
    if not read('RANKS.json')['primary_rejected']:
        put('NARROWING.json',dict(status='NOT_RUN_NO_PRIMARY_REJECTION'));clock('Stage3 skipped checkpoint');return
    arms=read('PROTOCOL.json')['narrowing']['arms'];pp=generate('narrowing',old.interleave(arms),deadline);eye=read('EYE_SCALARS.json')['values']['T_b'];rr=[]
    for m in [2,6,12,24]:rr.append(dict(m=m,source='fresh n200',**rank([transition_only(p) for p in pp if p['m']==m],eye,1)))
    for r in read('RANKS.json')['rows']:
        if r['feature']=='T_b':rr.append(dict(r,source='stored n400'))
    order=[2,4,6,8,12,16,24,'full'];rr.sort(key=lambda r:order.index(r['m']));compatible=[r['m'] for r in rr if r['central90_compatible']];finite=[m for m in compatible if m!='full'];result=dict(status='COMPLETE',rows=rr,central90_compatible=compatible,finite_interval=[min(finite),max(finite)] if finite else None,approx_bits=[12*min(finite),12*max(finite)] if finite else None,bits_rule=read('PROTOCOL.json')['narrowing']['bits'],full_separate_prior=True)
    if not compatible:
        clock('Stage3 anomaly check before');plants=generate('unconstrained_full',[dict(trial=t,m='full',unconstrained=True) for t in read('PROTOCOL.json')['narrowing']['anomaly_trials']],deadline);doubles=sum(sum(a==b for a,b in zip(s,s[1:])) for p in plants for s in p['S']);result['anomaly']=dict(label='ANOMALY,not family verdict',law='unconstrained independent uniform per-letter83permutations',diagonal_pairs_all_positions=doubles,**rank([transition_only(p) for p in plants],eye,1))
    put('NARROWING.json',result);clock('Stage3 checkpoint')

if __name__=='__main__':
    command=sys.argv[1]
    try:globals()[command]()
    except Exception as e:
        if OUT.exists():put('FAILURE_'+command+'.json',dict(utc=now().isoformat(),error=repr(e)));clock(command+' FAILURE checkpoint')
        raise
