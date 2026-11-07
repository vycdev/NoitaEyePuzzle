"""Exact-integer review of frozen synthetic Knuth walks; no solver/input/search change.

The native long-double estimate can overflow on deep walks on this ABI.
Its recorded branch arities fully determine the same estimator. Python integer
products recover it exactly before a final logarithm. All raw outputs survive.
"""
from tp1168_common import *

def log_nodes(arities):
    weight=total=1
    for b in arities:weight*=b;total+=weight
    return math.log10(total)

def review(batch):
    from tp1168_campaign import check_freeze
    check_freeze();lad=read(R/'LADDER1168.json');wall=next(r for r in lad['rows'] if r['rung'] in ('C24','C12','M24','R') and r['status']=='WALL')
    tags=[f'Knuth{batch}_{wall["rung"]}_pilot{i}' for i in range(2)];paths=[R/f'CALL_{tag}.json' for tag in tags]
    if not all(p.exists() for p in paths):
        from tp1168_campaign import rung_packet
        from tp1168_jobs import pair
        awake=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();cap=min(600,int((11400-awake-2720) if batch==0 else (12000-awake-15)))
        clock('Knuth_frozen_calls_before',batch=batch,cap=cap)
        if cap<60:return
        jobs=[(dict(rung_packet('pilot'+str(i),wall['rung'],cap),knuth_samples=16 if batch==0 else 64,sampling_seed=1168200000+1000*batch+i),tags[i]) for i in range(2) if not paths[i].exists()]
        pair(jobs)
    if not all(p.exists() for p in paths):return
    rows=[read(p) for p in paths];estimates=[];recomputed=0
    for row in rows:
        samples=row['progress'].get('Knuth_samples',[]);completed=[s for s in samples if s['complete_root_to_leaf']];logs=[]
        for s in completed:
            v=log_nodes(s['arities']);old=s.get('log10_node_estimate_or_truncated_partial');recomputed+=old is None or not math.isfinite(old)
            if old is not None and math.isfinite(old):assert abs(old-v)<1e-8
            logs.append(v)
        rate=row['progress'].get('nodes_per_second',0);logmean=logseconds=relative_se=None
        if logs and rate>0:
            top=max(logs);scaled=[10**(v-top) for v in logs];mean=sum(scaled)/len(scaled);logmean=top+math.log10(mean);logseconds=logmean-math.log10(rate)
            if len(logs)>1:relative_se=math.sqrt(sum((v-mean)**2 for v in scaled)/(len(scaled)-1)/len(scaled))/mean
        implicit=int(row['status']=='CAPPED' and all(s['complete_root_to_leaf'] for s in samples))
        estimates.append(dict(tag=row['tag'],complete_samples=len(completed),truncated_samples=len(samples)-len(completed)+implicit,unreported_capped_activity=bool(implicit),log10_mean_nodes=logmean,log10_forecast_seconds=logseconds,relative_standard_error=relative_se,maximum_sample_depth=max((s['depth'] for s in completed),default=0),within10x600=logseconds is not None and logseconds<=math.log10(6000),forecast_scope='Same frozen Knuth estimator, exact Python integer branch products. Conversion uses observed node rate; no tail bound or proven time guarantee.'))
    ready=all(e['complete_samples']>=16 and e['truncated_samples']==0 and e['within10x600'] and e['log10_forecast_seconds']>=math.log10(600) and e['relative_standard_error'] is not None and e['relative_standard_error']<=.5 and e['maximum_sample_depth']>=20 for e in estimates)
    result=dict(status='SAMPLED',batch=batch,rung=wall['rung'],original_wall=[dict(tag=r['tag'],seconds=r['seconds'],progress=r['progress']) for r in wall['plants']],rows=rows,estimates=estimates,request_ready=ready,native_nonfinite_estimates_recomputed=recomputed,dispatcher='Same pinned native binary, mode, rung packet, seed formula, sample counts and cap formula as frozen tp1168_fallback; only estimator arithmetic/reporting is replaced. A capped call without explicit truncated row records one unreported unfinished activity.',arithmetic='Exact Python integer products/sums of original frozen native branch arities; finite native estimates cross-checked to1e-8. No solver/key/model/search/seed/cap change.',forecast_qualification='Same frozen rule:16complete, none truncated, relative SE<=.5, sampled depth>=20 and600–6000s point forecast.',scope='Shallow, unstable or truncated walks do not support a request. Diagnostic canonical tree differs from production traversal order; estimates are not proven bounds.')
    target=R/('FALLBACK1168.json' if batch==0 else f'FALLBACK_EXTRA{batch}_1168.json')
    if target.exists():
        old=read(target);assert old['request_ready']==ready,'Arithmetic correction changed request classification; preserve and audit before any request.'
        raw=R/f'FALLBACK_NATIVE_RAW{batch}_1168.json'
        if not raw.exists():raw.write_bytes(target.read_bytes())
    write(target,result)
    if ready and batch==0:write(R/'REQUEST_DRAFT_1168_READY.json',dict(status='READY_FOR_LANE3',rung=wall['rung'],frozen_decoder=pin(R/'DECODER_FREEZE1168.json'),fallback=pin(target),budget_seconds=6000,submission='Lane3 owns submission; none submitted here.'))
    print('KNUTH_REVIEW',batch,json.dumps(estimates),flush=True)

if __name__=='__main__':
    assert abs(log_nodes([]))<1e-12 and abs(log_nodes([2,3])-math.log10(9))<1e-12
    assert math.isfinite(log_nodes([83]*1000))
    review(int(sys.argv[1]) if len(sys.argv)>1 else 0)
