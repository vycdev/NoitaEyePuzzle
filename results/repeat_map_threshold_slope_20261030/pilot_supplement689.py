import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,pathlib,time,datetime,hashlib
import analysis689 as a,rebuild689 as b,audit689 as audit,pilot689 as p
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
def sig(x):
 if isinstance(x,dict):return {str(k):sig(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [sig(v) for v in x]
 if isinstance(x,float):return float(format(x,'.10g'))
 return x

def main():
 p.clock('supplement_pilot_before');t=time.monotonic();jobs=json.load(open(p.src/'jobs.json'));ids=json.load(open(D/'PILOT.json'))['trials'];packets=[];raw=[]
 with open(p.src/'packets.jsonl') as pf,open(p.src/'rows.jsonl') as rf:
  for pl,rl in zip(pf,rf):
   x=json.loads(pl);y=json.loads(rl)
   if x['trial'] not in ids:break
   packets.append(x);raw.append(y)
 assert len(packets)==90 and len({x['book']['id'] for x in packets})==9;setup=time.monotonic()-t
 t=time.monotonic();rows=[a.event_row(x,y) for x,y in zip(packets,raw)];graph=time.monotonic()-t
 t=time.monotonic();chars=sum(audit.check_physical(x) for x in packets[:10]);physical=time.monotonic()-t
 real=audit.check_physical;audit.check_physical=lambda p:None
 t=time.monotonic();audits=[audit.audit(x,y) for x,y in zip(packets[:10],raw[:10])];discovery=time.monotonic()-t;audit.check_physical=real
 regen,n=p.replay(set(ids[:2]),jobs,packets,'pilot_supplement_replay');assert n==10
 t=time.monotonic();u=a.summarize(rows);m1=a.markdown(u);t1=time.monotonic()-t
 t=time.monotonic();v=b.tables(rows);m2=b.render(v);assert sig(u)==sig(v) and m1==m2;t2=time.monotonic()-t
 directory=G/'pilot_supplement';directory.mkdir(exist_ok=False);(directory/'report.json').write_text(json.dumps(sig(u),sort_keys=True));(directory/'rebuild.json').write_text(json.dumps(sig(v),sort_keys=True));(directory/'report.md').write_text(m1);(directory/'rebuild.md').write_text(m2)
 # Measured real full pass and validation supersede extrapolations; double both with 20-minute reserve.
 census=json.load(open(D/'CENSUS_SEAL.json'))['seconds'];validation=json.load(open(D/'VALIDATION.json'))['elapsed_seconds'];ctl=json.load(open(D/'CONTROLS.json'))['seconds'];estimate=2*(census+validation+ctl);elapsed=p.clock('supplement_pilot_runtime');remaining=5400-elapsed;ok=estimate+1200<=remaining and estimate+1200<=10800-elapsed
 out={'status':'PASS' if ok else 'STOP_RUNTIME','trials':ids,'books':sorted({x['book']['id'] for x in packets}),'packets':90,'sampled_physical_packets':10,'sampled_physical_characters':chars,'audits':audits,'seed_replay_objects':n,'independent_report_match_before_repeated_census':True,'decimal_rule':'10 significant digits in canonical JSON; Markdown interval and p 8 significant digits','timing_seconds':{'setup_io':setup,'graph_90':graph,'physical_10':physical,'independent_discovery_floor_lag_10':discovery,'seed_regeneration_10':regen,'pilot_consumer':t1,'independent_pilot_consumer':t2,'full_allocation_rehearsal':ctl,'observed_first_census':census,'observed_first_validation':validation,'twice_remaining_estimate':estimate,'delivery_reserve':1200,'remaining_90_minute_target':remaining},'prior_pass_policy':'Earlier census preserved as first-pass receipt; this complete timing/report checkpoint precedes a fresh rebuild of the same exposed carriers.'}
 (D/'PILOT_SUPPLEMENT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');p.clock('supplement_pilot_checkpoint');print(json.dumps(out['timing_seconds']),out['status'],flush=True)
if __name__=='__main__':main()
