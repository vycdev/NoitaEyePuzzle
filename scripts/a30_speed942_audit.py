"""Independent arithmetic/preservation recount; no engine, source or answer loader."""
import json,math,hashlib,pathlib,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'results/a30_speed_20261102'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-10),(a,b)
def audit():
 fc=read(R/'FORECAST.json')['forecasts'];shards=read(R/'SHARDS.json');pk=read(R/'PACKAGES.json');replays=read(R/'PILOT_REPLAYS.json')['rows'];finite=read(R/'FINITE_CONTROLS.json')['rows'];rows=[]
 for rule in ['T1','H2','B3','L1','B2','H3']:
  ss=[s for s in shards if s['rule']==rule];assert len(ss)==16;rates=[]
  for s in ss:
   n=s['hi']-s['lo'];assert s['result']['stats']['tested']==n and not s['result']['stats']['capped'];rate=n/s['result']['seconds'];close(rate,s['words_per_second']);rates.append(rate)
  f=fc[rule];paired=sum(x['paired_old_seconds']for x in ss)/sum(x['result']['seconds']for x in ss);close(paired,f['aggregate_paired_engine_speedup']);slow=min(rates);close(f['rate_min'],slow);conservative=slow/1.5;P=f['plant_full_words'];N=f['null_full_words'];gate=(4*P+4*N)/conservative/7200+.5;eye=(P+4*N)/conservative/7200+.5;close(gate,f['gate8_two_worker_hours']);close(eye,f['eye_proxy_hours']);close(slow/f['old_rate_min'],f['rate_speedup']);close(f['old_gate_hours']/gate,f['gate_speedup'])
  old=ROOT/('results/a30_legal_gate_20261102'if rule in ('B2','H3')else'results/a30_legal_rules4_20261102');prior=read(old/'FORECAST.json')['forecasts'][rule];oldrates=[z['result']['stats']['tested']/z['result']['seconds']for z in read(old/'SHARDS.json')if z['rule']==rule];close(min(oldrates),prior['rate_min']);assert(P,N)==(prior['plant_full_words'],prior['null_full_words']);close(f['old_gate_hours'],prior['gate8_two_worker_hours']);assert sha(R/f'GATE_CONFIG_{rule}.json')==sha(old/f'GATE_CONFIG_{rule}.json')
  rr=[r for r in replays if r['rule']==rule];ff=next(r for r in finite if r['rule']==rule);assert ff['label']=='PASS'and all(r['identical_keys_and_texts']for r in rr)
  if rule in pk['ready_rules']:
   freeze=read(R/f'PACKAGE_FREEZE_{rule}_R2.json');assert sha(R/f'PACKAGE_FREEZE_{rule}_R2.json')==sha(R/f'PACKAGE_FREEZE_{rule}.json')
   for p,h in freeze['files'].items():assert sha(ROOT/p)==h,('PACKAGE_PIN',p)
   req=read(R/f'REQUEST_DRAFT_{rule}_R2.json');assert not req['submitted']and req['draft_only'];assert req['package_sha256']==sha(R/f'PACKAGE_FREEZE_{rule}_R2.json')
  rows.append(dict(rule=rule,old_gate_hours=prior['gate8_two_worker_hours'],new_gate_hours=gate,new_eye_hours=eye,rate_speedup=slow/prior['rate_min'],gate_speedup=prior['gate8_two_worker_hours']/gate,paired_engine_speedup=f['aggregate_paired_engine_speedup'],shards=len(ss),finite_tuples=ff['exhaustive_tuples'],expansions=len(ff['random_full_width_expansions']),pilot_replays=len(rr),pilot_keys=sum(r['accepted_keys']for r in rr),pilot_null_keys=sum(r['accepted_keys']for r in rr if r['kind']!='PLANT'),package=pk['per_rule'][rule]))
 eq=read(R/'ENGINE_EQUIVALENCE.json');assert eq['engine_source_sha256']==sha(ROOT/'scripts/a30_speed942_engine.cpp');assert eq['engine_binary_sha256']==sha(R/'generated/engine.dylib');
 q=read(R/'QUEUE_R2.json');oldtotal=sum(j['old_forecast_hours']for j in q['items']);newtotal=sum(j['forecast_hours']for j in q['items']);oldg=sum(j['old_forecast_hours']for j in q['items']if'legality gate'in j['name']);newg=sum(j['forecast_hours']for j in q['items']if'legality gate'in j['name']);close(oldtotal,q['old_total_hours']);close(newtotal,q['new_total_hours']);close(oldg/newg,q['A30_gate_forecast_factor']);close(oldtotal/24,q['old_total_days']);close(newtotal/24,q['new_total_days'])
 pins=read(R/'PINS.json')
 for p,h in pins.items():assert sha(ROOT/p)==h,('OLD_PIN_CHANGED',p)
 result=dict(label='PASS',rows=rows,summary_label=q['label'],old_queue_hours=oldtotal,new_queue_hours=newtotal,old_queue_days=oldtotal/24,new_queue_days=newtotal/24,old_A30_gate_hours=oldg,new_A30_gate_hours=newg,A30_gate_factor=oldg/newg,total_shards=len(shards),timed_words=sum(s['hi']-s['lo']for s in shards),finite_tuples=sum(r['finite_tuples']for r in rows),random_expansions=sum(r['expansions']for r in rows),pilot_replays=len(replays),pilot_keys=sum(r['accepted_keys']for r in replays),pilot_characters_reencrypted=1027*sum(r['accepted_keys']for r in replays),pilot_logical_words=sum(r['tested_words']for r in replays),pilot_seconds=sum(r['seconds']for r in replays),old_pilot_seconds=sum(r['old_seconds']for r in replays),old_pins_preserved=len(pins),ready_rules=pk['ready_rules'],old_kept=pk['old_package_kept'],all_numbers_recounted_without_engine=True)
 (R/'RECOUNT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':audit()
