"""Bounded synthetic study controller. Never imports an Eye-reading module."""
import os
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[name]='1'
import asyncio,datetime,hashlib,json,math,pathlib,subprocess,sys,time
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/repetition_structure_catalogue_20261029';GEN=OUT/'generated'
PY=sys.executable
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
NAMES=['pure_rotation','cycle83_anchor_site','cycle83_swap1_100','cycle83_cycle3_50','nonabelian_letter_permutations','U1_register1','U2_3x5','U4_packet36']
FEATURES=['log1p_closures_per_passage','log1p_relations_per_passage','off_overlap_agree_share','extras_per_passage','max_offsets']
def dump(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def checkpoint(stage):
    b=read('CLOCK_BASE.json');now=datetime.datetime.now(datetime.timezone.utc)
    elapsed=max(b['charged_before_anchor_s']+(time.monotonic_ns()-b['anchor_monotonic_ns'])/1e9,(now-datetime.datetime.fromisoformat(b['start_utc'].replace('Z','+00:00'))).total_seconds())
    row=dict(stage=stage,utc=now.isoformat(),elapsed_awake_s=elapsed,remaining_s=14400-elapsed,clock='Python monotonic plus conservative UTC; owner-declared never-sleep Mac')
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>14400:raise RuntimeError('four-hour cap')
    return row
def pin(p):
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def write_jobs(name,jobs):
    p=GEN/(name+'_JOBS.json');p.write_text(json.dumps(jobs));return p
def generate(name,jobs):
    spec=write_jobs(name,jobs);dest=GEN/(name+'_PACKETS.jsonl')
    subprocess.run(NODE+[str(ROOT/'scripts/repetition_structure_20261029.cjs'),str(spec),str(dest)],check=True,cwd=ROOT)
    return dest
def serial(b):return '9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in b)+'\n'
async def measure(name,packets,mode='fast',stage_seconds=3000):
    records=[json.loads(s) for s in packets.read_text().splitlines()]
    # Two native single-thread processes; asyncio controller waits on pipes, no pool.
    deadline=time.monotonic()+stage_seconds
    async def worker(w):
        args=[str(GEN/'fingerprint')]+([] if mode=='fast' else [mode])
        p=await asyncio.create_subprocess_exec(*args,stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
        result=[]
        try:
            with (GEN/f'{name}_WORKER{w}.jsonl').open('x') as out:
                for idx,q in enumerate(records):
                    if idx%2!=w:continue
                    meta={k:v for k,v in q.items() if k!='S'}
                    if q['status']!='ok':row=meta
                    elif time.monotonic()>deadline-125:row={**meta,'status':'STAGE_CAP'}
                    else:
                        p.stdin.write(serial(q['S']).encode());await p.stdin.drain()
                        line=await asyncio.wait_for(p.stdout.readline(),timeout=min(125,max(1,deadline-time.monotonic())))
                        if not line:raise RuntimeError((await p.stderr.read()).decode() or 'native worker closed')
                        row={**meta,**json.loads(line)}
                    out.write(json.dumps(row)+'\n');out.flush();result.append(row)
                    if len(result)%48==0:print(json.dumps(dict(stage=name,worker=w,finished=len(result),total=len(records))),flush=True)
        finally:
            if p.returncode is None:
                p.stdin.close()
                try:await asyncio.wait_for(p.wait(),3)
                except asyncio.TimeoutError:p.terminate();await p.wait()
        return result
    lists=await asyncio.gather(worker(0),worker(1));rows=sorted(sum(lists,[]),key=lambda q:(q.get('mi',0),q.get('structure',''),q.get('dose',0),q['trial']))
    (GEN/(name+'_RAW.json')).write_text(json.dumps(rows)+'\n')
    return rows
def summaries(rows):
    answer=[]
    for mi in range(8):
        for structure in ['R1','R2']:
            qs=[q for q in rows if q['mi']==mi and q['structure']==structure]
            for dose in sorted(set(q['dose'] for q in qs)):
                a=[q for q in qs if q['dose']==dose];valid=[q for q in a if q['status']=='ok' and 'passages' in q]
                answer.append(dict(mi=mi,mechanism=NAMES[mi],structure=structure,dose=dose,n=len(a),valid=len(valid),unpackable=sum(q['status']=='UNPACKABLE' for q in a),
                    passage_median=float(np.median([q['passages'] for q in valid])) if valid else None,passage_range=[min(q['passages'] for q in valid),max(q['passages'] for q in valid)] if valid else None,
                    total_plan_attempts=sum(q.get('attempts',0) for q in a),retained_phrases=sum(q.get('phrase_count',0) for q in valid),retained_triples=sum(q.get('triples',0) for q in valid)))
    return answer
def stage1():
    checkpoint('stage1_start')
    env={**os.environ,'TMPDIR':str(GEN)}
    for source,target in [('repetition_counter_20261029.cpp','counter'),('repetition_fingerprint_20261029.cpp','fingerprint')]:
        subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/source),'-o',str(GEN/target)],check=True,env=env)
    subprocess.run(NODE+[str(ROOT/'scripts/repetition_structure_20261029.cjs'),'controls'],check=True)
    # Exactly32 predeclared step64 bracket packets:2 laws x D0/D1 x trials0..7.
    code="const fs=require('fs'),P=require('./scripts/fingerprint_catalogue_20261029.cjs'),F=require('./scripts/family_discrimination_20261027.cjs');const cells=JSON.parse(fs.readFileSync('results/fingerprint_catalogue_20261029/PROTOCOL.json')).cells;let out=[];for(let law of ['pure_rotation','cycle83_anchor_site'])for(let dose of [0,1])for(let trial=0;trial<8;trial++){let c=cells.find(x=>x.law===law&&x.dose===dose),p=P.source(trial,dose),k=P.makeKey(c,p.c.alphabet.length,trial);out.push(JSON.stringify({status:'ok',law,dose,trial,S:p.pt.map(s=>F.encode(k,s))}));}fs.writeFileSync(process.argv[1],out.join('\\n')+'\\n');"
    packets=GEN/'REGRESSION_PACKETS.jsonl';subprocess.run(NODE+['-e',code,str(packets)],check=True,cwd=ROOT)
    exact=asyncio.run(measure('REGRESSION_EXACT',packets,'exact',1800));early=asyncio.run(measure('REGRESSION_EARLY',packets,'full',1800))
    checks=[]
    for a,b in zip(exact,early):
        x,y=a['counter'],b['counter'];assert x['status']=='ok'
        above=x['closures']>1380 or x['relations']>2380
        if y['status']=='ABOVE':assert above and (y['closures']>1380 or y['relations']>2380) and all(y[k]<=x[k] for k in ['closures','relations'])
        else:
            assert y['status']=='ok' and not above
            for k in ['closures','relations','off_agree','off_fail','timed_agree','timed_fail','closures_ge24','relation_opportunities']:assert x[k]==y[k]
        checks.append(dict(law=a['law'],dose=a['dose'],trial=a['trial'],exact={k:x[k] for k in ['closures','relations']},early={k:y[k] for k in ['status','closures','relations']}))
    dump('COUNTER_REGRESSION.json',dict(packets=32,mismatches=0,above=sum(x['early']['status']=='ABOVE' for x in checks),below=sum(x['early']['status']=='ok' for x in checks),checks=checks))
    checkpoint('stage1_complete')
