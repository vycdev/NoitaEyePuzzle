import census as c, time, json, collections
c.stamp('final_controls_before'); controls=c.fixture(); controls['sensitivity']=c.sensitivity();c.stamp('final_controls_fixture_checkpoint')
tids,ps=c.load(); replay=[json.loads(l) for l in open(c.G/'producer_check/replay.jsonl')];assert len(replay)==32
for x in replay:assert x==ps[x['trial'],x['id']]
for t in sorted({x['trial'] for x in replay}):
 for a in ('K0','R_6_3'):c.physical(ps[t,a]);c.nullcheck(ps[t,a+'_NULL'],ps[t,a])
rows=[]
for t in (632300004,632300000):
 for a in c.ARMS:
  p=ps[t,a]; rows.append(c.measure(p))
  if a=='R_6_3_NULL':c.nullcheck(p,ps[t,'R_6_3'])
  else:c.physical(p)
assert rows[0]['C5'] is True and rows[3]['C5'] is False
assert c.writer(rows,c.G/'fixtures/physical')['status']=='SUCCESS'
controls['physical']={'corner_block':632300004,'noncorner_block':632300000,'recounted_carriers':6,'regenerated_blocks':sorted({x['trial'] for x in replay}),'regenerated_packets_exact':32,'original_physical_checks':16,'null_checks':16}
controls['corrections']=['Fixture expected equal-book 1/4 but independently enumerated value is 0; deletion expected -1/4 corrected to -1/2, once.','Fixture attempted to read weight sum when deleting the sole Finnish book; corrected to expect MISSING_LANGUAGE, once.','512-block instrument initially had Finnish negative differences that canceled the desired positive overall direction; changed Finnish rows to neutral, once.','Physical fixture expected missing language, but selected two blocks are one per language; corrected expected SUCCESS, once.','Zero opportunity previously yielded false instead of undefined; corrected measurement and production writer and added explicit zero-denominator fixture; restarted controls, pilot and census in sequence.']
c.put(c.D/'CONTROLS.json',controls);c.stamp('final_controls_checkpoint')
c.stamp('final_pilot_before');chosen=[t for t in tids if t%9<3][:2]+[t for t in tids if t%9>=3][:2];rows=[];start=time.monotonic()
for t in chosen:
 for a in c.ARMS:
  p=ps[t,a]
  if a=='R_6_3_NULL':c.nullcheck(p,ps[t,'R_6_3'])
  else:c.physical(p)
  r=c.measure(p);assert c.lags2(p['S'])==(r['lag_hits'],r['lag_opportunities']);rows.append(r)
counters=time.monotonic()-start
start=time.monotonic();assert c.discover(ps[chosen[0],'R_6_3']['S'])==ps[chosen[0],'R_6_3']['H'];slow=time.monotonic()-start
start=time.monotonic();z=c.writer(rows,c.G/'pilot');assert z==c.writer(json.loads(json.dumps(rows)),c.G/'pilot_rebuild');empty=time.monotonic()-start
fx=json.loads((c.G/'fixtures/shape512/tables.json').read_text());dummy=[]
for b,v in fx['books'].items():
 for i in range(v['n']):
  for j,a in enumerate(c.ARMS):dummy.append({'trial':int(b)*1000+i,'language':v['language'],'book':int(b),'id':a,'C5':((i+j)%3==0),'J5':False,'S2':0})
start=time.monotonic();c.bootstrap(dummy);bt=time.monotonic()-start
regeneration=json.loads((c.D/'GENERATION.json').read_text())['seconds']
forecast=2*(counters*128+slow*48+bt+regeneration+empty)+1200
result={'status':'PASS' if forecast<5400 else 'BUDGET','blocks':chosen,'carriers':len(rows),'counters_physical_seconds':counters,'slow_discovery_one_seconds':slow,'bootstrap_512_seconds':bt,'empty_rebuild_seconds':empty,'eight_block_regeneration_seconds':regeneration,'forecast_seconds_including_1200_delivery':forecast,'method':'twice pilot-scaled recount, 48 slow rediscoveries, bootstrap, seed replay and rebuild plus reserve','pilot_results':'exposed; no effect threshold imposed'}
c.put(c.D/'PILOT.json',result);c.stamp('final_pilot_checkpoint');assert result['status']=='PASS';print(json.dumps(result),flush=True)
