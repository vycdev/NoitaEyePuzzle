"""Price the sealed puzzle tail sample and rank unsubmitted continuation work."""
from tp1078_common import *
def price():
    clock('stage1_price_before');import numpy as np
    seal=read(R/'PILOT_CHECKPOINT1078.json');assert sha(ROOT/seal['rows']['path'])==seal['rows']['sha256'];rows=read(ROOT/seal['rows']['path'])
    def summary(rr):
        a=np.array([x['wall_seconds']for x in rr],dtype=float)
        return dict(calls=len(rr),mean_seconds=float(a.mean())if len(a)else None,median_seconds=float(np.median(a))if len(a)else None,p90_seconds=float(np.quantile(a,.9))if len(a)else None,p99_seconds=float(np.quantile(a,.99))if len(a)else None,maximum_seconds=float(a.max())if len(a)else None,caps=sum(not x['exhaustive']for x in rr),cap_rate=sum(not x['exhaustive']for x in rr)/len(rr)if rr else None,surviving_calls=sum(x['hits']>0 for x in rr),legal_keys=sum(x['hits']for x in rr))
    groups={k:summary([x for x in rows if x['phase']=='parent'and x['source_kind']==k])for k in ['real','D1','D2']};groups['nulls']=summary([x for x in rows if x['kind']=='null'])
    full=dict(real=485718,D1=485718,D2=48572);strata={}
    for phase in ['parent','null0','null1','null2','null3']:
        for kind in full:strata[phase+'_'+kind]=summary([x for x in rows if x['phase']==phase and x['source_kind']==kind])
    complete=seal['completed']==21004
    batches=read(G/'BATCHES1078.json');bybatch=collections.defaultdict(list)
    for x in rows:bybatch[int(Path(x['receipt_path']).parts[-3].split('_')[1])].append(x)
    effective={};overhead=0.
    for b in batches:
        rr=bybatch[b['batch']];extra=max(0.,b['wall_seconds']-sum(x['wall_seconds']for x in rr));overhead+=extra
        for x in rr:effective[x['name']]=x['wall_seconds']+extra/len(rr)
    # Include measured unchanged Runner checkpoint/drain/closeout overhead.
    # Pilot-only outer manifest writes and per-batch import/setup are excluded.
    observed={(x['phase'],x['source_kind'],x['rank']):effective[x['name']]for x in rows if x['phase']!='control'}
    means={p+'_'+k:(sum(effective[x['name']]for x in rows if x['phase']==p and x['source_kind']==k)/strata[p+'_'+k]['calls']if strata[p+'_'+k]['calls']else None)for p in ['parent','null0','null1','null2','null3']for k in full}
    all_strata=all(v is not None for v in means.values())
    bootstrap=[];hours=None;parent_hours=None
    if all_strata:
        seconds=sum(full[k]*means[p+'_'+k]for p in ['parent','null0','null1','null2','null3']for k in full);hours=seconds/3600
        parent_hours=sum(full[k]*means['parent_'+k]for k in full)/3600
        rng=np.random.default_rng(1078000002)
        arrays={(p,k):np.array([effective[x['name']]for x in rows if x['phase']==p and x['source_kind']==k])for p in ['parent','null0','null1','null2','null3']for k in full}
        for _ in range(4000):bootstrap.append(sum(full[k]*a[rng.integers(len(a),size=len(a))].mean()for(p,k),a in arrays.items())/3600)
        method='Frozen stratified percentile bootstrap over completed calls by phase and source kind;4000replicates. Strata resampled independently; within-rank timing covariance is not represented.'
        if not complete:method+=' Incomplete sample: conditional proxy only; deadline/cap may select completed calls.'
        interval=[float(v)for v in np.quantile(bootstrap,[.025,.975])]
    else:interval=None;method='No price: at least one required parent/source stratum has no completed call.'
    price2=hours/2 if hours is not None else None
    verdict='UNPRICED_INCOMPLETE'if price2 is None else'TAIL_FITS'if price2<=44 else'TAIL_SPLIT'if price2<=168 else'TAIL_TOO_BIG'
    real_rate=groups['real']['surviving_calls']/groups['real']['calls']if groups['real']['calls']else None
    dec=groups['D1']['surviving_calls']+groups['D2']['surviving_calls'];den=groups['D1']['calls']+groups['D2']['calls'];dec_rate=dec/den if den else None
    lead=bool(real_rate is not None and dec_rate is not None and real_rate>dec_rate and groups['real']['surviving_calls'])
    totalcalls=sum(v['calls']for k,v in groups.items());batch=read(G/'BATCHES1078.json');wall=sum(x['wall_seconds']for x in batch);callwall=sum(x['wall_seconds']for x in rows)
    write(R/'PRICE1078.json',dict(status='MEASURED_COMPLETE_SAMPLE'if complete else'INCOMPLETE_SAMPLE_PROXY',verdict=verdict,classes=groups,strata=strata,effective_mean_seconds=means,full_counts=full,full_calls=5100040,worker_hours=hours,two_worker_hours=price2,worker_hours_bootstrap95=interval,two_worker_hours_bootstrap95=[v/2 for v in interval]if interval else None,parent_only_worker_hours=parent_hours,bootstrap_seed=1078000002,bootstrap_replicates=4000,bootstrap_method=method,price_basis='Per-call process wall plus measured unchangedRunner batch overhead allocated equally to calls in each batch. Includes native startup, drainage and Runner checkpoint/closeout; excludes pilot-only outer manifest writes and per-batch import/setup. Two-worker figures assume ideal equal-speed parallelism; no two-worker run was performed. Bootstrap interval reflects the finite sample, not future machine load, within-rank covariance, or worst-case runtime.',completed_calls=totalcalls,synthetic_controls=4,real_survivor_rate=real_rate,decoy_survivor_rate=dec_rate,real_above_decoy_rate=lead,any_eye_or_null_key=any(x['hits']for x in rows if x['phase']!='control'),batch_wall_seconds=wall,sum_call_wall_seconds=callwall,batch_run_overhead_seconds=wall-callwall,call_only_two_worker_hours=sum(full[k]*strata[p+'_'+k]['mean_seconds']for p in ['parent','null0','null1','null2','null3']for k in full)/7200 if all_strata else None,requests_at44h=math.ceil(price2/44)if price2 else None,largest_44h_real_prefix_estimate=min(485718,int(485718*44/price2))if price2 else None,pilot=pin(R/'PILOT_CHECKPOINT1078.json')))
    clock('stage1_price_checkpoint',verdict=verdict,two_worker_hours=price2,bootstrap95=[v/2 for v in interval]if interval else None,classes=groups)
