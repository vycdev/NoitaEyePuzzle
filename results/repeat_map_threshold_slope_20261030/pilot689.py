import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,time,pathlib,datetime,subprocess,hashlib
import analysis689 as a, rebuild689 as b, audit689 as audit
D=pathlib.Path(__file__).resolve().parent; G=D/'generated';F=G/'factory';src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main');start=datetime.datetime.fromisoformat('2026-10-30T11:45:04+00:00'); cap=10800;target=5400;reserve=1200
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-start).total_seconds(); assert elapsed<cap-reserve,stage
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
 return elapsed
def canon(x):
 if isinstance(x,dict):return {str(k):canon(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [canon(v) for v in x]
 if isinstance(x,float):return round(x,12)
 return x
def replay(trials,jobs,saved,name):
 g=F/name;g.mkdir(exist_ok=False);js=[q for q in jobs if q['trial'] in trials]; (g/'jobs.json').write_text(json.dumps(js))
 env=os.environ.copy(); env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(F/'generated/public'),TMPDIR=str(F/'tmp'),XDG_CACHE_HOME=str(F/'cache'));(F/'tmp').mkdir(exist_ok=True);(F/'cache').mkdir(exist_ok=True)
 cmd=['node','--single-threaded','--v8-pool-size=1',str(F/'worker661.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(start.timestamp()+cap-reserve)]
 begin=time.monotonic();subprocess.run(cmd,env=env,check=True,timeout=cap-reserve-clock(name+'_worker_before'));elapsed=time.monotonic()-begin
 with (g/'packets.jsonl').open() as f: regenerated=[json.loads(l) for l in f]
 assert regenerated==[p for p in saved if p['trial'] in trials];return elapsed,len(regenerated)
def main():
 clock('pilot_before'); t=time.monotonic();jobs=json.load(open(src/'jobs.json')); picked=list(dict.fromkeys(x['trial'] for x in jobs))[:18]; assert len(picked)==18
 packets=[]; raw=[]
 with open(src/'packets.jsonl') as pf,open(src/'rows.jsonl') as rf:
  for pl,rl in zip(pf,rf):
   p=json.loads(pl);r=json.loads(rl)
   if p['trial'] not in picked:break
   packets.append(p);raw.append(r)
 assert len(packets)==90 and len(set(p['book']['id'] for p in packets))==9 and sum(p['language']=='en' for p in packets)==45
 setup=time.monotonic()-t;t=time.monotonic();compact=[a.event_row(p,r) for p,r in zip(packets,raw)];graph=time.monotonic()-t
 t=time.monotonic();audited=[audit.audit(p,r) for p,r in zip(packets[:10],raw[:10])];slow=time.monotonic()-t
 regen,n=replay(set(picked[:2]),jobs,packets,'pilot_replay');assert n==10
 t=time.monotonic();first=a.summarize(compact);md=a.markdown(first);firsttime=time.monotonic()-t
 t=time.monotonic();second=b.tables(compact);md2=b.render(second);assert canon(first)==canon(second) and md==md2;secondtime=time.monotonic()-t
 out=G/'pilot';out.mkdir(exist_ok=False);(out/'rows.json').write_text(json.dumps(compact,sort_keys=True));(out/'REPORT.json').write_text(json.dumps(canon(first),sort_keys=True));(out/'REPORT.md').write_text(md);(out/'REBUILD.json').write_text(json.dumps(canon(second),sort_keys=True));(out/'REBUILD.md').write_text(md2)
 # Include measured one-pass main I/O, graph work, slow sample/80, regeneration/40,
 # and full-allocation consumers as measured in the rehearsal; double all.
 ctl=json.load(open(D/'CONTROLS.json'))['seconds']; auth=json.load(open(D/'INPUTS.json'))['elapsed_seconds']; forecast=2*(auth+graph*45056/90+slow*80/10+regen*40/10+ctl*2); elapsed=clock('pilot_runtime_check');left=target-elapsed;ok=forecast+reserve<=left and forecast+reserve<=cap-elapsed
 v={'status':'PASS' if ok else 'STOP_RUNTIME','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'trials':picked,'books':sorted(set(p['book']['id'] for p in packets)),'languages':{'en':9,'fi':9},'packets':90,'slow_audits':audited,'seed_regenerated_packets':n,'timing_seconds':{'setup_and_sample_io':setup,'graph_90':graph,'slow_10_including_physical':slow,'regenerate_10':regen,'pilot_consumer':firsttime,'independent_report_consumer':secondtime,'full_allocation_rehearsal':ctl,'authenticated_full_io':auth,'doubled_remaining_forecast':forecast,'delivery_reserve':reserve,'remaining_90_minute_target':left},'independent_pilot_report_rebuild_before_census':True,'event_based_selection':False}
 (D/'PILOT.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n');clock('pilot_checkpoint');print(json.dumps(v['timing_seconds'],indent=2));print(v['status'])
if __name__=='__main__':main()