def initial_protocol():
    p=dict(task='Repetition structure catalogue',start_utc=read('CLOCK_BASE.json')['start_utc'],baseline='ca0e69bd',max_cycle_length=8,workers=2,
      mechanisms=NAMES,substitutions=[],structures=dict(R1='One same-source phrase, length uniform24..40; independent Bernoulli(p) perbody, uniform legal position after OPEN+1.',R2='k distinct same-source phrases; proposals have independent uniform24..40 length, uniform pair or triple(.25). Reject whole plan if any body overfills; max4096 attempts then UNPACKABLE. Random body-wise order and uniform slack composition. This conditions accepted phrase plans on physical fit; retained triple rate reported. No detector-dependent selection.'),
      source=dict(protocol='results/fingerprint_catalogue_20261029/PROTOCOL.json',rule='Unchanged P.source(trial,0); nine pinned books, book=trial mod9, same normalization and opening tree,12% different-character edits. Excerpts sampled with replacement; no disjoint-book claim.'),
      seeds=dict(master=202610290103,source='step63 source seed + trial*107 unchanged',phrases='master+500000000+trial*137+(R2?10000000:0)',key='step63 makeKey using trial+3000000',calibration='trial10000..10023',pilot='trial20000..20063',main='trial30000..30255',controls='trial40000..40063',generator_test='trial4000000..4000127; codec4100000..4100003'),
      calibration=dict(R1=[.15,.3,.5,.75],R2=[2,4,7,11,16],plants_per_dose=24,target=18,range=[12,26],select='Eligible only if24/24 generated and measured. Minimize abs(median-18), ties lower dose. Freeze all16 choices; calibrated iff median12..26. >=12 ideal;8..11 qualified continuation; <8 stop.'),
      pilot=dict(plants_per_cell=64,reference=[0,16],calibration=[16,48],heldout=[48,64],coverage='Pooled >=90% own-cell containment; report everycell',separation='At least one ordered cell pair rejects>=80% heldout; report R1/R2 withinmechanism.',stop='Any missing fingerprint or failed coverage/separation stops before main/Eye lookup.'),
      features=FEATURES,feature_rules=dict(passages_zero='Use denominator max(1,passages); a zero numerator yields0; include no passages as max_offsets0. Passagecount itself is reported independently.',above='If either early threshold crossed, both log-ratio coordinates are +infinity. Other cycle-dependent features censored; off-overlap share has interval[0,1].',off_share='Exact off_agree/(off_agree+off_fail); if zero tests use interval[0,1]. Conservatively maximize two-sided rank support over query interval; reference intervals give upper support in each tail. No missing share is silently0.',caps='Counter120s and2billionnodes. Any cap is unavailable and blocks pilot; main caps reported and preclude formal cell compatibility.'),
      acceptance=dict(type='Split conformal joint rank-product depth on log1p ratios and remaining features',tails='q_j=min(1,2*min((1+#reference_lo<=query_hi)/(nref+1),(1+#reference_hi>=query_lo)/(nref+1))) inclusive ties; interval support conservative',score='T=-sum(log(q_j)); p=(1+#calibration T>=queryT)/(ncal+1); accepted iff p>=.05. Joint central95%, not five uncorrected marginal95% tests.',main_reference=[0,64],main_calibration=[64,256],main_joint_p_floor=1/193,per_feature_rank_floor=1/257,scope='Finite predictive compatibility in declared conditioned source/mechanism grid; no likelihood/key entropy claim. Composite union uses max(cell p); percell claims no family exclusion.'),
      main=dict(plants_per_cell=256,seconds=4200,per_packet_cap=120,negative='256paired main trial30000..30255 permechanism,dose0; passagesmedian<=3',positive='64anchorR1 p1 main trial30000..30063; all must ABOVE; failures stop before Eye lookup'),
      eye=dict(lookup_count=0,lookup_allowed_only_after_power_and_final_freeze=True,source='results/idea_marathon_5_20261028/OBSERVED_STATS.json',fields='s1.total,s1.extra,s1.max_offsets,g.timed_closures,r.R4,g.off_time_agreements,g.off_time_failures',raw_input_forbidden=True,prior='Reference vector supplied in task and historical notes; retrospective compatibility, no fresh Eye holdout.'),
      variance='Two-way balanced ANOVA of cell means of log1p(closures/passage), mechanism8/structure2/interaction. If any ABOVE in a cell, that cell mean is right-censored: exact split unavailable; report ordinal midrank split as secondary sensitivity, never drop ABOVE. Any control failure stops before Eye lookup.',
      bits='log2(16/compatiblecells), grid concentration only;0survivors gives undefined, not infinity.',scope='Synthetic only; no Eye key/text fitting; no recovery gate credit. No raw eyes/privatefixture/scratch search. One executor, two native worker processes plus waiting controller; no external research posting or process/settings intervention.')
    dump('PLAN.json',p)
