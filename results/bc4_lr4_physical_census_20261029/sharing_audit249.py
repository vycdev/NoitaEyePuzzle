"""Independent cross-arm and identity/stratum audit of the closed cohort."""
from census import *
from run249 import verify
clock('independent sharing and denominators before');p=verify();audit={}
for stage in ['pilot','main']:
 ts=p['trial_lists'][stage];base={x['trial']:x for x in records(GEN/(stage+'_bases.jsonl'))};q=writer.read(GEN/(stage+'_packets.jsonl'),identities(ts));scores=writer.read(GEN/(stage+'_scores.jsonl'),identities(ts));assert len(q)==len(scores)==6*len(ts)
 for t in ts:
  b=base[t];g=[x for x in q if x['trial']==t];assert len(g)==6
  for x in g:
   k=x['key'];assert x['pt']==b['pt'] and x['source_hash']==b['source_hash'] and x['base_key_hash']==b['key_hash']
   assert k['deck']==b['key']['deck'] and k['read']==b['key']['read']
   if x['id']=='TB3':assert k['actions']==b['key']['actions'] and k['S']==b['key']['S']
   else:assert k['F']==b['key']['regionF'] and k['N']==b['key']['regionN'] and all(len(row)==8 for row in k['core_pairs'])
  a=[x['key']['actions'] for x in g if x['id']!='TB3'];assert all(y==a[0] for y in a)
  nulls=[x['key']['pi'] for x in g if x['control']];assert all(y==nulls[0] for y in nulls)
  assert all(x['key']['pi']==list(range(len(x['key']['read']))) for x in g if not x['control'])
  for arm in ARMS:
   orig=next(x['key'] for x in g if x['id']==arm and not x['control']);ctrl=next(x['key'] for x in g if x['id']==arm and x['control']);assert {k:v for k,v in orig.items() if k!='pi'}=={k:v for k,v in ctrl.items() if k!='pi'}
 counts={lang:sum(('en' if t%9<3 else 'fi')==lang for t in ts) for lang in ['en','fi']};assert counts['en']==counts['fi']==len(ts)//2
 audit[stage]=dict(groups=len(ts),packets=len(q),strata=counts,reference_groups_original=len(ts),reference_groups_control=len(ts),each_arm_paired_contrasts_per_assignment=len(ts))
save('SHARING_AUDIT249.json',dict(status='PASS',stages=audit,scope='All source, base key, reader/deck/reservoir, candidate core and assignment sharing; no additional draws.'))
clock('independent sharing and denominators checkpoint')
