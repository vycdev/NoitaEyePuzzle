"""Frozen sixteen full-width timing shards per rule and paired old-engine forecast."""
from a27_speed946_controls import Legacy
from a27_speed946_native import *

def plan():
 rng=random.Random(946180000);plans=[]
 for rule in RULES:
  for row in read(R/'PILOT_INPUTS.json')['rows']:
   if row['rule']!=rule:continue
   inp=read(G/row['input']);labels=inp['labels'];assert labels
   for j in range(4):
    label=labels[rng.randrange(len(labels))];plans.append(dict(rule=rule,case=row['case'],kind=row['kind'],input=row['input'],input_sha256=row['input_sha256'],label=label,expected_words=words(27,[label],[-1]*6),source='fresh pilot'))
 assert len(plans)==96
 old=read(ROOT/'results/b2_engine_repair_20261102/SHARD_PLAN.json')['shards']
 for row in old:
  ip=G/f'historical/packets/{row["case"]}.json';plans.append(dict(rule='B2',case=row['case'],kind=row['kind'],input=str(ip.relative_to(G)),input_sha256=sha(ip),label=row['label'],expected_words=row['expected'],source='941 frozen timing'))
 write(R/'SHARD_PLAN.json',dict(seed=946180000,shards=plans,all_six_digits_unknown=True,one_worker=True,cap_seconds=30,forecast_formula='(4 max plant+4 max null)/(slowest rate/1.5)/7200+0.5 h',eye_proxy='(P+4N)/(slowest rate/1.5)/7200+0.5 h',B2_R3_actual_cases=9,B2_R3_forecast='(4 max plant+5 max null)/(slowest rate/1.5)/7200+0.5 h',note='B2 unchanged acceptance scored after enumeration; include v3/ranking time for both paired engines'))

def native_score(pt,lp):
 score=0.
 for t in range(3,136):
  for body in pt:
   if t<len(body):
    ix=0
    for v in body[t-3:t+1]:ix=ix*27+v
    score+=float(lp[ix])
 return score

def timed(which):
 from a27_speed946_readability import features_v3,accepts_v3,RULE,models
 plans=read(R/'SHARD_PLAN.json')['shards'];rows=read(R/'SHARDS.json')['rows']if(R/'SHARDS.json').exists()else[];e=Engine();oldother=Engine(G/'baseline939.dylib');oldB=Legacy('B2');oldH=Legacy('H3')
 for ix,p in enumerate(plans):
  if (which=='b2'and p['source']!='941 frozen timing')or(which=='rest'and p['source']=='941 frozen timing'):continue
  if any(r['index']==ix for r in rows):continue
  clock('timing_'+str(ix));assert sha(G/p['input'])==p['input_sha256'];inp0=read(G/p['input']);inp=dict(A=27,ciphertext=inp0['ciphertext'],labels=[p['label']]);t=time.monotonic();e.init(27,p['rule']);e.prepare_packet(inp);prep=time.monotonic()-t
  if p['rule']in('B2','H3'):prior=(oldB if p['rule']=='B2'else oldH).search(inp,[-1]*6,cap=30);oldsec=prior['seconds'];oldhits=prior['hits'];tested=prior['tested']
  else:
   prior=oldother.search(inp,p['rule'],[-1]*6,cap=30);assert not prior['stats']['capped'];oldsec=prior['seconds'];oldhits=prior['hits'];tested=prior['stats']['tested']
  start=time.monotonic();s=e.search(inp,p['rule'],[-1]*6,cap=30);assert not s['stats']['capped'];assert signature(s['hits'])==signature(oldhits);assert tested==s['stats']['tested']==p['expected_words']
  # Output acceptance/ranking overhead remains in the new timing sample.
  if s['hits']:
   for h in s['hits']:
    f=features_v3(h['plaintext'],27);accepts_v3(f,RULE,27);native_score(h['plaintext'],models(27)['lp'])
  newsec=time.monotonic()-start;rr=dict(**p,index=ix,new_seconds=newsec,old_seconds=oldsec,preparation_seconds=prep,legal_keys=len(s['hits']),rate=p['expected_words']/newsec,old_rate=p['expected_words']/oldsec,paired_speedup=oldsec/newsec,exact_sets=True);rows.append(rr);write(R/'SHARDS.json',dict(rows=rows));print(canon(rr),flush=True)
 b=[r for r in rows if r['source']=='941 frozen timing'];
 if len(b)==16:
  speedup=sum(r['old_seconds']for r in b)/sum(r['new_seconds']for r in b);write(R/'SPEED_STOP.json',dict(label='CONTINUE'if speedup>=1.5 else'NO_SPEEDUP',paired_speedup=speedup,threshold=1.5,B2_941_shards=16))