def queue():
    clock('stage2_before');price=read(R/'PRICE1078.json');old=read(ROOT/'results/jobqueue_1056_20261105/JOBQUEUE1056.json');premise=read(CP/'PREMISE1072.json');assert all(x['classification']=='COPY_FREE'for x in premise['consumers'])
    e=read(R/'EYE1078_M69-09.json')if(R/'EYE1078_M69-09.json').exists()else None
    start=e['combined_range'][1]if e else 1739980800
    draft=ROOT/'results/jobqueue_1056_20261105/REQUEST_DRAFT_1021_READY.json';p=old['candidates'][0]
    items=[dict(id='1021_BLK4_A27',request=pin(draft),two_worker_hours=p['two_worker_hours'],native_cap_two_worker_hours=p['two_worker_frozen_cap_hours'],price_basis='Qualified1056four-real-call proxy;29.683h native-cap total;37.104h external-watchdog upper.',decode_attempt='Frozen BLK4 transported A27 menu remainder:1362real+2200decoy calls.',nulls='Previously authenticated400Eye-parent null calls empty;1056null receipts in request hashes.',readiness='READY_UNSUBMITTED',copy_dependence='COPY_FREE contract audited1072',reason='First: tested ready alternate ordering, small measured price and a44h-safe total cap.')]
    if start<2**32:
        rate=e['native_seconds']/e['new_seeds']if e and e['new_seeds']else 7595.006/1739980800
        items.append(dict(id='M69-09_SUFFIX',request=pin(R/'CENSUS_FREEZE1078.json'),two_worker_hours=(2**32-start)*rate/7200,worker_hours=(2**32-start)*rate/3600,decode_attempt=f'Exact source-free seeded-deck census [{start},4294967296).',remaining_range=[start,2**32],nulls=pin(R/'NULLS1078.json'),readiness='READY_FROZEN_ONE_WORKER_RESUME; two-worker estimate ideal split, separate nonoverlap range package required before submission.',copy_dependence='COPY_FREE executable audit1072',reason='Cheap completion of a largely covered finite machine before longer menu work.'))
        if e is not None:
            items[-1].update(coverage_receipt=pin(R/'EYE1078_M69-09.json'),resume_helper=pin(ROOT/'scripts/tp1078_resume09.py'),one_worker_resume_command=[PY,'-B','scripts/tp1078_resume09.py','--begin',str(start),'--end','4294967296','--seconds','3600','--out',f'generated/tp1078/future_m69_09_{start}'],resume_preflight='Append --preflight; zero numerical calls. Do not execute production continuation in step1078.')
    # Current finite queue: the three still-uncensused989machines, in priced order.
    q=read(OLD/'REQUEST_DRAFT_989.json')
    for name in ['M69-03','M69-10','M69-04']:
        z=next(x for x in q['rows']if x['id']==name)
        items.append(dict(id=name,request=pin(OLD/'REQUEST_DRAFT_989.json'),two_worker_hours=(z['forecast_machine_hours']+z['forecast_null_hours'])/2,price_basis='Frozen989supplied-key/synthetic timing forecast; ideal2-way seed split, not a measured Eye price.',decode_attempt=f'Exact source-free frozen seed law {name}, whole [0,4294967296).',remaining_range=[0,2**32],nulls=dict(seeds=z['eye_null_seeds'],window=z['W'],must_run_and_seal_first=True),readiness='GATED4/4; frozen command ready; normal null-first packaging and2-way range split needed before slot submission.',copy_dependence='COPY_FREE executable audit1072',reason='Independent finite seed law; source-free and cheaper than a long natural-crib tail.'))
    tailrequest=R/'REQUEST_DRAFT_1078_READY.json'if(R/'REQUEST_DRAFT_1078_READY.json').exists()else TAIL/'REQUEST_DRAFT_1059_READY.json'
    items.append(dict(id='1059_ENGLISH_KALEVALA_TAIL',request=pin(tailrequest),two_worker_hours=price['two_worker_hours'],bootstrap95=price['two_worker_hours_bootstrap95'],verdict=price['verdict'],decode_attempt='Exact A4/A27 English Kalevala R0 positional crib tail; matchedD1,D2 and four1059parent null passes.',nulls=pin(TAIL/'TAIL_NULL_PLAN1059.json'),readiness='READY_UNSUBMITTED1worker1059;2worker storage-only driver adaptation/replay required before production.'if tailrequest.parent==TAIL else'READY_UNSUBMITTED',copy_dependence='COPY_FREE acceptance contract audited1072; natural-source crib prior remains explicit.',reason='Place after shorter source-free domains; measured uniform tail price replaces the early three-call proxy.'))
    for i,item in enumerate(items,1):item['priority']=i
    if e is not None and(R/'JOBQUEUE1078.json').exists()and not read(R/'JOBQUEUE1078.json')['stage3_final']:
        shutil.copyfile(R/'JOBQUEUE1078.json',R/'JOBQUEUE_BEFORE_STAGE3_1078.json')
    write(R/'JOBQUEUE1078.json',dict(status='RANKED_UNSUBMITTED',as_of_utc=dt.datetime.now(dt.timezone.utc).isoformat(),stage3_final=e is not None,ordering_rule='1021ready first; finish09ifpending; independent03/10/04in frozen cost order; long natural-tail request last. Decode-value judgment, not calibrated success probabilities.',items=items,completed_removed=['M69-01','M69-02','M69-05']+(['M69-09']if start==2**32 else[]),copy_premise=pin(CP/'PREMISE1072.json'),pilot_price=pin(R/'PRICE1078.json'),collector=pin(ROOT/'results/m69run_1064_20261105/COLLECT1009_READY.json'),submission='No submission. After terminal1009status, collect withCOLLECT1009_READY before choosing the first ready request. Never open running1009copy or protected outputs.',old_queue=pin(ROOT/'results/jobqueue_1056_20261105/JOBQUEUE1056.json')))
    clock('stage2_checkpoint',order=[x['id']for x in items],remaining09=[start,2**32])
if __name__=='__main__':{'price':price,'queue':queue}[sys.argv[1]]()
