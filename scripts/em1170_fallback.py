"""Exposed convergence diagnostics after an unpowered recovery ladder.

These calls cannot be promoted into a fresh recovery test. They explain
whether the frozen relaxed language objective favors the planted puzzle key.
"""
from em1170_pilot import EXPOSED,spec_for
from em1170_pipeline import *
def diagnostic_summary(tag,out,truth):
 d=diagnostics(out,truth);lmfile=__import__('numpy').load(G/'lm.npz');lm=lmfile['lm'];pi=lmfile['pi']
 def lm_score(pt):return sum(math.log(float(pi[row[0]]))+sum(math.log(float(lm[a,b])) for a,b in zip(row,row[1:])) for row in pt)
 d['planted_deterministic_key_log_likelihood']=lm_score(truth['plaintext'])
 if out['result']['status']=='SAT':d['certified_deterministic_key_log_likelihood']=lm_score(out['result']['plaintext']);d['true_outscored_certified_deterministic_key']=d['planted_deterministic_key_log_likelihood']>d['certified_deterministic_key_log_likelihood']
 if out.get('proposal'):
  p=read(ROOT/out['proposal']['path']);key=p['selected']['key']
  from em1170_replay import literal_decode
  try:
   pt=literal_decode(key,read(G/f'inputs/{tag}.em.json')['ciphertext']);verify(key,pt,read(G/f'inputs/{tag}.em.json')['ciphertext']);d['hard_argmax_key_valid']=True;d['hard_argmax_key_log_likelihood']=lm_score(pt)
  except (AssertionError,ValueError):d['hard_argmax_key_valid']=False;d['hard_argmax_key_log_likelihood']=None
 d['interpretation']='True key higher than relaxed optimum identifies a search/local-optimum gap under this LM. A relaxed optimum above the true key can exploit stochastic successors or naming and does not by itself prove that a legal wrong key beats the true key.'
 return d
def main():
 clock('stage4_fallback_before');tasks=[];seal=R/'LADDER_INPUT_SEAL1170.json'
 if seal.exists():
  from em1170_ladder import rung_spec
  for rung in ('C12','R'):
   for row in read(seal)['rows']:
    sp=rung_spec(row,rung);truth=read(ROOT/row['answer']['path']);sp['diagnostic_truth']=truth;tasks.append((f'fresh_exposed_{rung}_{row["case"]}',sp,truth))
 for rung in ('C24','C12','R'):
  for case in EXPOSED:
   if rung=='R' and (G/f'outputs/pilot_R_{case[0]}.output.json').exists():continue
   sp,tr=spec_for(case,rung);tasks.append((f'exposed_{rung}_{case[0]}',sp,tr))
 rows=[]
 for tag,sp,tr in tasks:
  elapsed=clock('fallback_schedule',tag=tag)
  if elapsed>=9000 and rows:break
  if elapsed+630>11400:break
  out,se=run(sp,600,tag);row=dict(tag=tag,status=out['result']['status'],correct=correct(out,tr),seconds=out['seconds'],diagnostics=diagnostic_summary(tag,out,tr),seal=se,not_fresh=True,gate_credit=False);rows.append(row);write(R/'FALLBACK1170.json',dict(status='EXPOSED_DIAGNOSTICS',rows=rows,Eye_read=False))
 write(R/'FALLBACK1170.json',dict(status='EXPOSED_DIAGNOSTICS',rows=rows,Eye_read=False,all_calls_have_frozen_iteration_schedule=True,claim='Diagnostic exposures never release the Eyeinput or change the selected solver. Capped certifiers remain UNKNOWN.'))
 clock('stage4_fallback_complete',calls=len(rows));checkpoint('stage4 exposed convergence diagnostics without Eye access')
if __name__=='__main__':main()