def stage2():
    checkpoint('stage2_start');jobs=[]
    for mi in range(8):
        for s,doses in [('R1',[.15,.3,.5,.75]),('R2',[2,4,7,11,16])]:
            for d in doses:
                for t in range(24):jobs.append(dict(mi=mi,trial=10000+t,structure=s,dose=d))
    packets=generate('CALIBRATION',jobs);rows=asyncio.run(measure('CALIBRATION',packets,'fast',3300));summary=summaries(rows);chosen=[]
    for mi in range(8):
        for s in ['R1','R2']:
            a=[q for q in summary if q['mi']==mi and q['structure']==s and q['valid']==24]
            q=min(a,key=lambda q:(abs(q['passage_median']-18),q['dose'])) if a else None
            chosen.append(dict(mi=mi,mechanism=NAMES[mi],structure=s,dose=q['dose'] if q else None,median=q['passage_median'] if q else None,calibrated=bool(q and 12<=q['passage_median']<=26)))
    count=sum(q['calibrated'] for q in chosen)
    dump('CALIBRATION.json',dict(plants_requested=len(jobs),measured=sum('passages'in q for q in rows),ladder=summary,chosen=chosen,calibrated_cells=count,status='STOP' if count<8 else 'PASS' if count>=12 else 'QUALIFIED_CONTINUE'))
    dump('DOSES.json',chosen);checkpoint('stage2_complete');return count
