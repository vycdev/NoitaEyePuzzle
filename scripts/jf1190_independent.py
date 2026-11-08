"""Separate scalar puzzle replay and graph-based profile count."""
from jf1190_common import *
def replay(cfg,key,sigma,pt):
 name=cfg['family'];pairs=[tuple(p)for p in cfg['context_pairs']];ix={p:i for i,p in enumerate(pairs)};out=[];vowels=[0,4,8,14,20,24];rk={}
 for b,row in enumerate(pt):
  prev=-1;aux=0 if name.startswith(('SPACE','COUNT'))else -1;rr=[]
  for t,a in enumerate(row):
   if name.startswith('RESET')and t in (28,36):prev=aux=-1
   k=ix.get((prev,aux));shift=0 if k is None else key['tau'][k];clock=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=((clock+shift)%key['period'])+key['period']*key['rank'];x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83
   if h not in rk:
    pp=sorted(range(83),key=lambda y:(((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83));rk[h]={y:i for i,y in enumerate(pp)}
   z=rk[h][x]
   if t>=49 and b:
    ee=2*b+1
    while math.gcd(ee,82)!=1:ee+=1
    z=(pow((z+3*b)%83,ee,83)+b*b)%83
   rr.append(sigma[z])
   if name.startswith(('PAIR','RESET')):aux=prev
   elif name.startswith('VOWEL'):
    if a in vowels:aux=vowels.index(a)
   elif name.startswith('SPACE'):aux=0 if a==26 else min(26,aux+1)
   elif name.startswith('COUNT'):aux=(aux+int(a in vowels))%27
   elif name.startswith('WORD'):aux=-1 if a==26 else a if aux<0 else aux
   prev=a
  out.append(rr)
 return out

def check(o,cfg,ct):
 from jf1190_model import legal
 if o.get('status')=='SAT':assert list(map(len,o['plaintext']))==list(map(len,ct)),'Full SAT must cover every ciphertext cell'
 for w in ([o]if o.get('status')=='SAT'else[])+([o['prefix_witness']]if o.get('prefix_witness')else[]):
  key=w['key']|dict(tau=w['tau']);assert legal(cfg,key,w['sigma']);got=replay(cfg,key,w['sigma'],w['plaintext']);assert got==[r[:len(p)]for r,p in zip(ct,w['plaintext'])];assert all(len(p)<=len(c)for p,c in zip(w['plaintext'],ct))

def count(rows):
 bins=[(1,4),(5,8),(9,16),(17,24),(25,36),(37,48)];v=[0]*12
 for t in range(49):
  graph={b:set()for b in range(9)}
  for i,j,f in TREE:
   if t<f:graph[i].add(j);graph[j].add(i)
  if MASK[t]:graph[0].add(1);graph[1].add(0)
  for i,j,f in TREE:
   if t<=f:continue
   seen={i};todo=[i]
   while todo:
    p=todo.pop()
    for q in graph[p]-seen:seen.add(q);todo.append(q)
   if j in seen:continue
   eq=int(rows[i][t]==rows[j][t]);d=t-f;bi=next(k for k,(lo,hi)in enumerate(bins)if lo<=d<=hi);v[0]+=eq;v[bi+1]+=eq;v[7 if i%2==j%2 else 8]+=eq;v[9 if j<3 else 10 if i>=3 else 11]+=eq
 return v
