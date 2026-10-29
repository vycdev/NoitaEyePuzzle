from census import *
from validate249 import norm
import copy
clock('independent structure and output relabel rehearsal before')
q=writer.read(GEN/'fixture249_sealed.jsonl');ss=writer.read(GEN/'fixture249_scores.jsonl');n=0
for x,s in zip(q,ss):
 k=copy.deepcopy(x['key']);r=random.Random(249600000+x['trial']);perm=r.sample(range(len(k['deck'])),len(k['deck']));k['deck']=[perm[v] for v in k['deck']]
 assert all(producer.encode(k,pt)[0]==[perm[v] for v in ct] for pt,ct in zip(x['pt'],x['S']))
 # One fixture per language, both candidate arms: actual separate detector and full counters.
 if x['id'] in ('BC4','LR4') and not x['control']:
  h=red.detect(x['S']);assert norm(h)==norm(x['H']);z,_=redcard.score({'S':x['S'],'H':h},exact=True);assert z['closure_status']!='UNKNOWN'
  for field in ['passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures']:assert z[field]==s[field],field
  assert z['hits']==s['hits'];n+=1
assert n==4
save('EXTRA_PREFLIGHT.json',dict(status='PASS',fullsize_label_relabel_packets=12,independent_full_structure_packets=n,scope='Saved fixtures only'))
clock('independent structure and output relabel checkpoint PASS')