def bounds(q):
    if q.get('status')!='ok' or q.get('counter',{}).get('status') not in ['ok','ABOVE']:return None
    c=q['counter'];den=max(1,q['passages'])
    v=[math.inf,math.inf] if c['status']=='ABOVE' else [math.log1p(c['closures']/den),math.log1p(c['relations']/den)]
    total=c['off_agree']+c['off_fail'];share=c['off_agree']/total if total else 0
    lo=v+[share,q['extras']/den,q['max_offsets']];hi=lo.copy()
    if c['status']=='ABOVE' or total==0:lo[2],hi[2]=0,1
    return np.array(lo),np.array(hi)
def scores(ref,queries):
    rlo=np.array([bounds(q)[0] for q in ref]);rhi=np.array([bounds(q)[1] for q in ref]);out=[]
    for q in queries:
        lo,hi=bounds(q);a=(1+(rlo<=hi).sum(axis=0))/(len(ref)+1);b=(1+(rhi>=lo).sum(axis=0))/(len(ref)+1)
        out.append(float(-np.log(np.minimum(1,2*np.minimum(a,b))).sum()))
    return np.array(out)
def contains(ref,cal,query):
    cs=scores(ref,cal);ts=scores(ref,query)
    return (1+(cs[:,None]>=ts).sum(axis=0))/(len(cal)+1)