def forecast():
 rows=read(R/'SHARDS.json')['rows'];assert len(rows)==112;pilot=read(R/'PILOT_INPUTS.json')['rows'];forecasts={}
 for rule in RULES:
  ss=[x for x in rows if x['rule']==rule];rr=[x for x in pilot if x['rule']==rule];rate=min(x['rate']for x in ss);oldrate=min(x['old_rate']for x in ss);P=max(x['full_words']for x in rr if x['kind']=='PLANT');N=max(x['full_words']for x in rr if x['kind']!='PLANT')
  if rule=='B2':
   old=read(ROOT/'results/b2_engine_repair_20261102/FORECAST.json');P=max(P,old['plant_max_words']);N=max(N,old['null_max_words'])
  gate=(4*P+4*N)/(rate/1.5)/7200+.5;eye=(P+4*N)/(rate/1.5)/7200+.5;actual=(4*P+(5 if rule=='B2'else 4)*N)/(rate/1.5)/7200+.5
  oldhours=read(ROOT/'results/b2_engine_repair_20261102/FORECAST.json')['gate9_two_worker_hours']if rule=='B2'else max(read(ROOT/'results/h3_fullkey_20261102/COST.json')['forecast_range_hours'])if rule=='H3'else None
  forecasts[rule]=dict(rate_min=rate,rate_max=max(x['rate']for x in ss),old_rate_min=oldrate,conservative_rate=rate/1.5,rate_speedup=rate/oldrate,paired_speedup=sum(x['old_seconds']for x in ss)/sum(x['new_seconds']for x in ss),P=P,N=N,gate8_hours=gate,gate_package_hours=actual,eye_proxy_hours=eye,old_gate_hours=oldhours,shards=len(ss),extrapolation=True,ideal_future_workers=2,package_label='TOO_BIG'if actual>24 else'PACKAGE_ELIGIBLE',finite_pilot_workload_not_bound=True)
 write(R/'FORECAST.json',dict(forecasts=forecasts,gate_formula='(4P+4N)/(slowest rate/1.5)/7200+0.5 h',B2_preserved_nine_case_formula='(4P+5N)/(slowest rate/1.5)/7200+0.5 h',eye_proxy_formula='(P+4N)/(slowest rate/1.5)/7200+0.5 h',total_shards=112,one_numerical_worker=True,setup_separate=True,actual_eye_work_unknown=True))
 lines=['# A27 queue extrapolation — step946','','No request submitted. Each rule still needs its own fresh, independently collected owner gate. All hours assume ideal future two-worker scaling; rates and workloads are synthetic estimates, not bounds or live ETAs. B2 R3 retains nine cases; the eight-case formula is also reported for comparability.','','|Rule|Paired speedup|Old gate h|New gate h (8-case)|Package h|Eye proxy h|','|---|---:|---:|---:|---:|---:|']
 for rule,f in forecasts.items():lines.append(f"|{rule}|{f['paired_speedup']:.3f}x|{str(f['old_gate_hours'])if f['old_gate_hours']is not None else'no sound prior A27 package'}|{f['gate8_hours']:.6f}|{f['gate_package_hours']:.6f}|{f['eye_proxy_hours']:.6f}|")
 lines+=['','H3 old package is UNSOUND and supplies no authorization. Other four rules had no whole-key A27 package. B2 old 29.368928 h is the sound941 R_OFF forecast. The existing A30 queue and other lanes are untouched.','', 'Suggested order by synthetic package hours: '+', '.join(sorted(RULES,key=lambda r:forecasts[r]['gate_package_hours']))+'.']
 (R/'QUEUE_A27.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':stage('stage3_'+sys.argv[1],{'plan':plan,'b2':lambda:timed('b2'),'rest':lambda:timed('rest'),'forecast':forecast}[sys.argv[1]])
