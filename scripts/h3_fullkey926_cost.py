"""Deterministic extended timing on existing pilot inputs only."""
from h3_fullkey926_native import *
def run():
 checkpoint('stage4_timing_before');t=time.monotonic();base=G/'pilot';manifest=read(base/'MANIFEST.json');pilot=read(R/'PILOT.json');assert pilot['label']=='PILOT_PASS';native=Native();rows=[]
 plan=[]
 for row,old in zip(manifest['rows'],pilot['full_width_shards']):
  inp=read(base/row['input']);ls=inp['labels'];counts=[routecount(27,int(r),tuple([-1]*6)) for r,_,_ in ls]
  indices=[0,len(ls)-1,len(ls)//4,len(ls)//2,3*len(ls)//4,max(range(len(ls)),key=lambda j:counts[j]),min(range(len(ls)),key=lambda j:counts[j]),ls.index(old['route_affine_shard'])]
  plan.append(dict(case=row['case'],labels=[ls[j] for j in dict.fromkeys(indices)]))
 write(R/'COST_PLAN.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_protocol_sha256=sha(R/'GATE_H3_A27.md'),plan=plan,numerical_cap_seconds=900,formula='empirical min/max workload and fastest / (slowest/1.5) rate, two workers; conservative +0.5h'))
 for row,pp in zip(manifest['rows'],plan):
  inp=read(base/row['input'])
  for ls in pp['labels']:
   assert time.monotonic()-t<850,'EXTENDED_TIMING_CAP'
   s=native.search(inp['ciphertext'],[-1]*6,[ls],cap=45)
   rows.append(dict(case=row['case'],kind=row['kind'],label=ls,words=s['tested_words'],expected_words=s['expected_words'],seconds=s['seconds'],complete=not s['capped'],base_survivors=s['base_survivors'],readable_keys=sum(h['accepted'] for h in s['hits']),candidate_hash=digest([dict(key=h['key'],plaintext_hash=digest(h['plaintext']),accepted=h['accepted']) for h in s['hits']])))
   write(G/'timing_rows.json',rows)
   if s['capped']:raise RuntimeError('TIMING_SHARD_INCOMPLETE')
 rates=[r['words']/r['seconds'] for r in rows];plants=[r['full_width_words'] for r in manifest['rows'] if r['kind']=='PLANT'];nulls=[r['full_width_words'] for r in manifest['rows'] if r['kind']!='PLANT']
 lo_work=4*min(plants)+5*min(nulls);hi_work=4*max(plants)+5*max(nulls)
 lo=lo_work/max(rates)/7200;hi=hi_work/(min(rates)/1.5)/7200+.5
 out=dict(label='FORECAST_FITS' if hi<=44 else 'GATE_TOO_BIG',shards=rows,completed_shards=len(rows),words=sum(r['words'] for r in rows),seconds=sum(r['seconds'] for r in rows),minimum_rate=min(rates),maximum_rate=max(rates),workload_low=lo_work,workload_conservative=hi_work,two_future_workers=2,forecast_range_hours=[lo,hi],conservative_rate=min(rates)/1.5,nominal_keys_per_case=27**6*82*83,all_nominal_nine_case_envelope_hours=9*(27**6*82*83)/(min(rates)/1.5)/7200+.5,forecast_is_bound=False,future_input_label_counts_unknown=True,gate_generated=False,eye_run=False,plan_sha256=sha(R/'COST_PLAN.json'))
 write(R/'COST.json',out);charge('stage4_extended_timing',time.monotonic()-t);checkpoint('stage4_timing_complete',label=out['label'],hours=hi,words=out['words'])
if __name__=='__main__':run()
