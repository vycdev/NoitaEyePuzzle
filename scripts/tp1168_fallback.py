"""Synthetic first-hidden-wall Knuth sampling; request only with supported <=10x cap forecast."""
from tp1168_campaign import *
from tp1168_jobs import pair as native_pair

def run(batch=0):
    clock('stage2_fallback_before',batch=batch);lad=read(R/'LADDER1168.json');wall=next((r for r in lad['rows'] if r['rung'] in ('C24','C12','M24','R') and r['status']=='WALL'),None)
    if wall is None:write(R/'FALLBACK1168.json',dict(status='NOT_NEEDED_NO_HIDDEN_WALL'));return
    remaining=clock('stage2_fallback_call_before',batch=batch);awake=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();cap=min(600,int((11400-awake-2720) if batch==0 else (12000-awake-15)))
    if cap<60:write(R/'FALLBACK1168.json',dict(status='UNRUN_TIME_LIMIT',reason='Reserve45minutes stage4 and20minute closeout.'));return
    rows=native_pair([(dict(rung_packet('pilot'+str(i),wall['rung'],cap),knuth_samples=16 if batch==0 else 64,sampling_seed=1168200000+1000*batch+i),f'Knuth{batch}_{wall["rung"]}_pilot{i}') for i in range(2)])
    estimates=[]
    for row in rows:
        samples=row['progress'].get('Knuth_samples',[]);completed=[s for s in samples if s['complete_root_to_leaf']];logs=[s['log10_node_estimate_or_truncated_partial'] for s in completed];rate=row['progress'].get('nodes_per_second',0)
        if logs and rate>0:
            top=max(logs);logmean=top+math.log10(sum(10**(v-top) for v in logs)/len(logs));logseconds=logmean-math.log10(rate)
        else:logmean=logseconds=None
        relative_se=None
        if len(logs)>=2:
            top=max(logs);scaled=[10**(v-top) for v in logs];mean=sum(scaled)/len(scaled);relative_se=math.sqrt(sum((v-mean)**2 for v in scaled)/(len(scaled)-1)/len(scaled))/mean
        maxdepth=max((s['depth'] for s in completed),default=0)
        estimates.append(dict(tag=row['tag'],relative_standard_error=relative_se,maximum_sample_depth=maxdepth,complete_samples=len(completed),truncated_samples=len(samples)-len(completed),log10_mean_nodes=logmean,log10_forecast_seconds=logseconds,forecast_scope='Knuth estimate of canonical sorted diagnostic tree; time conversion extrapolates observed node rate, not a proven bound.',within10x600=logseconds is not None and logseconds<=math.log10(6000)))
    ready=bool(estimates) and all(e['complete_samples']>=16 and e['truncated_samples']==0 and e['within10x600'] and e['log10_forecast_seconds']>=math.log10(600) and e['relative_standard_error'] is not None and e['relative_standard_error']<=.5 and e['maximum_sample_depth']>=20 for e in estimates)
    result=dict(status='SAMPLED',rung=wall['rung'],original_wall=[dict(tag=r['tag'],seconds=r['seconds'],progress=r['progress']) for r in wall['plants']],rows=rows,estimates=estimates,request_ready=ready,forecast_qualification='At least16complete walks, none truncated, relative SE<=.5, sampled depth>=20 and600–6000s point forecast. Shallow or unstable samples do not justify a request; no finite-sample tail bound claimed.',scope='Truncated samples are partial estimates, not complete-tree estimates. No request without supported completion forecast. Search-branch horizons are not certified full solutions.')
    write(R/('FALLBACK1168.json' if batch==0 else f'FALLBACK_EXTRA{batch}_1168.json'),dict(result,batch=batch))
    if ready and batch==0:write(R/'REQUEST_DRAFT_1168_READY.json',dict(status='READY_FOR_LANE3',rung=wall['rung'],frozen_decoder=pin(R/'DECODER_FREEZE1168.json'),fallback=pin(R/'FALLBACK1168.json'),budget_seconds=6000,submission='Lane3 owns submission; none submitted here.'))
    clock('stage2_fallback_checkpoint')
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 0)
