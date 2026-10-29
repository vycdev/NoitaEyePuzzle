#!/usr/bin/env python3
"""Post-seal comparison, never changes any sealed scientific output."""
import json,math,collections
import runner340 as R,physical340 as P

def compare(a,b,path,out):
 if isinstance(a,dict) and isinstance(b,dict):
  for k in a.keys()&b.keys():compare(a[k],b[k],path+'/'+str(k),out)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):out.append([path,'length',len(a),len(b)])
  else:
   for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i),out)
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  if not math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9):out.append([path,a,b])
 elif a!=b:out.append([path,a,b])

def main():
 R.clock('post-seal comparison');seal=json.loads((R.P/'RESULT_SEAL.json').read_text());assert seal['before_328_comparison']
 for x in seal['files']:assert R.digest(R.ROOT/x['path'])==x
 old=json.loads((R.ROOT/'results/class_gated_dose_20261029/SCREEN.json').read_text())
 theory=json.loads((R.ROOT/'results/class_gated_dose_20261029/THEORY_COMPARISON.json').read_text())
 historical=json.loads((R.ROOT/'results/class_gated_dose_20261029/RUN_WITNESSES.json').read_text())
 authentic=R.load(R.G/'fixed_auth/packets.jsonl',json.loads((R.P/'PLAN.json').read_text())['fixed']);regen=R.load(R.G/'fixed_regen/packets.jsonl',json.loads((R.P/'PLAN.json').read_text())['fixed']);ref={(x['id'],x['trial']):x for x in authentic};generated={(x['id'],x['trial']):x for x in regen};packet_diffs=[]
 for key,q in ref.items():
  z=generated[key]
  for name in ('S','H','source_hash','language','book'):
   if q[name]!=z[name]:packet_diffs.append([str(key),name])
  if q['control']:
   if q['null_receipt']['P']!=z['null_receipt']['P']:packet_diffs.append([str(key),'null permutation'])
  else:
   for name in ('pt','base_key_hash'):
    if q[name]!=z[name]:packet_diffs.append([str(key),name])
   for name in ('deck','read','S','actions','core_pairs'):
    if q['key'][name]!=z['key'][name]:packet_diffs.append([str(key),'key.'+name])
 hist=old['cells'];mine=json.loads((R.G/'fixed_auth/report.json').read_text())['cells'];cell_diffs=[]
 for arm in mine:
  for k in ('n','six_floors','doubles','coverage_items','coverage_count','E8','S2','C6','run13','mask','Lmax','run_histogram'):
   if k not in hist[arm] or k not in mine[arm]:cell_diffs.append([arm,k,'missing']);continue
   compare(hist[arm][k],mine[arm][k],arm+'/'+k,cell_diffs)
 states=json.loads((R.G/'fixed_auth/states.json').read_text());lookup={(s['trial'],s['id'],min(s['i'],s['j']),max(s['i'],s['j']),s['start'],s['length']):s for s in states};witness_diffs=[];matched=0
 expected=[w for w in historical['witnesses'] if w['id'] in R.ARMS];seen=set()
 for w in expected:
  key=(w['trial'],w['id'],min(w['i'],w['j']),max(w['i'],w['j']),w['start'],w['length']);seen.add(key);s=lookup.get(key)
  if s is None:witness_diffs.append([key,'missing']);continue
  on=[t for t in s['ticks'] if t['t']>=s['start']];last=on[-1];q=ref[(w['id'],w['trial'])];tr0=P.forward(q['key'],q['pt'][s['i']])[1];tr1=P.forward(q['key'],q['pt'][s['j']])[1];a=tr0[s['end']-1];b=tr1[s['end']-1];D0=[a['deck'][i] for i in q['key']['actions'][a['a']]];D1=[b['deck'][i] for i in q['key']['actions'][b['a']]]
  fields={'plaintext_equal_count':sum(t['left_a']==t['right_a'] for t in on),'deck_equal_throughout':all(t['support']==0 for t in on),'support_before':on[0]['support'],'support_after':sum(x!=y for x,y in zip(D0,D1))}
  for k,v in fields.items():
   if w[k]!=v:witness_diffs.append([key,k,w[k],v])
  matched+=1
 for k in lookup.keys()-seen:witness_diffs.append([k,'additional independent witness'])
 theoretical=[];summ=json.loads((R.G/'fixed_auth/summary.json').read_text())['witnesses'];guard=json.loads((R.G/'fixed_auth/report.json').read_text())['guard']
 for a in R.ARMS[:4]:
  ws=[w for w in summ if w['id']==a];z=theory['arms'][a];obs={'long_spans':len(ws),'equal_deck_long_spans':sum(w['all_decks_equal'] for w in ws),'unequal_deck_long_spans':sum(not w['all_decks_equal'] for w in ws),'guards':guard[a+':changed_emission']}
  for k,v in obs.items():
   if z[k]!=v:theoretical.append([a,k,z[k],v])
 output={'status':'FIXED_COHORT_AGREEMENT' if not(packet_diffs or cell_diffs or witness_diffs or theoretical) else 'DISCREPANCY','packet_semantic_differences':packet_diffs,'cell_differences':cell_diffs,'witness_differences':witness_diffs,'theory_count_differences':theoretical,'records_compared':len(authentic),'witnesses_compared':matched,'note':'Trace guard definition differences are evaluated separately: historical gated guard field counts changed emissions, independent report counts bank swaps and changed emissions separately.'}
 R.write(R.P/'COMPARISON.json',output);R.clock('post-seal comparison checkpoint');print(json.dumps(output))
if __name__=='__main__':main()
