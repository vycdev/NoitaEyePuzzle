#!/usr/bin/env python3
import json,pathlib,itertools
R=pathlib.Path(__file__).resolve().parent; G=R/'generated'
d=json.loads((G/'design.json').read_text()); packets={p['trial']:p for p in map(json.loads,(G/'baseline.jsonl').read_text().splitlines())}
def sig(x):
 seen={}; return tuple(seen.setdefault(a,len(seen)) for a in x)
def valid(S,h):return sig(S[h['i']][h['start']:h['end']])==sig(S[h['j']][h['other_start']:h['other_end']])
def double(seq):return any(a==b for a,b in zip(seq,seq[1:]))
def common(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def choose(S,h,protect):
 if not valid(S,h):return []
 j=h['j']; positions=range(max(h['other_start'],protect[j]),h['other_end']); seq=S[j]
 def legal_edits(k,avoid):
  for pos in itertools.combinations(positions,k):
   olds=[seq[t] for t in pos]
   for vals in itertools.product(range(83),repeat=k):
    if any(a==b for a,b in zip(olds,vals)):continue
    for t,v in zip(pos,vals):seq[t]=v
    ok=(not avoid or not double(seq)) and not valid(S,h)
    for t,v in zip(pos,olds):seq[t]=v
    if ok:return [[j,t,o,v] for t,o,v in zip(pos,olds,vals)]
 for k in (1,2):
  for avoid in (True,False):
   result=legal_edits(k,avoid)
   if result is not None:return result
 return []
checks=0; discrepancies=[]
for r in d['rows']:
 p=packets[r['trial']]; S=[x[:] for x in p['S']]; H=d['original'][str(r['trial'])]; protect=[max(common(S[i],S[j]) for j in range(len(S)) if i!=j) for i in range(len(S))]
 for a in r['actions']:
  got=choose(S,H[a['id']],protect); checks+=1
  if got!=a['edits']:discrepancies.append({'trial':r['trial'],'quota':r['quota'],'id':a['id'],'expected':got,'recorded':a['edits']})
  for body,pos,old,new in a['edits']:
   assert S[body][pos]==old; S[body][pos]=new
out={'actions_checked':checks,'discrepancies':discrepancies}
(R/'POLICY_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n'); print('actions',checks,'discrepancies',len(discrepancies))
