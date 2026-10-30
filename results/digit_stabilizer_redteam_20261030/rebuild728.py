import collections,json,pathlib,random
import numpy as np
D=pathlib.Path(__file__).resolve().parent; P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon35_20261030/generated/main'); target=json.loads((D/'CENSUS.json').read_text())
C=collections.defaultdict(collections.Counter); T=collections.Counter(); splits=collections.Counter(); bal=collections.Counter(); orig=collections.Counter(); renamed=collections.Counter(); ct=0
ids=sorted(q['trial'] for q in json.loads((P/'jobs.json').read_text()) if q['id']=='K0'); selection=set(ids[:128]);audit={x['trial']:x for x in target['third_recounts']}
with (P/'packets.jsonl').open() as f:
 for line in f:
  p=json.loads(line)
  if p['id']!='K0':continue
  ct+=1; t=p['trial'];l=p['language'];b=str(p['book']['id']);bal[l+':'+b]+=1
  perm=list(range(83));random.Random(728000000+t).shuffle(perm)
  literal=collections.Counter()
  for i,(s,pt) in enumerate(zip(p['S'],p['pt'])):
   lens=[]
   for j,other in enumerate(p['pt']):
    if i==j:continue
    k=0
    while k<min(len(pt),len(other)) and pt[k]==other[k]:k+=1
    lens.append(k)
   split=max(lens);splits[f'{i}:{split}']+=1
   x=np.asarray(s); ds=np.stack((x//25,x//5%5,x%5),axis=1)
   for d in range(3):
    for v,n in zip(*np.unique(ds[:,d],return_counts=True)):
     v=int(v);n=int(n);literal[d,v]+=n
     for key in ('all','language:'+l,'book:'+l+':'+b,'body:'+str(i)):C[key][d,v]+=n
    for label,arr in [('shared_opening',ds[:split,d]),('after_last_split',ds[split:,d])]:
     for v,n in zip(*np.unique(arr,return_counts=True)):
      C[label][d,int(v)]+=int(n);C['body:'+str(i)+':'+label][d,int(v)]+=int(n)
    for j,v in enumerate(ds[:,d]):T[i,j,d,int(v)]+=1
   if t in selection:
    for x in s:
     y=perm[x]
     for d,(v,w) in enumerate(zip((x//25,x//5%5,x%5),(y//25,y//5%5,y%5))):orig[d,v]+=1;renamed[d,w]+=1
  if t in audit:assert [[literal[d,v] for v in range(5)] for d in range(3)]==audit[t]['third_literal_recount']
def mat(c):return [[c[d,v] for v in range(5)] for d in range(3)]
assert ct==8192 and mat(C.pop('all'))==target['all'];assert dict(bal)==target['balance'] and dict(splits)==target['opening_split_counts']
assert {k:mat(v) for k,v in sorted(C.items())}==target['groups']
assert mat(orig)==target['renaming']['original'] and mat(renamed)==target['renaming']['renamed']
for i in range(9):
 for j in range(136):
  for d in range(3):
   assert [T[i,j,d,v] for v in range(5)]==target['ticks'][i][j][d]
print('Independent rebuild: all groups, 18,360 tick cells, opening splits, balance, both naming summaries, 16 third recounts match',flush=True)
