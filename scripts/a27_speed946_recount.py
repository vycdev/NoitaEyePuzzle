"""Independent receipt recount. No production enumeration, codec or scorer calls."""
from a27_speed946_common import *

def recount():
 finite=read(R/'FINITE_CONTROLS.json')['rows'];assert len(finite)==6 and all(x['label']=='PASS'and all(x['faults'].values())for x in finite);finite_tuples=sum(x['tuples']for x in finite);expansions=sum(len(x['expansions'])for x in finite);faults=sum(len(x['faults'])for x in finite)
 hist=[];old=read(ROOT/'results/b2_engine_repair_20261102/RECOUNT.json')['rows']
 for row in read(R/'HISTORICAL_COMPARE.json')['rows']:
  op=G/f'historical/outputs/{row["case"]}.json';assert sha(op)==row['output_sha256'];out=read(op);assert digest(out['keys'])==row['oracle_set_sha256']==next(x for x in old if x['case']==row['case'])['legal_key_text_digest'];assert len(out['keys'])==row['legal_keys'];assert len(out['texts'])==row['distinct_texts'];assert out['accepted']==row['v3_accepted_keys'];hist.append(row)
 assert len(hist)==23
 seals=read(R/'PILOT_SEAL.json')['outputs'];assert len(seals)==24;pilot=[]
 for sr in seals:
  assert sha(G/sr['output'])==sr['output_sha256'];out=read(G/sr['output']);m=next(x for x in read(R/'PILOT_INPUTS.json')['rows']if x['case']==sr['case']);a=read(G/m['answer']);assert sha(G/m['answer'])==m['answer_sha256'];texts={digest(h['plaintext']):h['plaintext']for h in out['hits']};plant=m['kind']=='PLANT';exact=all(p==a['plaintext']for p in texts.values())if plant else None;kept=any(h['key']==a.get('key')and h['plaintext']==a.get('plaintext')for h in out['hits'])if plant else None
  row=dict(rule=m['rule'],case=sr['case'],kind=m['kind'],legal_keys=len(out['hits']),distinct_texts=len(texts),truth_retained=kept,all_texts_exact=exact,v3_admitted_keys=sum(out['v3_acceptance'][digest(h['plaintext'])]for h in out['hits']),v3_admitted_texts=sum(out['v3_acceptance'].values()),seconds=out['seconds'],full_words=m['full_words'],pilot_words=m['pilot_words'],output_sha256=sr['output_sha256']);assert row==next(x for x in read(R/'TIGHTNESS.json')['rows']if x['case']==sr['case']);pilot.append(row)
 shards=read(R/'SHARDS.json')['rows'];assert len(shards)==112 and len({x['index']for x in shards})==112;forecasts={}
 for rule in RULES:
  rr=[x for x in shards if x['rule']==rule];assert len(rr)==(32 if rule=='B2'else 16);assert all(x['rate']==x['expected_words']/x['new_seconds']and x['old_rate']==x['expected_words']/x['old_seconds']and x['exact_sets']for x in rr)
  rows=[x for x in pilot if x['rule']==rule];tight=all(x['all_texts_exact']if x['kind']=='PLANT'else x['legal_keys']==0 for x in rows);assert read(R/'TIGHTNESS.json')['rules'][rule]['label']==('A27_LEGAL_TIGHT'if tight else'A27_LEGAL_LOOSE')
  P=max(x['full_words']for x in rows if x['kind']=='PLANT');N=max(x['full_words']for x in rows if x['kind']!='PLANT')
  if rule=='B2':oldfc=read(ROOT/'results/b2_engine_repair_20261102/FORECAST.json');P=max(P,oldfc['plant_max_words']);N=max(N,oldfc['null_max_words'])
  rate=min(x['rate']for x in rr);conservative=rate/1.5;gate=(4*P+(5 if rule=='B2'else 4)*N)/conservative/7200+.5;gate8=(4*P+4*N)/conservative/7200+.5;eye=(P+4*N)/conservative/7200+.5;fc=read(R/'FORECAST.json')['forecasts'][rule]
  assert P==fc['P']and N==fc['N']and gate==fc['gate_package_hours']and gate8==fc['gate8_hours']and eye==fc['eye_proxy_hours']and rate==fc['rate_min'];speed=sum(x['old_seconds']for x in rr)/sum(x['new_seconds']for x in rr);assert speed==fc['paired_speedup'];forecasts[rule]=dict(gate_hours=gate,eye_proxy_hours=eye,paired_speedup=speed,slowest_rate_speedup=rate/min(x['old_rate']for x in rr),label='A27_LEGAL_TIGHT'if tight else'A27_LEGAL_LOOSE',plant_keys=[x['legal_keys']for x in rows if x['kind']=='PLANT'],plant_texts=[x['distinct_texts']for x in rows if x['kind']=='PLANT'],null_keys=[x['legal_keys']for x in rows if x['kind']!='PLANT'])
 resume=read(R/'RESUME_TEST.json')['rows'];assert len(resume)==6 and all(x['label']=='PASS'and x['total_chunks']==729 and x['new_chunks']+x['reused_unchanged']==729 for x in resume);assert read(R/'RUNTIME_CHECKS.json')['label']==read(R/'DELIVERY_CHECKS.json')['label']=='PASS'
 original=read(ROOT/'results/small_key_gate2_20261102/CALIBRATION.json')['rules'];assert read(R/'CALIBRATION.json')['rules']==original==read(G/'CALIBRATION.json')['rules']
 pin=read(R/'PINS.json');changed=[n for n,h in pin.items()if sha(ROOT/n)!=h];assert not changed,changed
 packages=read(R/'PACKAGES.json');ready=[]
 for x in packages['rows']:
  if x['label']=='TOO_BIG':continue
  assert forecasts[x['rule']]['gate_hours']<=24;x['label']='PACKAGE_READY';ready.append(x['rule'])
 packages['label']='A27_READY'if len(ready)>=4 else'A27_PARTIAL';write(R/'PACKAGES.json',packages)
 result=dict(label=packages['label'],rules=forecasts,finite_tuples=finite_tuples,random_expansions=expansions,faults_caught=faults,historical_packets=len(hist),historical_legal_keys=sum(x['legal_keys']for x in hist),historical_v3_accepted=sum(x['v3_accepted_keys']for x in hist),historical_v3_rejected=sum(x['legal_keys']-x['v3_accepted_keys']for x in hist),pilot_plants=sum(x['kind']=='PLANT'for x in pilot),pilot_nulls=sum(x['kind']!='PLANT'for x in pilot),pilot_keys=sum(x['legal_keys']for x in pilot),pilot_truths_retained=sum(bool(x['truth_retained'])for x in pilot),pilot_null_keys=sum(x['legal_keys']for x in pilot if x['kind']!='PLANT'),timing_shards=len(shards),timing_keys=sum(x['expected_words']for x in shards),timing_legal_keys=sum(x['legal_keys']for x in shards),resume_tests=len(resume),resume_chunks=sum(x['total_chunks']for x in resume),original_pins_verified=len(pin),packages_ready=ready,B2_R3_scientifically_identical_except_engine=True,gate_cases_generated=False,requests_submitted=False,eye_access=False,numerical_seconds_so_far=used(),extrapolations_not_bounds=True)
 write(R/'RECOUNT.json',result);print(canon(result))
if __name__=='__main__':stage('stage5_independent_recount',recount)