def stage3():
    if read('CALIBRATION.json')['calibrated_cells']<8:
        dump('POWER.json',dict(status='SKIPPED_CALIBRATION_GATE',plants_generated=0,coverage=None,separation=None));return False
    checkpoint('stage3_start');chosen=read('DOSES.json');jobs=[dict(mi=c['mi'],structure=c['structure'],dose=c['dose'],trial=20000+t) for c in chosen for t in range(64)]
    packets=generate('POWER',jobs);rows=asyncio.run(measure('POWER',packets,'full',2100))
    dump('POWER_DISTRIBUTIONS.json',distribution(rows))
    if len(rows)!=1024 or any(bounds(q) is None for q in rows):
        dump('POWER.json',dict(status='STOP_INCOMPLETE',coverage=None,separation=None,missing=sum(bounds(q)is None for q in rows)));checkpoint('stage3_incomplete');return False
    groups=[[q for q in rows if q['mi']==c['mi'] and q['structure']==c['structure']] for c in chosen]
    own=[];matrix=[]
    for i,a in enumerate(groups):
        ref,cal=a[:16],a[16:48];r=[]
        for j,b in enumerate(groups):
            p=contains(ref,cal,b[48:64]);r.append(int((p<.05).sum()))
        matrix.append(r);own.append(16-r[i])
    cov=sum(own)/256;sep=max(matrix[i][j]/16 for i in range(16) for j in range(16) if i!=j)
    result=dict(status='PASS' if cov>=.9 and sep>=.8 else 'STOP_POWER',coverage=cov,coverage_numerator=sum(own),coverage_denominator=256,own_cell_counts=own,rejection_matrix_rows_acceptor_columns_generator=matrix,separation=sep,heldout_per_cell=16,
        within_mechanism=[dict(mechanism=NAMES[i],R2_rejected_by_R1=matrix[2*i][2*i+1]/16,R1_rejected_by_R2=matrix[2*i+1][2*i]/16) for i in range(8)])
    dump('POWER.json',result);checkpoint('stage3_complete')
    if result['status']=='PASS':
        p=read('PLAN.json');p['frozen_doses']=chosen;p['power_receipt']=pin(OUT/'POWER.json');dump('PROTOCOL.json',p)
        sources=['scripts/repetition_catalogue_20261029.py','scripts/repetition_structure_20261029.cjs','scripts/repetition_counter_20261029.cpp','scripts/repetition_fingerprint_20261029.cpp','scripts/redteam_detector_20261029.hpp','scripts/fingerprint_catalogue_20261029.cjs','scripts/family_discrimination_20261027.cjs','scripts/related_text_models_20261025.cjs']
        dump('FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol=pin(OUT/'PROTOCOL.json'),code=[pin(ROOT/s) for s in sources],eye_lookup_count=0));checkpoint('stage3_protocol_frozen')
        return True
    return False
def distribution(rows):
    result=[]
    for mi in range(8):
        for s in ['R1','R2']:
            a=[q for q in rows if q['mi']==mi and q['structure']==s];good=[q for q in a if bounds(q)is not None]
            stats={}
            for key in ['passages','extras','max_offsets']:
                v=[q[key] for q in a if key in q];stats[key]=dict(median=float(np.median(v)),q025=float(np.quantile(v,.025)),q975=float(np.quantile(v,.975))) if v else None
            for j,key in enumerate(FEATURES):
                v=sorted(bounds(q)[0][j] for q in good);n=len(v)
                def val(x):return 'Infinity' if math.isinf(x) else float(x)
                stats[key]=dict(median=val(v[n//2]),q025=val(v[math.floor(.025*(n-1))]),q975=val(v[math.ceil(.975*(n-1))])) if n else None
            result.append(dict(mi=mi,mechanism=NAMES[mi],structure=s,n=len(a),available=len(good),above=sum(q.get('counter',{}).get('status')=='ABOVE' for q in a),caps=sum(q.get('counter',{}).get('status','').startswith('cap') for q in a),features=stats))
    return result
def variance_split(rows):
    """Balanced two-factor decomposition; never drop censored packets."""
    groups=[[q for q in rows if q['mi']==mi and q['structure']==s] for mi in range(8) for s in ['R1','R2']]
    if any(not g or any(bounds(q)is None for q in g) for g in groups):return dict(status='UNAVAILABLE_INCOMPLETE')
    vectors=[np.array([bounds(q)[0][0] for q in g]) for g in groups]
    def split(means):
        a=np.array(means).reshape(8,2);grand=a.mean();ss=float(((a-grand)**2).sum())
        mechanism=float(2*((a.mean(axis=1)-grand)**2).sum());structure=float(8*((a.mean(axis=0)-grand)**2).sum())
        return dict(mechanism=mechanism/ss if ss else 0,structure=structure/ss if ss else 0,interaction=(ss-mechanism-structure)/ss if ss else 0,total_between_cell_ss=ss)
    censored=any(np.isinf(v).any() for v in vectors)
    result=dict(status='RIGHT_CENSORED_UNAVAILABLE' if censored else 'EXACT',log_ratio_split=None if censored else split([float(v.mean()) for v in vectors]))
    # Secondary ordinal sensitivity, declared before main: inclusive tied midranks.
    all_values=np.concatenate(vectors);sorted_values=np.sort(all_values)
    ranks=[(np.searchsorted(sorted_values,v,'left')+np.searchsorted(sorted_values,v,'right')+1)/2 for v in vectors]
    result['ordinal_midrank_split']=split([float(v.mean()) for v in ranks]);result['qualification']='Ordinal sensitivity includes +infinity ties; it is not variance in log magnitude.'
    return result
def stage4():
    if read('CALIBRATION.json')['calibrated_cells']<8 or read('POWER.json')['status']!='PASS':
        dump('LOOKUP_STATUS.json',dict(lookups=0,status='SKIPPED_POWER_GATE',compatible_cells=None,bits=None));return
    checkpoint('stage4_start');freeze=read('FREEZE.json')
    for q in [freeze['protocol']]+freeze['code']:assert pin(ROOT/q['path'])==q,'freeze changed'
    chosen=read('DOSES.json');jobs=[dict(mi=c['mi'],structure=c['structure'],dose=c['dose'],trial=30000+t) for c in chosen for t in range(256)]
    packets=generate('MAIN',jobs);rows=asyncio.run(measure('MAIN',packets,'full',3900));dump('MAIN_DISTRIBUTIONS.json',distribution(rows));dump('VARIANCE.json',variance_split(rows));checkpoint('stage4_main_complete')
    # Same source and key trial pairs, with repetition absent; no raw input contact.
    jobs=[dict(mi=mi,structure='R1',dose=0,trial=30000+t) for mi in range(8) for t in range(256)]
    jobs += [dict(mi=1,structure='R1',dose=1,trial=30000+t) for t in range(64)]
    controls=generate('CONTROLS',jobs);controlrows=asyncio.run(measure('CONTROLS',controls,'full',600))
    negatives=[dict(mechanism=NAMES[mi],n=256,passages_median=float(np.median([q['passages'] for q in controlrows if q['mi']==mi and q['dose']==0]))) for mi in range(8)]
    pos=[q for q in controlrows if q['dose']==1];controlpass=all(q['passages_median']<=3 for q in negatives) and len(pos)==64 and all(q['counter']['status']=='ABOVE' for q in pos)
    dump('CONTROLS.json',dict(status='PASS' if controlpass else 'FAIL',negative=negatives,positive=dict(n=len(pos),above=sum(q.get('counter',{}).get('status')=='ABOVE' for q in pos)),rule='Allnegative medians<=3 and64/64positive ABOVE; failed controls stop before Eye lookup.'))
    complete=len(rows)==4096 and all(bounds(q)is not None for q in rows)
    if not complete or not controlpass:
        dump('LOOKUP_STATUS.json',dict(lookups=0,status='STOP_INCOMPLETE' if not complete else 'STOP_CONTROLS',compatible_cells=None,bits=None));checkpoint('stage4_no_lookup');return
    checkpoint('stage4_before_single_published_lookup')
    # Sole published Eye receipt read. Never read raw ciphertext, maps or keys.
    raw=(ROOT/'results/idea_marathon_5_20261028/OBSERVED_STATS.json').read_bytes();v=json.loads(raw)
    eye=dict(status='ok',passages=v['s1']['total'],extras=v['s1']['extra'],max_offsets=v['s1']['max_offsets'],counter=dict(status='ok',closures=v['g']['timed_closures'],relations=v['r']['R4'],off_agree=v['g']['off_time_agreements'],off_fail=v['g']['off_time_failures']))
    results=[]
    for c in chosen:
        g=[q for q in rows if q['mi']==c['mi'] and q['structure']==c['structure']];p=float(contains(g[:64],g[64:],[eye])[0])
        lo,hi=bounds(eye);rlo=np.array([bounds(q)[0] for q in g]);rhi=np.array([bounds(q)[1] for q in g])
        ranks=[dict(feature=key,lower_rank=float((1+(rhi[:,j]<lo[j]).sum())/257),upper_rank=float((1+(rlo[:,j]<=hi[j]).sum())/257),two_sided_support=float(min(1,2*min((1+(rlo[:,j]<=hi[j]).sum())/257,(1+(rhi[:,j]>=lo[j]).sum())/257)))) for j,key in enumerate(FEATURES)]
        passage_p=min(1,2*min((1+sum(q['passages']<=eye['passages'] for q in g))/257,(1+sum(q['passages']>=eye['passages'] for q in g))/257))
        results.append(dict(**c,joint_p=p,compatible=p>=.05,eye_feature_ranks=ranks,eye_passage_two_sided_p=passage_p,passage_and_joint_compatible=p>=.05 and passage_p>=.05))
    survivors=[f"{q['mechanism']}:{q['structure']}" for q in results if q['compatible']]
    dump('EYE_LOOKUP.json',dict(lookups=1,receipt_sha256=hashlib.sha256(raw).hexdigest(),published_vector=eye,cells=results,compatible_cells=survivors,bits=math.log2(16/len(survivors)) if survivors else None,smallest_attainable_per_feature_p=1/257,smallest_attainable_joint_p=1/193,qualification='Published and previously supplied vector; retrospective finite-grid compatibility only, no mechanical key entropy recovered.'))
    checkpoint('stage4_complete')
if __name__=='__main__':
    os.chdir(ROOT);cmd=sys.argv[1]
    if cmd=='plan':initial_protocol()
    elif cmd=='stage1':stage1()
    elif cmd=='stage2':stage2()
    elif cmd=='stage3':stage3()
    elif cmd=='stage4':stage4()
