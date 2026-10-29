#!/usr/bin/env python3
"""Post-seal independent exchangeability and predecessor reconciliation."""
import itertools,json,pathlib,time
import pipeline as p
R=pathlib.Path('results/late_return_bound_20261029');g=p.G
finite=json.loads((g/'finite.json').read_text());old=json.loads((R/'FINITE.json').read_text());rat=json.loads((R/'RATIONAL_CHECKS.json').read_text());val=json.loads((R/'VALIDATION.json').read_text());prior=json.loads((R/'SAVED_INPUT.json').read_text());pred=json.loads((g/'sealed/predictions.json').read_text());validation=json.loads((g/'evaluation/validation.json').read_text());errors=[];cells=[]
for x,y in zip(finite,old['sizes']):
 for a,b in [('n','N'),('physical','physical_return_checks'),('triples','relative_update_triples'),('conjugations','shared_cycle_checks'),('legal_keys','legal_keys_exhausted'),('upward','nonmonotone_legal_keys'),('word_triples','concentration_checks'),('transfer','iid_exact_word_checks')]:
  if x[a]!=y[b]:errors.append([x['n'],a,x[a],y[b]])
 if x['witness0']!=y['witness']['U0'] or x['witness1']!=y['witness']['U1']:errors.append([x['n'],'witness'])
 n=x['n'];perms=list(itertools.permutations(range(n)));m=len(perms);bad=0;count=0
 for d in perms:
  fixed=sum(d[i]==i for i in range(n));frequency=[[0]*n for _ in range(n)]
  for q in perms:
   inverse=[0]*n
   for i,t in enumerate(q):inverse[t]=i
   for site in range(n):frequency[site][inverse[d[q[site]]]]+=1
  for site in range(n):
   for dest in range(n):
    target=fixed*(n-1) if site==dest else n-fixed
    if frequency[site][dest]*n*(n-1)!=m*target:bad+=1
    count+=1
 cells.append({'n':n,'cells':count,'discrepancies':bad});
 if count!=next(z['exchangeable_reader_cells'] for z in rat['sizes'] if z['N']==n) or bad:errors.append([n,'exchangeable',bad])
fields=('id','trial','source_trial','key_trial','language')
ours=[{'id':x['identity'][0],'trial':x['identity'][1],'source_trial':x['source_trial'],'key_trial':x['key_trial'],'language':x['identity'][2]} for x in pred]
if ours!=[{k:x[k] for k in fields} for x in prior['selected']]:errors.append(['selected identity'])
for field,other in [('characters','physical_roundtrip_characters'),('lags','lag_integer_checks'),('fractions','scalar_fraction_checks')]:
 if validation[field]!=val[other]:errors.append([field])
if validation['summary']['counts']!=[x['saved_total'] for x in val['bin_intervals']]:errors.append(['bins'])
res={'discrepancies':errors,'exchangeable':cells,'selected_identity_checks':len(ours),'predecessor_status':[old['status'],rat['status'],val['status']]};p.dump(g/'reconciliation.json',res);print(json.dumps(res));assert not errors
