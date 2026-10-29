#!/usr/bin/env python3
import json,hashlib,time,collections,itertools
from pathlib import Path
from rebuild import clocks
from pipeline import digest,predict
import numpy as np
ROOT=Path(__file__).resolve().parent
FILES=json.load(open(ROOT.parent/'fork_relative_source_kernel_20261029'/'INPUTS.json'))['files']
def packets(path):
 with open(path) as f:
  for line in f:yield json.loads(line)
def load():
 groups=[]
 for study,index in [('229',0),('234',1)]:
  for q in packets(FILES[index]['path']):
   if study=='229' and not(q['id']=='TB3-S0' and not q['control']):continue
   if study=='234' and q['id']!='TB3':continue
   q['study']=study;groups.append(q)
 for key in itertools.product(('229','234'),('en','fi')):
  subset=[x for x in groups if (x['study'],x['language'])==key];subset.sort(key=lambda q:hashlib.sha256(json.dumps([260000000,q['study'],q['trial']],separators=(',',':')).encode()).hexdigest())
  for i,q in enumerate(subset):q['split']='train' if i<len(subset)//2 else 'heldout'
 assert len(groups)==288
 for field in ('pt','key'):
  value=lambda q: q[field] if field=='pt' else [q['key']['deck'],q['key']['read'],q['key']['actions']]
  train={digest(value(q)) for q in groups if q['split']=='train'};test={digest(value(q)) for q in groups if q['split']=='heldout'};assert train.isdisjoint(test)
 return groups

def physical(q):
 k=q['key']; N=len(k['deck']);reads=k['read'];assert sorted(k['deck'])==list(range(N));assert len(set(reads))==len(reads); assert all(sorted(a)==list(range(N)) for a in k['actions'])
 for a,act in enumerate(k['actions']):assert reads[a] not in [act[r] for r in reads]
 for source,ct in zip(q['pt'],q['S']):
  positions=[0]*N
  for site,label in enumerate(k['deck']):positions[label]=site
  for a,c in zip(source,ct):
   assert positions[c]==reads[a];assert reads.index(positions[c])==a
   inv=[0]*N
   for dst,src in enumerate(k['actions'][a]):inv[src]=dst
   positions=[inv[x] for x in positions]
  assert len(source)==len(ct)
 for i,j in itertools.combinations(range(9),2):
  a,b=q['pt'][i],q['pt'][j]; ca,cb=q['S'][i],q['S'][j]
  d=next((i for i in range(min(len(a),len(b))) if a[i]!=b[i]),None)
  dc=next((i for i in range(min(len(ca),len(cb))) if ca[i]!=cb[i]),None)
  assert d==dc and d is not None and d>0 and d+1<min(len(a),len(b))
 return sum(map(len,q['pt']))

def main():
 t=time.monotonic();groups=load();counts=collections.Counter((q['study'],q['language'],q['split']) for q in groups)
 sub=[]
 for study,lang in itertools.product(('229','234'),('en','fi')):sub.extend(sorted([q for q in groups if q['study']==study and q['language']==lang],key=lambda q:q['trial'])[:4])
 for q in sub:physical(q)
 print(json.dumps({'split_counts':{':'.join(k):v for k,v in counts.items()},'key_plaintext_leak':False,'pilot_packets':len(sub),'pilot_characters':sum(sum(map(len,q['pt'])) for q in sub),'pilot_seconds':time.monotonic()-t,'pilot_trials':[(q['study'],q['language'],q['trial']) for q in sub]},indent=2))
if __name__=='__main__':main()
