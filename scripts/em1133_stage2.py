"""Apply validated projected mask solver; exact source-window search is separate."""
from em1133_masksat import *
def main():
 clock('stage2_before');assert read(R/'MASKSAT_CONTROLS1133.json')['status']=='PASS';assert (R/'CORE_FINAL1133.json').exists();core=read(R/'CORE_FINAL1133.json');results=[]
 for model in ['EDGE_ROTORS','WORD_ERASE','SINGLETON_WORD']:
  row=next(r for r in core['rows'] if r['model']==model);keys=read(G/f'{model}_core_keys.json')
  if not keys:results.append(dict(model=model,status='CORE_EXCLUDED',mask_calls=0));continue
  trials=[];answer=None
  for k in sorted({key[0] for key in keys}):
   # Singleton-only strings are a SAT hint, never a restriction or UNSAT proof.
   singles=[a for a,m in enumerate(sizes(model)) if m==1];hint=[[singles[0]]*49,[singles[0]]*49]
   for t in range(49):
    if not MASK[t]:hint[1][t]=singles[1]
   r=solve(model,k,cap=90,hint=hint);text=r.pop('plaintext');trials.append(dict(k=k,**r))
   if text is not None:
    pt=extend_tree(text);key=next(kk for kk in keys if kk[0]==k);ct=literal2(model,key,pt);assert ct==encode(model,key,pt);assert [a==b for a,b in zip(ct[0],ct[1])]==MASK;assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
    path=G/f'answers/mask_{model}.json';write(path,dict(model=model,key=key,plaintext=pt,ciphertext=ct));answer=dict(model=model,status='FEASIBLE',key=key,all36_forks=True,exact_mask=True,independent_reencryption=True,witness=pin(path),trials=trials,natural_prose='PENDING_SEPARATE_FROZEN_SEARCH');break
  if answer is None:answer=dict(model=model,status='CAPPED' if any(r['status']=='CAPPED' for r in trials) else 'INFEASIBLE_UNCERTIFIED',trials=trials,exclusion_credit=0)
  results.append(answer)
 write(R/'MASKSAT1133.json',dict(rows=results,source_domain='All A27 strings, not natural draws. All equality constraints are projected emissions; no state equality/rejoin is imposed.',naming='Affine naming is injective and charts are identity before49. Therefore the mask/fork decision is invariant over surviving namings for each mechanical setting.',tree='Each transition has27 distinct emissions from a fixed reachable state. Ciphertext longest common prefix therefore equals source longest common prefix. The nine-leaf tree has maximum branching3. extend_tree constructs and independently verifies every one of36forks.',Eye_reads=0))
 clock('stage2_mask_decision_complete');checkpoint('stage2 exact projected mask witnesses after validated controls')
if __name__=='__main__':main()
