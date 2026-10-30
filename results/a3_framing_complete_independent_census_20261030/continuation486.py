#!/usr/bin/env python3
"""Corrective replay of step486: same frozen model, input and random schedules.
No historical file is read until this replay's numerical output is sealed.
"""
import json,hashlib,datetime,time,pathlib,shutil,itertools
import census as c
import run as r
import adapter486 as a
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'/'continuation486'
C=P/'continuation486_receipts'
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def emit(label,**details):
 d={'stage':label,'utc':stamp(),**details};print(json.dumps(d,sort_keys=True),flush=True);return d
def dump(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_serialized(v,g,actions,n):
 # Serialize geometry, one assignment and real forward streams, then deserialize
 # into a separate inverse engine and recompute all lengths and pair openings.
 geo=r.geometry_report(g); paths=c.labels_for(v,g,True)
 streams=[c.encode(p,actions,n) for p in paths]
 packet=json.loads(json.dumps({'geometry':geo,'assignment':v,'streams':streams}))
 assert tuple(packet['assignment'])==v
 assert packet['geometry']==json.loads(json.dumps(geo))
 for i,s in enumerate(packet['streams']):
  assert r.independent_decode(s,actions,n,3)==paths[i]
  assert len(s)==geo['scaled_lengths'][i]
 for i,j in itertools.combinations(range(9),2):
  left,right=packet['streams'][i],packet['streams'][j]
  k=next((k for k,(x,y) in enumerate(zip(left,right)) if x!=y),min(len(left),len(right)))
  assert k==(c.M[i][j]+3)//4
 return packet

def mutations(expected,rebuilt):
 for name in ('lengths','count','product','prose'):
  x=json.loads(json.dumps(expected))
  if name=='lengths':x['geometry']['lengths'][0]+=1
  elif name=='count':x['a3_legal']-=1
  elif name=='product':x['a3_product']-=1
  else:x['law']='mutated prose'
  envelope={'payload':x,'sha256':hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()}
  assert envelope['sha256']==hashlib.sha256(json.dumps(envelope['payload'],sort_keys=True).encode()).hexdigest()
  try:r.validate_report(envelope['payload'],rebuilt)
  except ValueError:continue
  raise AssertionError('rehashed mutation accepted: '+name)

def main():
 start=time.monotonic();emit('start',awake_cap=10800,delivery_reserve=1200)
 g=c.derive();a2,p2,t2=c.counters(2,g[2],g[3]);assign,p3,t3=c.counters(3,g[2],g[3]);assert (len(a2),len(assign),p3)==(0,7776,7776)
 controls=r.readiness(g,assign);binary=r.binary_refinement(g)
 # Equal-depth forks under a common shallower split: 01 and 23 at depth 2,
 # and all cross-group LCPs zero. Distinct forks share the same depth.
 equal=[2,0,0,0,0,2]
 equal_paths=[[0,0,0,0],[0,0,1,0],[1,0,0,0],[1,0,1,0]]
 equal_actions=[row[0] for row in c.legal_actions(4,2)]
 equal_streams=[c.encode(path,equal_actions,4) for path in equal_paths]
 equal_observed=[]
 for i,j in itertools.combinations(range(4),2):
  equal_observed.append(next((k for k,(x,y) in enumerate(zip(equal_streams[i],equal_streams[j])) if x!=y),4))
 for path,stream in zip(equal_paths,equal_streams):assert r.independent_decode(stream,equal_actions,4,2)==path
 assert equal_observed==equal
 for n in (4,5):
  acts=[row[0] for row in c.legal_actions(n,3)]
  r.factorcheck(acts,n)
  for v in (assign[0],assign[17],assign[-1]):verify_serialized(v,g,acts,n)
  for v in (assign[0],assign[-1]):r.one(v,g,acts,n,hashlib.sha256())
 # Rehearse full report with synthetic, fully formed physical records.
 pre=[r.run_cases(assign[:3],g,n,0,486100000+1000*(n-4)) for n in (4,5)]
 # To rehearse the production historical adapter without a producer answer,
 # populate a schema fixture with the historical-size expected counters and
 # random-plant counts from this task's declared specification.
 fixture_own=json.loads(json.dumps(r.report(g,assign,pre,binary)))
 for x in fixture_own['census']:
  x['assignments']=len(assign);x['random']=[{} for _ in range(32)]
 fixture=a.synthetic_receipt(fixture_own,g)
 assert a.verify(json.loads(json.dumps(fixture)),fixture_own,g)['original_openings']==36
 # Actual comparison adapter must reject both a corrupted scaled opening and
 # a corrupted receipt count, even if an enclosing digest is recomputed.
 for field in ('opening','count'):
  bad=json.loads(json.dumps(fixture))
  if field=='opening':bad['scaled_lcp_upper_triangle'][0]+=1
  else:bad['census'][1]['global_assignments_legal']-=1
  envelope={'payload':bad,'sha256':hashlib.sha256(json.dumps(bad,sort_keys=True).encode()).hexdigest()}
  assert envelope['sha256']==hashlib.sha256(json.dumps(envelope['payload'],sort_keys=True).encode()).hexdigest()
  try:a.verify(envelope['payload'],fixture_own,g)
  except (AssertionError,ValueError):continue
  raise AssertionError('adapter mutation accepted')
 rehearsal=r.report(g,assign,pre,binary)
 directory=G/'rehearsal_empty';shutil.rmtree(directory,ignore_errors=True);directory.mkdir(parents=True)
 assign_rebuilt,_,_=c.counters(3,g[2],g[3]);assert assign_rebuilt==assign
 pre2=[r.run_cases(assign_rebuilt[:3],c.derive(),n,0,486100000+1000*(n-4)) for n in (4,5)]
 rebuilt=r.report(c.derive(),assign_rebuilt,pre2,r.binary_refinement(c.derive()))
 dump(directory/'report.json',rebuilt);r.validate_report(json.loads((directory/'report.json').read_text()),rehearsal)
 mutations(rehearsal,rebuilt)
 rehearsal_receipt=emit('rehearsal_complete',serialized_geometry_assignment_streams=True,original_and_scaled=True,report_and_empty_rebuild=True,real_schema_adapter_synthetic=True,controls=controls,equal_depth_forks=True)
 dump(C/'REHEARSAL.json',rehearsal_receipt)
 # Freeze after rehearsal and before pilot or census; the original methods and
 # original schedules remain fixed, so this is a replay, not new blind data.
 source={x:sha(P/x) for x in ('census.py','run.py','adapter486.py','continuation486.py')}
 freeze=emit('freeze',source_sha256=source,law='identity reset and shuffle; emit at reader then pull by even action; original fork fill rule',schedules={'pilot':[486100000,486101000],'census':[486102000,486103000]},replay_of_original_seed_schedule=True)
 dump(C/'FREEZE.json',freeze)
 ps=time.monotonic();emit('pilot_start')
 pilot=[r.run_cases(assign[:256],g,n,2,486100000+1000*(n-4)) for n in (4,5)]
 pilotreport=r.report(g,assign,pilot,binary)
 pilot2=[r.run_cases(assign[:256],c.derive(),n,2,486100000+1000*(n-4)) for n in (4,5)]
 pilotrebuilt=r.report(c.derive(),assign,pilot2,r.binary_refinement(c.derive()))
 r.validate_report(pilotreport,pilotrebuilt);mutations(pilotreport,pilotrebuilt)
 pilotsecs=(time.monotonic()-ps)/2
 forecast=2*pilotsecs*7776/256+1200
 assert forecast < 10800-(time.monotonic()-start)
 dump(G/'pilot.json',pilotreport)
 dump(C/'PILOT.json',emit('pilot_complete',assignments_per_n=256,plants_per_n=2,seconds_for_one_pilot=pilotsecs,forecast_with_reserve=forecast,status='PASS'))
 emit('census_start')
 results=[r.run_cases(assign,g,n,32,486102000+1000*(n-4)) for n in (4,5)]
 report=r.report(g,assign,results,binary);dump(G/'sealed_census.json',report)
 seal=emit('census_sealed',sha256=sha(G/'sealed_census.json'),assignments_per_n=7776,random_per_n=32)
 dump(C/'SEAL.json',seal)
 # A new empty owned destination: regenerate both assignment counters,
 # physical streams, random replay, factorizations and full numerical prose.
 emit('rebuild_start');dest=G/'empty_rebuild';shutil.rmtree(dest,ignore_errors=True);dest.mkdir()
 g2=c.derive();a22,_,_=c.counters(2,g2[2],g2[3]);a32,_,_=c.counters(3,g2[2],g2[3]);assert a2==a22 and assign==a32
 results2=[r.run_cases(a32,g2,n,32,486102000+1000*(n-4)) for n in (4,5)]
 report2=r.report(g2,a32,results2,r.binary_refinement(g2));dump(dest/'census.json',report2)
 r.validate_report(report2,report);assert sha(dest/'census.json')==seal['sha256']
 dump(C/'REBUILD.json',emit('rebuild_complete',sha256=sha(dest/'census.json'),status='PASS'))
 # The receipt was already known from the prior attempt. This read is after
 # this replay's seal and rebuild, but does not restore blinding retroactively.
 emit('historical_comparison_start')
 hp=P.parent/'k0_unicity_v2_a3_20261030'/'FRAMING_CONTROL.json'
 historical=json.loads(hp.read_text());comparison=a.verify(historical,report,g)
 theory=(hp.parent/'THEORY.md').read_text();assert 'arity' in theory and '0,10,11' in theory
 comparison.update({'status':'PASS','earlier_historical_access':'occurred before this corrective replay; original independent seal predated that access','binary_sibling_order':'different valid 0/10/11 child order; same three-fork lower bound and 234 unique positions','replay_awake_seconds':time.monotonic()-start})
 dump(C/'COMPARISON.json',comparison)
 dump(C/'FINISH.json',emit('finished',status='PASS corrective replay',seconds=time.monotonic()-start))
if __name__=='__main__':main()
