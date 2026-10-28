"""Certify inherited identity maps; do not equate timed syntax with label support."""
from functools import lru_cache
from passage_map_group_structure_20261029 import OUT,GEN,read,put,clock

def run():
 clock('stage4 strict semantic relation audit');H=read(OUT/'MAPS.json');E=[]
 for h in H:
  d=dict(h['arrows']);E.extend([d,{y:x for x,y in d.items()}])
 @lru_cache(None)
 def compose(word):
  d={x:x for x in range(83)}
  for k in word:d={x:E[k][y] for x,y in d.items() if y in E[k]}
  return d
 def identity(word):return bool(compose(tuple(word))) and all(x==y for x,y in compose(tuple(word)).items())
 def freely_reduce(w):
  q=[]
  for k in w:
   if q and (q[-1]^1)==k:q.pop()
   else:q.append(k)
  return q
 rows=read(GEN/'RELATION_PROVENANCE_ROWS.json');totals={};examples={};certified=0
 for row in rows:
  w=row['word'];q=w.copy()
  while len(q)>1 and (q[0]^1)==q[-1]:q=q[1:-1]
  # Only a shorter actual IDENTITY PARTIAL MAP can certify this conjugation.
  conj=len(q)<len(w) and identity(tuple(q))
  prod=False;fixed_factors=False;certificate=None
  for k in range(len(w)):
   v=w[k:]+w[:k]
   for split in range(1,len(v)):
    a,b=tuple(v[:split]),tuple(v[split:])
    if identity(a) and identity(b):
     prefix=w[:k];candidate=tuple(prefix+v+[z^1 for z in prefix[::-1]])
     if compose(candidate)==compose(tuple(w)):
      prod=True;certificate=dict(rotation=k,split=split,identity_factors=[list(a),list(b)],domain_equal=True)
  # Separate observed factor-fixedness from global identities: not a positional proof.
  for split in range(1,len(w)):
   a,b=compose(tuple(w[:split])),compose(tuple(w[split:]));d=compose(tuple(w))
   if all(a.get(x)==x and b.get(x)==x for x in d):fixed_factors=True
  kind='certified_conjugate_of_short_identity_map' if conj else 'certified_product_of_short_identity_maps' if prod else 'fixed_restriction_factors_only' if fixed_factors else 'unresolved_by_short_identity_maps'
  certified+=conj or prod;totals[kind]=totals.get(kind,0)+1;examples.setdefault(kind,row['word'])
  row['strict_kind']=kind
  if prod:row['product_domain_certificate']=certificate
 put(GEN/'STRICT_RELATION_ROWS.json',rows)
 put(OUT/'STRICT_RELATION_AUDIT.json',dict(words=len(rows),certified_short_identity_consequences=certified,not_certified=len(rows)-certified,counts=totals,examples=examples,earlier_syntactic_audit_not_a_positional_proof=True,scope='A timed subword can have extra off-overlap actions. Only shorter partial maps that are identity on their entire domain certify these conjugate/product consequences. Remaining words are not claimed independent or positional; no new p-value. Actual positional provenance is not identifiable from unordered partial arrows alone.',clock=clock('strict semantic relation audit checkpoint')))
 print(totals,'certified',certified,'remaining',len(rows)-certified,flush=True)
if __name__=='__main__':run()
