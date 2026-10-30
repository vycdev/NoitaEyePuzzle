"""Excluded timing-cohort audit and the frozen feasibility gate."""
import datetime,json,os,pathlib,subprocess,time
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
from pipeline691 import clock,D,G,DEADLINE
from slow691 import discover,lags
from scorer691 import graph_bfs,passage_edges
from consumer691 import consume

def main():
    clock('pilot_representative_before');t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',"const f=require('./results/undelayed_repeat_null_point_20261030/factory691.cjs');f.source(691300000,691000000)"],check=True,cwd=D.parents[1],stdout=subprocess.DEVNULL);setup=time.monotonic()-t
    jobs=json.loads((G/'timing_jobs.json').read_text());trial_ids=list(dict.fromkeys(x['trial'] for x in jobs))[:2];selected=[]
    with (G/'timing_packets.jsonl').open() as f:
        for line in f:
            p=json.loads(line)
            if p['trial'] in trial_ids:selected.append(p)
    assert len(selected)==8 and {p['language'] for p in selected}=={'en','fi'}
    t=time.monotonic();successful=0
    for p in selected:
        if p.get('status')=='NULL_CAP':continue
        h=discover(p['S']);assert h==p['H'];assert lags(p['S'])==__import__('scorer691').lag(p['S']);assert graph_bfs(passage_edges(h))==__import__('scorer691').graph_union(passage_edges(h));successful+=1
    slow=time.monotonic()-t
    regen_jobs=[q for q in jobs if q['trial'] in trial_ids];(G/'pilot_regen_jobs.json').write_text(json.dumps(regen_jobs));regen_path=G/'pilot_regen_packets.jsonl';t=time.monotonic()
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'runner691.cjs'),str(G/'pilot_regen_jobs.json'),str(regen_path),str(DEADLINE-1200)],check=True,timeout=300,env=os.environ.copy())
    regenerated=[json.loads(x) for x in regen_path.read_text().splitlines()];assert selected==regenerated;regen=time.monotonic()-t
    t=time.monotonic();summary=consume(G/'timing_jobs.json',G/'timing_rows.jsonl',G/'timing_summary');report=time.monotonic()-t
    v=json.loads((D/'TIMING_CHECKPOINT.json').read_text());remaining=clock('pilot_feasibility');gen_full=setup+max(0,v['generation_seconds']-setup)*64;score_full=v['row_processing_seconds']*64;slow_full=slow*8;regen_full=setup+max(0,regen-setup)*4
    projected=gen_full+score_full+slow_full+regen_full+report;doubled=2*projected+1200;ok=doubled<=5400 and doubled<=remaining
    receipt={'status':'PASS' if ok else 'TIME_GATE_FAILED','allocated_roles':256,'source_blocks':64,'counts':v['counts'],'independent_audit_characters':v['audited_characters'],'slow_distinct_blocks':trial_ids,'slow_roles':successful,'regenerated_blocks':trial_ids,'regenerated_roles':len(regenerated),'exact_packet_or_cap_replay':True,'seconds':{'setup_once':setup,'generation_64':v['generation_seconds'],'score_audit_64':v['row_processing_seconds'],'score_only_64':v['score_seconds'],'physical_null_audit_64':v['audit_seconds'],'slow_eight_roles':slow,'regeneration_two_blocks':regen,'reporting_64':report,'projected_main_generation':gen_full,'projected_main_scoring_and_audit':score_full,'projected_validation_slow':slow_full,'projected_validation_regen':regen_full,'projected_reporting':report,'projected_full_remaining':projected,'doubled_with_1200_reserve':doubled,'limit':5400,'hard_cap_remaining':remaining},'projection':'Setup charged once, per-block generation excludes setup. Row processing and audits extrapolated once per block; eight measured slow roles scaled to 64; two measured regenerated blocks scaled to eight with one setup. Reporting cost charged once; no skipped-row cost multiplied.'}
    (D/'PILOT_691.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');clock('pilot_checkpoint');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
