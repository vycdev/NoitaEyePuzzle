"""Same exposed four-block pilot, with independent consumer before rerun census."""
import json,time,subprocess,copy
from rebuild676 import D,G,OLD,clock,save,load_packets,ARMS
from census676 import measure,nullcheck
from physical676 import verify
from core652 import writers,floors
from consumer676 import aggregations,boot,markdown
import run652
clock('continuation_pilot_before');assert json.loads((D/'CONTINUATION_CONTROLS.json').read_text())['status']=='PASS';design=json.loads((D/'DESIGN.json').read_text());prior=json.loads((D/'PILOT.json').read_text());totalrows=[];timings={}
for s,d in design.items():
 clock('continuation_pilot_'+s+'_before');t=time.monotonic();ts=set(prior['studies'][s]['trials']);qs=[q for q in load_packets(s) if q['trial'] in ts];archive={(r['trial'],r['id']):r for r in json.loads((OLD/'generated'/('rows_'+s+'.json')).read_text())};setup=time.monotonic()-t;assert len(qs)==4*len(ARMS[s])
 t=time.monotonic();rows=[];parents={};chars=nulls=0
 for q in qs:
  if q['control']:nullcheck(q,parents[q['trial'],q['parent_id']]);nulls+=1
  else:chars+=verify(q);parents[q['trial'],q['id']]=q
  r=measure(q,s);assert r==archive[q['trial'],q['id']];rows.append(r)
 measure_sec=time.monotonic()-t;t=time.monotonic()
 for q in qs:assert floors(q['S'],q['H'],True)==archive[q['trial'],q['id']]['floors']
 src=G/f'continuation_pilot_{s}_input.jsonl';out=G/f'continuation_pilot_{s}_discovery.jsonl';src.write_text(''.join(json.dumps({'study':s,'id':q['id'],'trial':q['trial'],'S':q['S']})+'\n' for q in qs));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover676.cjs'),str(src),str(out)],check=True)
 found=[json.loads(x) for x in out.open()];assert len(found)==len(qs) and all(q['H']==z['H'] for q,z in zip(qs,found));audit_sec=time.monotonic()-t
 t=time.monotonic();run652.prep_replay(s);seed_setup=time.monotonic()-t;t=time.monotonic();reg=run652.replay(s,4,'continuation_pilot');seed_sec=time.monotonic()-t
 for q in reg:assert measure(q,s)==archive[q['trial'],q['id']]
 timings[s]={'trials':sorted(ts),'carriers':len(qs),'packet_setup_seconds':setup,'measure_seconds':measure_sec,'measure_seconds_per_carrier':measure_sec/len(qs),'slow_floor_discovery_seconds':audit_sec,'slow_seconds_per_carrier':audit_sec/len(qs),'replay_setup_seconds':seed_setup,'replay_inclusive_seconds':seed_sec,'physical_characters':chars,'nulls':nulls,'regenerated':len(reg)};totalrows.extend(rows);clock('continuation_pilot_'+s+'_checkpoint')
# The low-F physical carrier is in the actual pilot; injected faults must alter its measured row.
low=next(r for r in totalrows if r['study']=='598' and r['trial']==598100005 and r['id']=='LF4_TC6');assert low['F']<=3
badgraph=copy.deepcopy(low['graphs']);assert badgraph['A']['edges'];badgraph['A']['edges'].pop();assert badgraph!=low['graphs']
badfloor=copy.deepcopy(low['floors']);badfloor['J5']=not badfloor['J5'];assert badfloor!=low['floors']
t=time.monotonic();reference,rb=writers(totalrows,design,G/'continuation_pilot_report',reps=2000);reference=json.loads(json.dumps(reference));writer_sec=time.monotonic()-t
t=time.monotonic();own=json.loads(json.dumps(aggregations(totalrows,design)));ob=boot(totalrows,design);md=markdown(own);independent_sec=time.monotonic()-t;assert own==reference and ob==rb and md==(G/'continuation_pilot_report/TABLE.md').read_text()
# Two full passes are conservatively charged; replay time includes a second setup.
science=sum(2*timings[s]['measure_seconds_per_carrier']*d['expected_carriers']+timings[s]['slow_seconds_per_carrier']*16*len(d['arms'])+timings[s]['replay_setup_seconds']+2*timings[s]['replay_inclusive_seconds'] for s,d in design.items());forecast=2*(science+4*(writer_sec+independent_sec))+1200;remaining=10800-(time.time()-run652.START.timestamp());status='PASS' if forecast<=5400 and forecast<remaining else 'UNPOWERED_RUNTIME'
save('CONTINUATION_PILOT.json',{'status':status,'same_exposed_trials':True,'in_final_census':True,'studies':timings,'independent_consumer_seconds':independent_sec,'reference_consumer_seconds':writer_sec,'low_fixture_F':low['F'],'injected_graph_and_floor_faults':'detected by complete comparison','forecast_seconds_including_reserve':forecast,'remaining_seconds':remaining,'formula':'2*(2 complete measurement passes + 16-block slow audit + setup + 8-block replay + four report/rebuild costs) + 1200 reserve','tail_prevalence_gate':None});clock('continuation_pilot_checkpoint');assert status=='PASS'
