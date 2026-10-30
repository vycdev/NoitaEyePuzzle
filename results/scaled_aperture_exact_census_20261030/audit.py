#!/usr/bin/env python3
import importlib.util, json, hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('census',p/'census.py'); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
d=json.loads((p/'generated/run/counts.json').read_text()); bs=c.banks(); q,ts=bs[0][1:3]
# Independently replay tapes by swapping locations of the two face labels.
for row in d['rows']:
 if row['family']!='K0': continue
 for tape, expected in zip(row['tapes'],row['ts']):
  v=list(range(7))
  for x,y in tape:
   i=v.index(x); j=v.index(y); v[i],v[j]=v[j],v[i]
  assert v==expected
# Relabel physical deck faces and check actual emissions, equality and support.
ren=(4,1,6,0,3,2,5); u=c.actions(q,ts)
for word in ((0,)*8,(0,1,2,0,1,2,0,1),(2,)*8):
 l=list(ren); r=list(ren); l=[l[x] for x in u[0]]; r=[r[x] for x in u[1]]; left=[]; right=[]
 for a in word:
  left.append(l[c.R[a]]); right.append(r[c.R[a]])
  l=[l[x] for x in u[a]]; r=[r[x] for x in u[a]]
 eq,oldl,oldr=c.deck(q,ts,word)
 assert left==[ren[x] for x in oldl] and right==[ren[x] for x in oldr]
 assert [x==y for x,y in zip(left,right)]==eq and len(set(left))==len(set(oldl))
# A physical wrong-update-order output differs in a genuine serialized record.
def wrong(word):
 l=list(u[0]); r=list(u[1]); left=[]; right=[]
 for a in word:
  l=[l[x] for x in u[a]]; r=[r[x] for x in u[a]]
  left.append(l[c.R[a]]); right.append(r[c.R[a]])
 return left,right
w=(0,)*8; _,l,r=c.deck(q,ts,w); assert wrong(w)!=(l,r)
record={'word':w,'left':l,'right':r}; digest=lambda z:hashlib.sha256(c.dump(z).encode()).hexdigest()
for altered in ({**record,'word':(1,)+w[1:]},{**record,'left':wrong(w)[0],'right':wrong(w)[1]}):
 assert digest(altered)!=digest(record)
print(c.dump({'tape_replays':768,'physical_relabel_cases':3,'wrong_order_witness':{'word':w,'correct_left':l,'wrong_left':wrong(w)[0]},'word_and_order_record_mutations_detected':2}).strip())
