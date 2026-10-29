"""Independent matched-dose scorer. Never imports historical scoring/lookup code."""
import os
for _name in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'UV_THREADPOOL_SIZE']:
    os.environ[_name] = '1'
import sys
sys.dont_write_bytecode = True
import concurrent.futures, datetime as dt, hashlib, itertools, json, math, pathlib, subprocess, time
import numpy as np
from scipy.stats import mannwhitneyu

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/matched_dose_redteam_20261029'
GEN = OUT / 'generated'
OLD = ROOT / 'results/matched_dose_ratios_20261029'
START = dt.datetime.fromisoformat('2026-10-29T05:23:31+00:00')
NAMES = ['pure_rotation', 'cycle83_anchor_site', 'cycle83_swap1_100', 'cycle83_cycle3_50', 'nonabelian_letter_permutations']
FEATURES = ['log1p_closures_per_passage', 'log1p_relations_per_passage', 'off_overlap_agree_share', 'extras_per_passage', 'max_offsets']
NODE = ['node', '--single-threaded', '--no-concurrent-recompilation', '--no-concurrent-marking', '--no-concurrent-sweeping', '--v8-pool-size=1']
ENV = dict(os.environ, TMPDIR=str(GEN / 'tmp'), XDG_CACHE_HOME=str(GEN / 'cache'), PYTHONDONTWRITEBYTECODE='1')
def now(): return dt.datetime.now(dt.timezone.utc)
def put(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')
def read(name): return json.loads((OUT / name).read_text())
def pin(path):
    p = ROOT / path
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b = read('CLOCK_BASE.json')
    elapsed = max((now()-START).total_seconds(), b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row = dict(stage=stage, utc=now().isoformat(), awake_seconds=elapsed, remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    if elapsed >= 10800: raise RuntimeError('three-hour cap reached')
    return elapsed
def trials(base, n):
    en, fi = [], []
    for t in range(base, base+10000):
        a = en if t%9 < 3 else fi
        if len(a) < n//2: a.append(t)
        if len(en)+len(fi) == n: return en+fi
    raise AssertionError('trial enumeration')
def freeze():
    OUT.mkdir(exist_ok=False)
    for d in ['tmp', 'cache', 'logs', 'build']: (GEN/d).mkdir(parents=True)
    put('CLOCK_BASE.json', dict(start_utc=START.isoformat(), monotonic_ns=time.monotonic_ns(), initial_seconds=(now()-START).total_seconds(), rule='Charge max(UTC elapsed, persistent monotonic elapsed plus initial charge); never-sleep Mac; delivery included.'))
    clock('0 freeze before')
    books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    audit=[]
    for b in books:
        p=pin(b['path']); assert p['sha256']==b['sha256'] and p['bytes']==b['bytes']; audit.append(p)
    put('SOURCE_AUDIT.json', dict(books=books, verified=audit))
    historical=['AGENTS.md','scripts/isomorph_selection_matched_20261028.cjs','scripts/repetition_counter_20261029.cpp','scripts/repeat_map_redteam_synthetic_20261029.cjs','scripts/repetition_structure_20261029.cjs','scripts/fingerprint_catalogue_20261029.cjs','scripts/family_discrimination_20261027.cjs','scripts/related_text_models_20261025.cjs','scripts/idea_marathon_5_20261028.cjs','results/matched_dose_ratios_20261029/PROTOCOL.json','results/matched_dose_ratios_20261029/generated/MAIN_PACKETS.jsonl','results/matched_dose_ratios_20261029/generated/MAIN_RAW.json','results/matched_dose_ratios_20261029/generated/POWER_RAW.json','results/matched_dose_ratios_20261029/EYE_LOOKUP.json']
    put('PROTOCOL.json', dict(task='Matched-dose independent red-team and flatness', start_utc=START.isoformat(), frozen_utc=now().isoformat(), cap_seconds=10800, stage_caps_seconds=[1200,3600,900,2400,600], closeout_reserve_seconds=600,
        cells=[dict(mi=i,name=n,structure='R1',dose=.6) for i,n in enumerate(NAMES)],
        source=dict(primary='Unchanged step68 eyeVariant; manufactured opening tree,12% background edits; motif capped30, four forced copies in bodies1/2 at lags30/35, remaining R1p.6 copies retained.', books=books, balanced='64 EN/64 FI main and8/8 reference per cell; all9 books; source/key trials paired across cells; with replacement; no unseen-corpus claim.', companion='Additionally fixed128+16 per cell under original step66 R1p.6, paired trials/keys. Diagnostic isolates source-law change; no extra selected hypothesis or primary verdict.'),
        seeds=dict(main=trials(27000000,128),reference=trials(27100000,16),packing=list(range(27200000,27200200)),sensitivity=trials(27300000,64),bootstrap=20261029052331, namespaces='27,000,000..27,399,999, disjoint from step66 6.6..7.0million; step68 9.24..9.28million; step72 15.0million; step73 16.0..16.2million. Inherited source/phrase/key RNG formulas, fresh trial arguments; no historical plants regenerated in fresh namespace.'),
        features=FEATURES, passage_definition='Frozen step58 canonical cross-body detector; remove c0 only in historical input construction (S already c1), cut longest prefix in earlier body for detector only; >=24,strength>=3,literal<=25%; extras exclude exact five A-E coordinates; max distinct offsets in any body pair.',
        counter=dict(reuse='scripts/repetition_counter_20261029.cpp unchanged; H sorted i,j,start,other_start to historical native order',cycle_length=8,seconds=120,nodes=2000000000,above='Stop at1381closures or2381relations; both ratio features +infinity, off-share interval[0,1]; keep every ABOVE.',caps='Any missing/invalid measurement makes formal compatibility unavailable; >25% cap rate additionally marks cell censored; no dropped observations.'),
        scoring=dict(denominator='max(1,passages)',interval='off-agree/(agree+fail); [0,1] if undefined or ABOVE',feature_depth='q_j=min(1,2*min((1+#ref lower<=query upper)/17,(1+#ref upper>=query lower)/17)); inclusive conservative interval support.',joint='T=-sum log(q_j);128 calibration T against16 fixed reference plants; p=(1+#cal T>=Eye T)/129. Independent implementation compares exact integer products of the five q numerators, preserving mathematical ties.',compatibility='p>=.05; finite-grid union p=max(cell p), intersection-union rule, no five-cell Bonferroni on joint confidence set; no simultaneous exclusions.',bootstrap='4096 percentile95% stratified EN/FI resamples, fixed reference primary plus two-sample reference/main sensitivity. Source trials as clusters; paired across cells. Conditional on these9books and sampler, no general family interval.'),
        crosscheck=dict(packets='First16 saved main R1 packets per cell by trial;80 total; require every raw count/status and all5 interval features exactly equal. Also reproduce historical five joint pvalues from all saved128main+16power-reference rows without importing scoring modules.',failure='Any discrepancy is saved with cause before fresh generation. If scientific definition cannot be reconciled without changing frozen rules, no fresh formal lookup; complete remaining independent flatness stages if possible. Numerical tie discrepancies retained separately, never quietly retuned.'),
        eye=dict(vector=dict(passages=18,extras=13,max_offsets=4,closures=69,relations=119,off_agree=17,off_fail=59),flatness_published=155.447,access='No raw Eye input, maps, keys or text. Seven published scalars already in task/notes; Stage3 read only observed.flatness from named marathon6 EYE_FINGERPRINT.json. No other fields extracted or raw input hashed.'),
        flatness=dict(definition='For each packet pool every symbol in all9c1 bodies (N=1027), INCLUDING shared openings; c0 absent. 83bins n_b, expected N/83; X2=sum_b(n_b-N/83)^2/(N/83). No prefix trimming, no per-body sum. Same formula for plaintext token IDs, unused83-A bins included; naming invariant.',pilot='First8EN+8FI MAIN trials per cell. Two-sided asymptotic Mann-Whitney with ties and continuity correction, Bonferroni10 pairs; OR published155.447 outside empirical central90% of any cell. Otherwise stop Stage3: too weak to tell at16.',quantiles='Inverse empirical CDF ceil(p*n)-1; lower median at even n. Central90% [q.05,q.95], central98%[q.01,q.99].',study='All128main+16reference per cell; inclusive low/high ranks; two-sided add-one p=min(1,2*(1+min(#<=Eye,#>=Eye))/145), Bonferroni5; min corrected p10/145=.0689655. Descriptive central98% rule cannot be called a corrected5% rejection.',sensitivity='Cycle3 and full_xgak:64paired fresh plants at nominal R1membership .3/.9 (dose*.5/*1.5), retaining forced four-copy core, plus64 atp.6 with source spaces removed BEFORE window/motif draw and source alphabet formation; fixed lengths/opening tree. Thus nominal membership multiplier, not exact total-copy multiplier; report actual copies. No factorial no-space/dose interaction claimed.',packing='Before sensitivity encryption200source plans per arm, geometry/copy/prefix checks. Require200/200 fit; otherwise affected arm blocked, no replacement or robust verdict.',interpretation='Flatness-incompatible iff Eye outside central98% at nominal1.0 AND both other nominal doses. Only cycle3/full_xgak have dose sensitivity; other3 robust status untested. No-space descriptive sensitivity. Combined survives iff primary joint compatible and not robust flatness-incompatible; missing robustness explicit.'),
        replication='Task criterion: primary eye-shaped cycle3/full_xgak p>=.05 and anchor/swap1/rotation p<.05. Any flip headline, qualified by changed source and balanced languages; companion separates source effect.',
        stops=['All stage caps and total10800s include waits; clock before/after each stage; preserve600s delivery reserve.','No questions, no subagents, no synthetic search extension or score/source tuning.','Crosscheck scientific mismatch stops formal fresh joint until cause documented; unreconciled=>unavailable.','Flatness pilot failure stops Stage3, not housekeeping.','Packing failure blocks sensitivity arm and robust label.','No Eye fitting or recovery; no owner-gate credit or Tier2.','Repository-local writes only, max2 compute workers plus waiting controller, all pools1; stop owned children; preserve all historical pins.'],
        historical_pins=[pin(f) for f in historical], owned_paths=['scripts/matched_dose_redteam_20261029.py','scripts/matched_dose_redteam_20261029.cjs','scripts/matched_dose_redteam_closeout_20261029.py','results/matched_dose_redteam_20261029/','notes/MATCHED_DOSE_REDTEAM_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map build products']))
    put('PROTOCOL_SHA.json',dict(protocol=pin(OUT/'PROTOCOL.json'), sealed_utc=now().isoformat(), plants_generated=0))
    (OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'  PROTOCOL.json\n')
    clock('0 freeze checkpoint')
def verify():
    f=read('PROTOCOL_SHA.json')['protocol']; assert pin(f['path'])==f
    for f in read('PROTOCOL.json')['historical_pins']: assert pin(f['path'])==f, f['path']
def bounds(row):
    c=row['counter']; assert c['status'] in ['ok','ABOVE']
    d=max(1,row['passages'])
    if c['status']=='ABOVE': ratio=[math.inf,math.inf]
    else: ratio=[math.log1p(c['closures']/d), math.log1p(c['relations']/d)]
    n=c['off_agree']+c['off_fail']
    share=(c['off_agree']/n) if n else 0.
    a=ratio+[share,row['extras']/d,row['max_offsets']]; b=a.copy()
    if not n or c['status']=='ABOVE': a[2],b[2]=0.,1.
    return a,b
def support_products(ref, rows):
    """Exact q numerator products; denominator (len(ref)+1)**5 cancels."""
    rlo=np.array([bounds(r)[0] for r in ref]); rhi=np.array([bounds(r)[1] for r in ref])
    lo=np.array([bounds(r)[0] for r in rows]); hi=np.array([bounds(r)[1] for r in rows])
    low=(rlo[None,:,:]<=hi[:,None,:]).sum(axis=1)+1
    high=(rhi[None,:,:]>=lo[:,None,:]).sum(axis=1)+1
    numer=np.minimum(len(ref)+1,2*np.minimum(low,high))
    return np.prod(numer,axis=1,dtype=np.int64),numer
def eye_row():
    e=read('PROTOCOL.json')['eye']['vector']
    return dict(status='ok',passages=e['passages'],extras=e['extras'],max_offsets=e['max_offsets'],counter=dict(status='ok',**{k:e[k] for k in ['closures','relations','off_agree','off_fail']}))
def lookup(ref,cal,query):
    a,_=support_products(ref,cal); b,n= support_products(ref,[query]); count=int((a<=b[0]).sum())
    return dict(p=(count+1)/(len(cal)+1),count=count,compatible=(count+1)/(len(cal)+1)>=.05,eye_support_product=int(b[0]),eye_depths=(n[0]/(len(ref)+1)).tolist(),eye_T=float(-np.log(n[0]/(len(ref)+1)).sum()),cal_products=a.tolist())
def run_node(mode, jobs=None):
    args=NODE+[str(ROOT/'scripts/matched_dose_redteam_20261029.cjs'),mode]
    if jobs is not None:
        spec=GEN/(mode+'_jobs.json'); spec.write_text(json.dumps(jobs)); args.append(str(spec))
    with (GEN/'logs'/f'{mode}.log').open('w') as log:
        subprocess.run(args,cwd=ROOT,env=ENV,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=600)
    return [json.loads(s) for s in (GEN/(mode+'_packets.jsonl')).read_text().splitlines()] if jobs is not None else None
def counter_input(p):
    h=p['H']; lines=[f"9 {len(h)}"]+[str(len(s))+' '+' '.join(map(str,s)) for s in p['S']]
    for x in h:
        lines.append(' '.join(map(str,[x['i'],x['j'],x['start'],x['end'],x['offset'],int(x['ae']),len(x['arrows']),*itertools.chain.from_iterable(x['arrows'])])))
    return '\n'.join(lines)+'\n'
def measure(p):
    cp=subprocess.run([str(GEN/'build/counter'),'120','2000000000','8','above'],input=counter_input(p),text=True,capture_output=True,env=ENV,timeout=125)
    c=json.loads(cp.stdout); assert cp.returncode==0 and c['status'] in ['ok','ABOVE'],c
    return {**{k:v for k,v in p.items() if k not in ['S','H','pt','events']},'counter':c}
def measure_all(packets, name, deadline):
    out=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool, (GEN/(name+'_rows.jsonl')).open('x') as f:
        # Two Python worker threads and at most two single-thread native children.
        for row in pool.map(measure,packets):
            f.write(json.dumps(row)+'\n');f.flush();out.append(row)
            if len(out)%100==0: print(json.dumps(dict(measured=len(out),cohort=name)),flush=True)
            if time.monotonic()>deadline: raise RuntimeError('stage deadline')
    return out
def encode_bounds(row):
    a,b=bounds(row)
    return [[x if math.isfinite(x) else 'Infinity' for x in c] for c in [a,b]]
def bootstrap(ref,cal,q,seed):
    rng=np.random.default_rng(seed); strata=lambda a:[np.array([i for i,r in enumerate(a) if r['book']['language']==lang]) for lang in ['en','fi']]
    rs,cs=strata(ref),strata(cal); values=[];fixed=[]
    old_products,_=support_products(ref,cal); eye_product=support_products(ref,[q])[0][0]
    # Aggregate feature arrays once; resampled references keep identical interval rules.
    rlo=np.array([bounds(r)[0] for r in ref]);rhi=np.array([bounds(r)[1] for r in ref]);allrows=cal+[q]
    lo=np.array([bounds(r)[0] for r in allrows]);hi=np.array([bounds(r)[1] for r in allrows])
    for _ in range(4096):
        ix=np.concatenate([rng.choice(s,len(s),replace=True) for s in cs]); ir=np.concatenate([rng.choice(s,len(s),replace=True) for s in rs])
        fixed.append((1+int((old_products[ix]<=eye_product).sum()))/129)
        left=(rlo[ir][None,:,:]<=hi[:,None,:]).sum(axis=1)+1;right=(rhi[ir][None,:,:]>=lo[:,None,:]).sum(axis=1)+1
        product=np.prod(np.minimum(17,2*np.minimum(left,right)),axis=1,dtype=np.int64)
        values.append((1+int((product[ix]<=product[-1]).sum()))/129)
    return dict(n=4096,fixed_reference95=np.quantile(fixed,[.025,.975]).tolist(),resampled_reference95=np.quantile(values,[.025,.975]).tolist(),scope='Conditional9book language-stratified trial bootstrap; primary fixed reference; second interval includes reference Monte Carlo variability.')
def stage1():
    verify();begin=clock('1 before independent crosscheck');deadline=time.monotonic()+3600
    seal=[pin('scripts/matched_dose_redteam_20261029.py'),pin('scripts/matched_dose_redteam_20261029.cjs')]
    put('IMPLEMENTATION_SEAL.json',dict(utc=now().isoformat(),code=seal,imports='No step66 scoring or lookup modules; reuse only source/encoders, frozen step58 detector, unchanged C++ counter. Historical scoring source read to confirm specification; independent implementation, not clean-room. Exact integer support product removes float tie ordering.'))
    subprocess.run(['clang++','-O3','-std=c++17','scripts/repetition_counter_20261029.cpp','-o',str(GEN/'build/counter')],env=ENV,check=True,capture_output=True,text=True,timeout=60)
    manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files']
    for name in ['MAIN_PACKETS.jsonl','MAIN_RAW.json','POWER_RAW.json']:
        p=pin(OLD/'generated'/name); assert next(x for x in manifest if x['path']==p['path'])==p
    saved=[json.loads(s) for s in (OLD/'generated/MAIN_PACKETS.jsonl').read_text().splitlines()]
    selected=[]
    for mi in range(5): selected += sorted([r for r in saved if r['mi']==mi and r['structure']=='R1'],key=lambda r:r['trial'])[:16]
    (GEN/'crosscheck_jobs.json').write_text(json.dumps(selected))
    pp=run_node('crosscheck',selected); rr=measure_all(pp,'crosscheck',deadline)
    old=json.loads((OLD/'generated/MAIN_RAW.json').read_text());gold={(r['mi'],r['trial']):r for r in old if r['structure']=='R1'}
    checks=[]
    for r in rr:
        g=gold[r['mi'],r['trial']]; diff=[]
        for key in ['passages','extras','max_offsets']:
            if r[key]!=g[key]:diff.append([key,r[key],g[key]])
        for key in ['status','closures','relations','closures_ge24','off_agree','off_fail','timed_agree','timed_fail','relation_opportunities','nodes']:
            if r['counter'][key]!=g['counter'][key]:diff.append(['counter.'+key,r['counter'][key],g['counter'][key]])
        if bounds(r)!=bounds(g):diff.append(['feature_intervals',encode_bounds(r),encode_bounds(g)])
        checks.append(dict(mi=r['mi'],trial=r['trial'],exact=not diff,differences=diff,features=encode_bounds(r)))
    power=json.loads((OLD/'generated/POWER_RAW.json').read_text());published=json.loads((OLD/'EYE_LOOKUP.json').read_text())
    # Schema discovery stays local to the named historical receipt.
    put('CROSSCHECK.json',dict(n=len(checks),exact=sum(x['exact'] for x in checks),all_exact=all(x['exact'] for x in checks),checks=checks,checkpoint_seconds=clock('1 crosscheck checkpoint')))
    if not all(x['exact'] for x in checks): raise RuntimeError('Crosscheck discrepancy: diagnose saved receipt before new generation')
    hist=[]
    for mi in range(5):
        ref=sorted([r for r in power if r['mi']==mi and r['structure']=='R1'],key=lambda r:r['trial'])[:16]
        cal=sorted([r for r in old if r['mi']==mi and r['structure']=='R1'],key=lambda r:r['trial'])
        hist.append(dict(mi=mi,name=NAMES[mi],**lookup(ref,cal,eye_row())))
    put('HISTORICAL_JOINT_REBUILD.json',dict(rows=hist,receipt_schema=list(published) if isinstance(published,dict) else 'list',note='Independently computed exact-tie scores; compare published pvalues in final table.'))
    clock('1 before fresh generation')
    protocol=read('PROTOCOL.json'); jobs=[]
    for law in ['eye','original']:
        for mi in range(5):
            for split in ['reference','main']:
                for trial in protocol['seeds'][split]: jobs.append(dict(law=law,mi=mi,trial=trial,split=split,dose=1.,no_spaces=False))
    packets=run_node('fresh',jobs); rows=measure_all(packets,'fresh',deadline)
    summaries=[]
    for law in ['eye','original']:
        for mi in range(5):
            group=[r for r in rows if r['law']==law and r['mi']==mi]
            ref=[r for r in group if r['split']=='reference']; cal=[r for r in group if r['split']=='main']
            result=lookup(ref,cal,eye_row()); result['bootstrap']=bootstrap(ref,cal,eye_row(),20261029052331)
            summaries.append(dict(law=law,mi=mi,name=NAMES[mi],n=len(group),reference=len(ref),main=len(cal),languages={l:sum(r['book']['language']==l for r in cal) for l in ['en','fi']},books=sorted({r['book']['id'] for r in group}),above=sum(r['counter']['status']=='ABOVE' for r in group),caps=0,**result))
    put('JOINT.json',dict(rows=summaries,union_primary=max(r['p'] for r in summaries if r['law']=='eye'),union_companion=max(r['p'] for r in summaries if r['law']=='original'),checkpoint_seconds=clock('1 independent scoring checkpoint'),stage_seconds=clock('1 complete')-begin))
def load_rows(): return [json.loads(s) for s in (GEN/'fresh_rows.jsonl').read_text().splitlines()]
def summary(vals):
    a=np.sort(np.array(vals)); n=len(a)
    def quant(p):return float(a[max(0,math.ceil(p*n)-1)])
    return dict(n=n,median=quant(.5),central90=[quant(.05),quant(.95)],central98=[quant(.01),quant(.99)],minimum=float(a[0]),maximum=float(a[-1]))
def stage2():
    verify();begin=clock('2 before flatness pilot');rows=load_rows();tables=[]; groups=[]
    main=read('PROTOCOL.json')['seeds']['main']; selected=set(main[:8]+main[64:72])
    for mi in range(5):
        vals=[r['flatness'] for r in rows if r['law']=='eye' and r['mi']==mi and r['split']=='main' and r['trial'] in selected]
        assert len(vals)==16; s=summary(vals);s.update(mi=mi,name=NAMES[mi],eye_outside90=not s['central90'][0]<=155.447<=s['central90'][1]);tables.append(s);groups.append(vals)
    pairs=[]
    for i,j in itertools.combinations(range(5),2):
        r=mannwhitneyu(groups[i],groups[j],alternative='two-sided',method='asymptotic',use_continuity=True)
        pairs.append(dict(i=i,j=j,U=float(r.statistic),p=float(r.pvalue),corrected_p=min(1.,10*float(r.pvalue))))
    gate=any(r['corrected_p']<.05 for r in pairs) or any(r['eye_outside90'] for r in tables)
    put('FLATNESS_PILOT.json',dict(rows=tables,pairs=pairs,pass_gate=gate,result='PASS' if gate else 'too weak to tell at16',checkpoint_seconds=clock('2 flatness pilot checkpoint'),stage_seconds=clock('2 complete')-begin))
def flat_compare(vals, eye):
    s=summary(vals);low=sum(x<=eye for x in vals);high=sum(x>=eye for x in vals);p=min(1.,2*(1+min(low,high))/(len(vals)+1))
    return dict(**s,eye=eye,rank_le=low,rank_ge=high,two_sided_p=p,bonferroni5_p=min(1.,5*p),outside98=not s['central98'][0]<=eye<=s['central98'][1])
def stage3():
    verify();begin=clock('3 before flatness study')
    if not read('FLATNESS_PILOT.json')['pass_gate']:
        put('FLATNESS.json',dict(status='NOT_RUN',reason='too weak to tell at16'));clock('3 skipped checkpoint');return
    # Sole named scalar lookup, no Eye ciphertext, maps, or other observed fields extracted.
    source=ROOT/'results/idea_marathon_6_20261029/EYE_FINGERPRINT.json'
    value=json.loads(source.read_text())['observed']['flatness']
    put('EYE_SCALAR_READ.json',dict(utc=now().isoformat(),source=str(source.relative_to(ROOT)),field='observed.flatness',value=value,raw_eye_reads=0,scope='Only published pooled scalar extracted; no raw hashing or fitting.'))
    rows=load_rows();table=[]
    for law in ['eye','original']:
        for mi in range(5):
            group=[r for r in rows if r['law']==law and r['mi']==mi]
            table.append(dict(law=law,mi=mi,name=NAMES[mi],cipher=flat_compare([r['flatness'] for r in group],value),plaintext=summary([r['plaintext_flatness'] for r in group]),mean_copies=float(np.mean([r['copy_count'] for r in group]))))
    run_node('packing');packing=read('PACKING.json');sensitivity=[]
    eligible={r['arm'] for r in packing['rows'] if r['fit']==200}
    specs=[]
    for arm,dose,ns in [('half',.5,False),('onehalf',1.5,False),('no_spaces',1.,True)]:
        if arm in eligible:
            for mi in [3,4]:
                for trial in read('PROTOCOL.json')['seeds']['sensitivity']: specs.append(dict(law='eye',mi=mi,trial=trial,split='sensitivity',arm=arm,dose=dose,no_spaces=ns))
    # Sensitivity requires no detector/counter: pooled counts only, with full physical roundtrip.
    pp=run_node('sensitivity',specs)
    for arm,dose,ns in [('half',.5,False),('onehalf',1.5,False),('no_spaces',1.,True)]:
        for mi in [3,4]:
            group=[r for r in pp if r['mi']==mi and r['arm']==arm]
            if not group:sensitivity.append(dict(arm=arm,mi=mi,status='BLOCKED_PACKING'));continue
            assert len(group)==64
            sensitivity.append(dict(arm=arm,mi=mi,name=NAMES[mi],dose=dose,no_spaces=ns,cipher=flat_compare([r['flatness'] for r in group],value),plaintext=summary([r['plaintext_flatness'] for r in group]),mean_copies=float(np.mean([r['copy_count'] for r in group])),copy_range=[min(r['copy_count'] for r in group),max(r['copy_count'] for r in group)],books=sorted({r['book']['id'] for r in group}),roundtrips=len(group),space_tokens=sum(r['space_count'] for r in group)))
    robust=[]
    for mi in range(5):
        base=next(r for r in table if r['law']=='eye' and r['mi']==mi)
        arms=[r for r in sensitivity if r['mi']==mi and r.get('arm') in ['half','onehalf'] and 'cipher' in r]
        status='UNTESTED' if mi not in [3,4] else 'BLOCKED' if len(arms)!=2 else 'INCOMPATIBLE' if base['cipher']['outside98'] and all(r['cipher']['outside98'] for r in arms) else 'NOT_INCOMPATIBLE'
        robust.append(dict(mi=mi,name=NAMES[mi],flatness_status=status))
    put('FLATNESS.json',dict(status='COMPLETE',eye=value,rows=table,sensitivity=sensitivity,robust=robust,smallest_corrected_p=10/145,sensitivity_smallest_corrected_p=10/65,checkpoint_seconds=clock('3 flatness study checkpoint'),stage_seconds=clock('3 complete')-begin))
def stage4():
    verify();begin=clock('4 before combined verdict');j=read('JOINT.json');f=read('FLATNESS.json');old=read('HISTORICAL_JOINT_REBUILD.json')['rows'];result=[]
    for mi in range(5):
        a=next(r for r in j['rows'] if r['mi']==mi and r['law']=='eye'); companion=next(r for r in j['rows'] if r['mi']==mi and r['law']=='original');o=next(r for r in old if r['mi']==mi)
        flat=next((r for r in f.get('rows',[]) if r['mi']==mi and r['law']=='eye'),None);status=next((r['flatness_status'] for r in f.get('robust',[]) if r['mi']==mi),'NOT_RUN')
        result.append(dict(mi=mi,name=NAMES[mi],old_p=o['p'],new_p=a['p'],companion_p=companion['p'],new_fixed_reference95=a['bootstrap']['fixed_reference95'],new_resampled_reference95=a['bootstrap']['resampled_reference95'],joint_flip=o['compatible']!=a['compatible'],flatness_p=flat['cipher']['two_sided_p'] if flat else None,flatness_corrected_p=flat['cipher']['bonferroni5_p'] if flat else None,flatness_robust=status,combined='JOINT_INCOMPATIBLE' if not a['compatible'] else 'FLATNESS_INCOMPATIBLE' if status=='INCOMPATIBLE' else 'SURVIVES'))
    put('COMBINED.json',dict(rows=result,flips=sum(r['joint_flip'] for r in result),old_survivors=[r['name'] for r in old if r['compatible']],new_joint_survivors=[r['name'] for r in result if r['new_p']>=.05],combined_survivors=[r['name'] for r in result if r['combined']=='SURVIVES'],eye_text_readable=False,eye_fit=False,checkpoint_seconds=clock('4 combined verdict checkpoint'),stage_seconds=clock('4 complete')-begin))
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    {'freeze':freeze,'stage1':stage1,'stage2':stage2,'stage3':stage3,'stage4':stage4,'clock':lambda:clock('delivery checkpoint')}[sys.argv[1]]()
