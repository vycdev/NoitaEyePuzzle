"""Synthetic matched-dose study; sole published-vector read is in stage5."""
import os
for _k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[_k]='1'
import asyncio,datetime,hashlib,json,math,pathlib,subprocess,sys,time
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/matched_dose_ratios_20261029';GEN=OUT/'generated'
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
NAMES=['pure_rotation','cycle83_anchor_site','cycle83_swap1_100','cycle83_cycle3_50','nonabelian_letter_permutations','U4_packet36']
FEATURES=['log1p_closures_per_passage','log1p_relations_per_passage','off_overlap_agree_share','extras_per_passage','max_offsets']
LADDER={'R1':[.5,.6,.75],'R2p':[8,9,10,12,14],'R3':[4,6,8]}
def clean(x):
    if isinstance(x,np.bool_):return bool(x)
    if isinstance(x,(float,np.floating)) and not math.isfinite(x):return 'Infinity' if x>0 else '-Infinity' if x<0 else None
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.integer):return int(x)
    return x
def dump(name,x): (OUT/name).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def pin(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def checkpoint(stage,limit=None):
    b=read('CLOCK_BASE.json');now=datetime.datetime.now(datetime.timezone.utc)
    elapsed=max(b['charged_before_anchor_s']+(time.monotonic_ns()-b['anchor_monotonic_ns'])/1e9,(now-datetime.datetime.fromisoformat(b['start_utc'].replace('Z','+00:00'))).total_seconds())
    row=dict(stage=stage,utc=now.isoformat(),elapsed_awake_s=elapsed,remaining_s=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>=10800:raise RuntimeError('three-hour cap')
    return time.monotonic()+min(limit or 10800,10800-elapsed-180)
def generate(name,jobs,deadline):
    spec=GEN/(name+'_JOBS.json');spec.write_text(json.dumps(jobs));dest=GEN/(name+'_PACKETS.jsonl')
    subprocess.run(NODE+[str(ROOT/'scripts/matched_dose_structure_20261029.cjs'),str(spec),str(dest)],check=True,cwd=ROOT,timeout=max(1,deadline-time.monotonic()))
    return dest
def serial(b):return '9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in b)+'\n'
async def measure(name,packets,deadline,full=False):
    records=[json.loads(s) for s in packets.read_text().splitlines()]
    async def worker(w):
        args=[str(GEN/'fingerprint')]+(['full'] if full else [])
        p=await asyncio.create_subprocess_exec(*args,stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
        result=[]
        try:
            with (GEN/f'{name}_WORKER{w}.jsonl').open('x') as out:
                for idx,q in enumerate(records):
                    if idx%2!=w:continue
                    meta={k:v for k,v in q.items() if k!='S'}
                    if q['status']!='ok':row=meta
                    elif time.monotonic()>deadline-(125 if full else 2):row={**meta,'status':'STAGE_CAP'}
                    else:
                        p.stdin.write(serial(q['S']).encode());await p.stdin.drain()
                        line=await asyncio.wait_for(p.stdout.readline(),min(125,max(1,deadline-time.monotonic())))
                        if not line:raise RuntimeError((await p.stderr.read()).decode() or 'native closed')
                        row={**meta,**json.loads(line)}
                    out.write(json.dumps(row)+'\n');out.flush();result.append(row)
                    if len(result)%96==0:print(json.dumps(dict(stage=name,worker=w,finished=len(result),total=len(records))),flush=True)
        finally:
            if p.returncode is None:
                p.stdin.close()
                try:await asyncio.wait_for(p.wait(),3)
                except asyncio.TimeoutError:p.terminate();await p.wait()
        return result
    parts=await asyncio.gather(worker(0),worker(1));rows=sorted(sum(parts,[]),key=lambda q:(q['mi'],q['structure'],q['dose'],q['trial']))
    (GEN/(name+'_RAW.json')).write_text(json.dumps(rows)+'\n');return rows
def groups(rows):
    keys=sorted(set((q['mi'],q['structure'],q['dose']) for q in rows))
    return [(dict(mi=mi,mechanism=NAMES[mi],structure=s,dose=d),[q for q in rows if (q['mi'],q['structure'],q['dose'])==(mi,s,d)]) for mi,s,d in keys]
def bounds(q):
    c=q.get('counter',{})
    if q.get('status')!='ok' or c.get('status') not in ['ok','ABOVE']:return None
    den=max(1,q['passages']);v=[math.inf,math.inf] if c['status']=='ABOVE' else [math.log1p(c['closures']/den),math.log1p(c['relations']/den)]
    total=c['off_agree']+c['off_fail'];share=c['off_agree']/total if total else 0
    lo=v+[share,q['extras']/den,q['max_offsets']];hi=lo.copy()
    if c['status']=='ABOVE' or total==0:lo[2],hi[2]=0,1
    return np.array(lo),np.array(hi)
def depth(ref,q):
    rlo=np.array([bounds(x)[0] for x in ref]);rhi=np.array([bounds(x)[1] for x in ref]);lo,hi=bounds(q)
    return np.minimum(1,2*np.minimum((1+(rlo<=hi).sum(axis=0))/(len(ref)+1),(1+(rhi>=lo).sum(axis=0))/(len(ref)+1)))
def scores(ref,queries):return np.array([float(-np.log(depth(ref,q)).sum()) for q in queries])
def contains(ref,cal,q):return float((1+(scores(ref,cal)>=scores(ref,[q])[0]).sum())/(len(cal)+1))
def stat(v):
    a=sorted(v);n=len(a)
    if not n:return None
    # Inverse empirical CDF quantiles avoid interpolation across +infinity.
    f=lambda p:a[max(0,math.ceil(p*n)-1)]
    return dict(n=n,q1=f(.25),median=f(.5),q3=f(.75),p025=f(.025),p975=f(.975),minimum=a[0],maximum=a[-1])
def distribution(rows):
    result=[]
    for c,g in groups(rows):
        good=[q for q in g if bounds(q)is not None];above=sum(q.get('counter',{}).get('status')=='ABOVE' for q in g)
        caps=sum(q.get('counter',{}).get('status','').startswith('cap') or q.get('status')=='STAGE_CAP' for q in g)
        features={k:dict(lower=stat([bounds(q)[0][j] for q in good]),upper=stat([bounds(q)[1][j] for q in good])) for j,k in enumerate(FEATURES)}
        ratios={k:stat([math.inf if q['counter']['status']=='ABOVE' else q['counter'][k]/max(1,q['passages']) for q in good]) for k in ['closures','relations']}
        result.append(dict(**c,n=len(g),available=len(good),unpackable=sum(q['status']=='UNPACKABLE' for q in g),caps=caps,cap_rate=caps/len(g),censored=caps/len(g)>.25,above=above,above_rate=above/len(g),
            passages=stat([q['passages'] for q in g if 'passages'in q]),features=features,ratios=ratios))
    return result
def plan():
    now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-29T01:18:16+00:00')
    dump('CLOCK_BASE.json',dict(start_utc=start.isoformat(),anchor_utc=now.isoformat(),anchor_monotonic_ns=time.monotonic_ns(),charged_before_anchor_s=(now-start).total_seconds(),hard_cap_s=10800,clock='max(monotonic+initial charge, UTC elapsed); owner never-sleep Mac'))
    p=dict(task='Matched-dose ratios',start_utc=start.isoformat(),baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),mechanisms=NAMES,structures=LADDER,
      source='Unchanged step63 P.source(trial,0), nine pinned books, twelve-percent substitutions; step65 R1 unchanged. Same trial pairs across mechanisms/doses; sampling with replacement, no unseen-book claim.',
      planting='R2p: distinct same-book uniform24..32 phrases on uniform unordered pairs only. R3: one uniform24..40 global motif with independent p=.3 body memberships plus k such pair phrases. Whole plans rejected if any body exceeds length-OPEN-1 or duplicates a phrase;4096 attempts. Accepted law conditioned on fit, including R3 memberships. Random per-body order and uniform stars-and-bars slack. All retained copies/protected content checked; no encryption in packing pilot.',
      seeds=dict(packing=[6600000,6600199],calibration=[6700000,6700023],power=[6800000,6800031],main=[6900000,6900127],controls=[7000000,7000031],phrase_master=202610290118,R1='unchanged step65 seed202610290103+500000000+137*trial',pair_mix='phrase_master+500000000+137*trial+(R2p:10000000,R3:20000000)',key='step63 makeKey(trial+3000000)'),
      packing=dict(n=200,attempt_cap=4096,eligible='fit>=180/200',gate='at least two eligible doses in R2p/R3 combined'),
      calibration=dict(n=24,target=18,range=[12,26],rule='only24/24 valid doses; min abs(median-18), ties lower dose',gate='>=2 R1 mechanisms,>=2 R2p-or-R3 mechanisms,at least one shared mechanism; all R1 recalibrated because new planting module'),
      power=dict(n=32,reference=[0,16],test=[16,32],rule='For each within-mechanism R1 vs R2p/R3 pair and each ratio, classify heldout plants by larger inclusive two-sided rank depth under the two16-plant reference distributions. Ties count incorrect. At least26/32 correct (>=80%) on at least one pair/ratio; no cap/missing fingerprint allowed. Report all comparisons; exploratory power gate, no p-value significance claim.'),
      main=dict(n=128,reference='first16 POWER plants per cell, fixed independently of main; all128 MAIN plants are conformal calibration',controls='pure_rotation and cycle83_anchor_site, dose0,32 each',counter='unchanged scope<=8,120seconds,2billionnodes; ABOVE at1381closures or2381relations'),
      features=FEATURES,feature_rules=dict(denominator='max(1,passages)',above='Both ratio features +infinity whenever ABOVE; off-share interval[0,1]. ABOVE counts are certified partial counts, not exact.',off_share='off_agree/(off_agree+off_fail), interval[0,1] when undefined. Maximize reference tail support over intervals.',caps='Report all caps; >25% cell censored. Any missing full fingerprint makes formal compatibility unavailable for that cell; never drop to infer compatibility.',quantiles='Inverse empirical CDF, lower median at even n; calibration passage median is conventional midpoint median.'),
      scoring=dict(feature_rank='Inclusive two-sided add-one rank depth; full128 MAIN rows for descriptive per-feature ranks. Bonferroni5*C marginal adjusted p reported; these cannot attain .01 at128.',joint='Step65 T=-sum(log(q_j)); q_j inclusive two-sided rank depth against16 POWER reference rows. Joint p=(1+#128 MAIN calibration T>=Eye T)/129. Compatible iff joint p>=.05.',
        multiplicity='Five features combined through conformal calibration, not five uncorrected tests. Grid confidence set keeps cells with p>=.05; global union-null p=max(cell p), an intersection-union correction valid when any one declared cell generates the packet. No Bonferroni penalty across cells for this confidence-set/composite-union claim; no simultaneous per-cell exclusion claims. Marginal5*C adjustment descriptive only.',
        joint_corrected_floor=1/129,threshold=.05,reason='Pilot reference preserves all128 main rows for calibration, attaining1/129=.007752<=.01 for the primary union-joint rule. Splitting128 internally would lose resolution.'),
      variance='For both ratios use all main observations on mechanisms complete for R1 and the relevant R2p/R3. Balanced two-factor sum-of-squares includes within-cell residual. Exact log-magnitude split unavailable if any ABOVE; separately report pooled ordinal midrank sensitivity including infinity ties, never drop ABOVE or incomplete cells.',
      eye=dict(source='results/idea_marathon_5_20261028/OBSERVED_STATS.json',fields=['s1.total','s1.extra','s1.max_offsets','g.timed_closures','r.R4','g.off_time_agreements','g.off_time_failures'],lookup_count=0,rule='Only stage5 after power/main and protocol SHA; published vector supplied in prompt, retrospective compatibility; no raw ciphertext/maps.'),
      safety='Synthetic only; no unknown-key fit/recovery credit/Tier2. At most two single-thread native workers and waiting controller; generator runs separately. Repository-local writes/caches/temp. No private fixture or scratch scan. Preserve AGENTS/historical receipts.')
    dump('PLAN.json',p);checkpoint('plan_frozen')
def stage1():
    deadline=checkpoint('stage1_start',1200)
    subprocess.run(NODE+[str(ROOT/'scripts/matched_dose_structure_20261029.cjs'),'packing',str(OUT/'PACKING.json')],check=True,cwd=ROOT,timeout=max(1,deadline-time.monotonic()))
    p=read('PACKING.json');p['status']='PASS' if sum(q['eligible'] for q in p['ladder'] if q['structure']!='R1')>=2 else 'STOP_PACKING'
    p['freeze_sha256']=hashlib.sha256(json.dumps(p['ladder'],sort_keys=True).encode()).hexdigest();dump('PACKING.json',p);checkpoint('stage1_complete')
def stage2():
    deadline=checkpoint('stage2_start',2700);assert read('PACKING.json')['status']=='PASS'
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/repetition_fingerprint_20261029.cpp'),'-o',str(GEN/'fingerprint')],check=True,env={**os.environ,'TMPDIR':str(GEN)},timeout=120)
    jobs=[dict(mi=mi,structure=c['structure'],dose=c['dose'],trial=6700000+t) for mi in range(6) for c in read('PACKING.json')['ladder'] if c['eligible'] for t in range(24)]
    rows=asyncio.run(measure('CALIBRATION',generate('CALIBRATION',jobs,deadline),deadline));ladder=[];chosen=[]
    for c,g in groups(rows):
        a=[q for q in g if q['status']=='ok' and 'passages'in q]
        ladder.append(dict(**c,n=len(g),valid=len(a),median=float(np.median([q['passages'] for q in a])) if a else None,total_attempts=sum(q['attempts'] for q in g),range=[min(q['passages'] for q in a),max(q['passages'] for q in a)] if a else None))
    for mi in range(6):
        for s in LADDER:
            a=[q for q in ladder if q['mi']==mi and q['structure']==s and q['valid']==24];c=min(a,key=lambda q:(abs(q['median']-18),q['dose'])) if a else None
            chosen.append(dict(mi=mi,mechanism=NAMES[mi],structure=s,dose=c['dose'] if c else None,median=c['median'] if c else None,calibrated=bool(c and 12<=c['median']<=26)))
    r1={c['mi'] for c in chosen if c['calibrated'] and c['structure']=='R1'};other={c['mi'] for c in chosen if c['calibrated'] and c['structure']!='R1'}
    passed=len(r1)>=2 and len(other)>=2 and bool(r1&other)
    dump('CALIBRATION.json',dict(status='PASS' if passed else 'STOP_CALIBRATION',requested=len(jobs),measured=sum('passages'in q for q in rows),ladder=ladder,chosen=chosen,R1_mechanisms=sorted(r1),other_mechanisms=sorted(other),shared=sorted(r1&other)))
    dump('DOSES.json',chosen);dump('DOSE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),doses=pin(OUT/'DOSES.json'),generator=pin(ROOT/'scripts/matched_dose_structure_20261029.cjs')));checkpoint('stage2_complete')
def stage3():
    deadline=checkpoint('stage3_start',2400);assert read('CALIBRATION.json')['status']=='PASS'
    chosen=[c for c in read('DOSES.json') if c['calibrated']];jobs=[dict(mi=c['mi'],structure=c['structure'],dose=c['dose'],trial=6800000+t) for c in chosen for t in range(32)]
    rows=asyncio.run(measure('POWER',generate('POWER',jobs,deadline),deadline,True));finish_power(rows)
def stage3_summary_only():
    checkpoint('stage3_summary_resume');finish_power(read_bulk('POWER'))
def finish_power(rows):
    chosen=[c for c in read('DOSES.json') if c['calibrated']];d=distribution(rows);comparisons=[]
    complete=all(bounds(q)is not None for q in rows);a={ (c['mi'],c['structure']):g for c,g in groups(rows)}
    if complete:
        for mi in range(6):
            for s in ['R2p','R3']:
                if (mi,'R1') not in a or (mi,s) not in a:continue
                g,h=a[(mi,'R1')],a[(mi,s)]
                for j in range(2):
                    counts=[]
                    for own,other in [(g,h),(h,g)]:counts.append(sum(depth(own[:16],q)[j]>depth(other[:16],q)[j] for q in own[16:]))
                    comparisons.append(dict(mechanism=NAMES[mi],other_structure=s,feature=FEATURES[j],correct_by_structure=counts,correct=sum(counts),n=32,accuracy=sum(counts)/32,pass_power=sum(counts)>=26))
    passed=complete and any(c['pass_power'] for c in comparisons)
    dump('POWER.json',dict(status='PASS' if passed else 'STOP_POWER',n=len(rows),available=sum(bounds(q)is not None for q in rows),cells=d,comparisons=comparisons,main_primary_corrected_p_floor=1/129,resolution_le_01=1/129<=.01,marginal_two_sided_floor=2/129,marginal_Bonferroni_floor=min(1,2/129*5*len(chosen))))
    checkpoint('stage3_complete')
def variance(rows):
    from scipy.stats import rankdata
    answer=[]
    for s in ['R2p','R3']:
        mis=[mi for mi in range(6) if all(any(q['mi']==mi and q['structure']==z for q in rows) for z in ['R1',s])]
        if len(mis)<2:answer.append(dict(structure=s,status='INSUFFICIENT_BALANCED_MECHANISMS',mechanisms=mis));continue
        gs=[[q for q in rows if q['mi']==mi and q['structure']==z] for mi in mis for z in ['R1',s]]
        if any(len(g)!=128 or any(bounds(q)is None for q in g) for g in gs):answer.append(dict(structure=s,status='INCOMPLETE',mechanisms=mis));continue
        for j in range(2):
            v=np.array([[bounds(q)[0][j] for q in g] for g in gs]).reshape(len(mis),2,128)
            def split(v):
                grand=v.mean();means=v.mean(axis=2);ss=float(((v-grand)**2).sum());m=float(256*((v.mean(axis=(1,2))-grand)**2).sum());st=float(len(mis)*128*((v.mean(axis=(0,2))-grand)**2).sum());i=float(128*((means-v.mean(axis=(1,2))[:,None]-v.mean(axis=(0,2))[None,:]+grand)**2).sum());res=ss-m-st-i
                return dict(mechanism=m/ss if ss else 0,structure=st/ss if ss else 0,interaction=i/ss if ss else 0,within_cell=res/ss if ss else 0,total_ss=ss,dominant='mechanism' if m>st else 'structure' if st>m else 'tie')
            answer.append(dict(structure=s,feature=FEATURES[j],mechanisms=[NAMES[mi] for mi in mis],status='RIGHT_CENSORED' if np.isinf(v).any() else 'EXACT',log_magnitude=None if np.isinf(v).any() else split(v),ordinal_sensitivity=split(rankdata(v,method='average').reshape(v.shape))))
    return answer
def stage4():
    deadline=checkpoint('stage4_start',3000);assert read('POWER.json')['status']=='PASS'
    chosen=[c for c in read('DOSES.json') if c['calibrated']];jobs=[dict(mi=c['mi'],structure=c['structure'],dose=c['dose'],trial=6900000+t) for c in chosen for t in range(128)]
    rows=asyncio.run(measure('MAIN',generate('MAIN',jobs,deadline),deadline,True))
    jobs=[dict(mi=mi,structure='R1',dose=0,trial=7000000+t) for mi in [0,1] for t in range(32)]
    controls=asyncio.run(measure('CONTROLS',generate('CONTROLS',jobs,deadline),deadline,True))
    dump('MAIN_SUMMARY.json',dict(status='COMPLETE' if all(bounds(q)is not None for q in rows) else 'INCOMPLETE',n=len(rows),cells=distribution(rows),dose_zero=distribution(controls),variance=variance(rows)))
    checkpoint('stage4_complete')
def stage5():
    checkpoint('stage5_start');assert read('POWER.json')['status']=='PASS'
    assert not (OUT/'EYE_LOOKUP.json').exists(),'single lookup guard'
    sources=['scripts/matched_dose_structure_20261029.cjs','scripts/matched_dose_ratios_20261029.py','scripts/repetition_structure_20261029.cjs','scripts/repetition_fingerprint_20261029.cpp','scripts/repetition_counter_20261029.cpp','scripts/redteam_detector_20261029.hpp','scripts/fingerprint_catalogue_20261029.cjs','scripts/family_discrimination_20261027.cjs','scripts/related_text_models_20261025.cjs']
    p=read('PLAN.json');p['chosen_doses']=read('DOSES.json');p['receipts']=[pin(OUT/f) for f in ['PACKING.json','CALIBRATION.json','DOSES.json','POWER.json','MAIN_SUMMARY.json']];p['code']=[pin(ROOT/s) for s in sources]
    dump('PROTOCOL.json',p);dump('PROTOCOL_SHA.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol=pin(OUT/'PROTOCOL.json'),eye_reads=0));checkpoint('stage5_protocol_frozen_before_lookup')
    # Sole allowed published-vector read. No raw Eye input or partial maps.
    raw=(ROOT/p['eye']['source']).read_bytes();v=json.loads(raw)
    eye=dict(status='ok',passages=v['s1']['total'],extras=v['s1']['extra'],max_offsets=v['s1']['max_offsets'],counter=dict(status='ok',closures=v['g']['timed_closures'],relations=v['r']['R4'],off_agree=v['g']['off_time_agreements'],off_fail=v['g']['off_time_failures']))
    assert [eye['passages'],eye['extras'],eye['max_offsets'],eye['counter']['closures'],eye['counter']['relations'],eye['counter']['off_agree'],eye['counter']['off_fail']]==[18,13,4,69,119,17,59]
    main=read_bulk('MAIN');power=read_bulk('POWER');results=[];C=len([c for c in read('DOSES.json') if c['calibrated']])
    for c,g in groups(main):
        ref=[q for q in power if q['mi']==c['mi'] and q['structure']==c['structure']][:16]
        if any(bounds(q)is None for q in g):results.append(dict(**c,status='UNAVAILABLE_CENSORED',compatible=None,joint_p=None));continue
        joint=contains(ref,g,eye);rlo=np.array([bounds(q)[0] for q in g]);rhi=np.array([bounds(q)[1] for q in g]);lo,hi=bounds(eye);ranks=[]
        for j,key in enumerate(FEATURES):
            a=int((rlo[:,j]<=hi[j]).sum());b=int((rhi[:,j]>=lo[j]).sum());two=min(1,2*min((1+a)/129,(1+b)/129))
            ranks.append(dict(feature=key,n=128,below=int((rhi[:,j]<lo[j]).sum()),at_or_below=a,at_or_above=b,two_sided_p=two,Bonferroni_5C_p=min(1,two*5*C)))
        results.append(dict(**c,status='SCORED',joint_p=joint,compatible=joint>=.05,eye_feature_ranks=ranks))
    compatible=[f"{q['mechanism']}:{q['structure']}" for q in results if q['compatible']];complete=all(q['compatible'] is not None for q in results)
    dump('EYE_LOOKUP.json',dict(lookups=1,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),receipt_sha256=hashlib.sha256(raw).hexdigest(),published_vector=eye,cells=results,compatible_cells=compatible,grid_cells=C,global_union_p=max(q['joint_p'] for q in results) if complete else None,bits=math.log2(C/len(compatible)) if complete and compatible else None,primary_corrected_p_floor=1/129,qualification='Retrospective finite-grid confidence set; mechanical bits are grid concentration, not recovered key entropy. No compatible cells gives undefined bits, not infinity.'))
    checkpoint('stage5_complete')
def read_bulk(name):return json.loads((GEN/(name+'_RAW.json')).read_text())
if __name__=='__main__':
    os.chdir(ROOT);globals()[sys.argv[1]]()
