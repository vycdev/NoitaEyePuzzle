#!/usr/bin/env python3
"""Independent step675 synthetic-packet measurements; no producer counter imports."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[n]='1'
import collections, hashlib, itertools, json, pathlib, random, sys, time
P=pathlib.Path(__file__).resolve().parent
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/k0_near_full_inheritance_dose_20261030/generated')
D=(90,95,98,100); T={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'max_offsets':4}
ANCH={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def prefix(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def order(t,i,n):
 blocks=[list(range(j,min(j+16,n))) for j in range(25,n,16)]; seed=f'653:{t}:mask:{i}'; counter=0; words=[]
 def draw(n):
  nonlocal counter,words
  while True:
   if not words:
    b=hashlib.sha256(f'{seed}:{counter}'.encode()).digest();counter+=1;words=[int.from_bytes(b[k:k+4],'little') for k in range(0,32,4)]
   v=words.pop(0)
   if v < (2**32//n)*n:return v%n
 for k in range(len(blocks)-1,0,-1):
  j=draw(k+1);blocks[j],blocks[k]=blocks[k],blocks[j]
 return [x for block in blocks for x in block]
def source_check(b):
 cs=b['carriers']; assert sorted(c['dose'] for c in cs)==list(D);assert len({json.dumps(c['key'],sort_keys=True) for c in cs})==1
 assert b['language']==('en' if b['trial']%9<3 else 'fi');assert len(b['nat'])==len(b['indep'])==len(b['orders'])==9
 coinc=0
 for i,(n,z,stored) in enumerate(zip(b['nat'],b['indep'],b['orders'])):
  assert len(n)==len(z);o=order(b['trial'],i,len(n));assert o==stored and sorted(o)==list(range(25,len(n))) and n[:25]==z[:25]
  prev=set()
  for c in sorted(cs,key=lambda x:x['dose']):
   selected=set(o[:c['dose']*(len(n)-25)//100]);assert prev<=selected;prev=selected
   assert c['pt'][i]==[n[k] if k in selected else z[k] for k in range(len(n))]
  coinc+=sum(x==y for x,y in zip(n[25:],z[25:]))
 return coinc
def physical(c):
 k=c['key']; read=k['read']; deck0=k['deck']; spare=min(set(range(len(deck0)))-set(read)); assert sorted(deck0)==list(range(len(deck0))) and len(set(read))==len(read)
 for action,tape in zip(k['actions'],k['tapes']):
  p=list(range(len(deck0)))
  for i,j in tape:p[i],p[j]=p[j],p[i]
  assert action==[k['S'][j] for j in p]
 for pt,ct,guard in zip(c['pt'],c['S'],c['guards']):
  for dec,inputs,expected in ((False,pt,ct),(True,ct,pt)):
   deck=deck0[:];last=None;out=[];ng=0
   for x in inputs:
    temp=deck[:]
    if last is not None and temp.index(last) in read:
     j=temp.index(last);temp[j],temp[spare]=temp[spare],temp[j];ng+=1
    symbol=read.index(temp.index(x)) if dec else x;face=x if dec else temp[read[x]]
    assert face!=last;out.append(symbol if dec else face);last=face
    deck=[temp0 for temp0 in (deck[j] for j in k['actions'][symbol])]
   assert out==expected and ng==guard
def lag(seq):
 hits=[0]*64;opp=[0]*64
 for a,b in itertools.combinations(seq,2):
  d=prefix(a,b);end=min(len(a),len(b))
  if d==0 or d==end:continue
  for j in range(64):
   if d+1+j<end:opp[j]+=1;hits[j]+=int(a[d+1+j]==b[d+1+j])
 bins=[]
 for lo,hi in ((0,4),(4,8),(8,16),(16,32),(32,64)):
  h=sum(hits[lo:hi]);n=sum(opp[lo:hi]);bins.append(dict(count=h,opportunities=n,rate=h/n if n else None))
 s=sum(hits[:32]);return dict(S2=s,E8=sum(hits[:8])/s if s else None,lag_counts=hits,opportunities=opp,bins=bins)
def runs(pt):
 totals={16:0,24:0,32:0};exposure=0
 for a,b in itertools.permutations(pt,2):
  d=prefix(a,b);a=bytes(a[d:]);b=bytes(b[d:]);exposure+=len(a)
  for length in totals:
   found=set(b[j:j+length] for j in range(max(0,len(b)-length+1)));covered=set()
   for j in range(max(0,len(a)-length+1)):
    if a[j:j+length] in found:covered.update(range(j,j+length))
   totals[length]+=len(covered)
 return {str(k):dict(covered=v,denominator=exposure,rate=v/exposure if exposure else None) for k,v in totals.items()}
def graph(S,H,cap=20000000):
 edges=[];adj=collections.defaultdict(list);offs=collections.defaultdict(set);maps=[];extra=[]
 for h in H:
  f=dict(h['arrows']);maps.append(f);extra.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCH);offs[h['i'],h['j']].add(h['offset'])
  for a,b,l,r,d,m in ((h['i'],h['j'],h['start'],h['end'],h['offset'],f),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()})):
   e=(a,b,l,r,d,m,len(edges));edges.append(e);adj[a].append(e)
  x=S[h['i']][h['start']:h['end']];y=S[h['j']][h['other_start']:h['other_end']];pairs=set(zip(x,y));assert pairs==set(map(tuple,h['arrows'])) and len(x)==h['length'] and len(pairs)==h['distinct'] and len(x)-len(pairs)==h['strength'] and sum(v==w for v,w in zip(x,y))==h['literal_equalities']
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   g=maps[j]
   if extra[i] or extra[j]:
    for x in set(f)&set(g):
     if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 support=bad=0
 for e in edges:
  a,b,l,r,d,f,_=e
  for z in adj[b]:
   if z[1]==a:continue
   for w in adj[z[1]]:
    if w[1]!=a or d+z[4]+w[4]!=0:continue
    lo=max(l,z[2]-d,w[2]-d-z[4]);hi=min(r,z[3]-d,w[3]-d-z[4])
    if lo>=hi:continue
    vals=set(S[a][lo:hi]);fail=sum(w[5][z[5][f[x]]]!=x for x in vals);bad+=fail
    if not fail:support=max(support,len(vals))
 count=nodes=0;unknown=False
 def walk(root,e,seen,delta,lo,hi,first,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>cap:unknown=True;return
  for z in adj[e[1]]:
   if z[6]==(e[6]^1):continue
   l=max(lo,z[2]-delta);r=min(hi,z[3]-delta)
   if l>=r:continue
   if z[1]==root:
    if depth<8 and delta+z[4]==0 and first<(z[6]^1):count+=1
   elif depth<7 and z[1]>root and z[1] not in seen:walk(root,z,seen|{z[1]},delta+z[4],l,r,first,depth+1)
   if unknown or count>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e,{root,e[1]},e[4],e[2],e[3],e[6],1)
   if unknown or count>=70:break
  if unknown or count>=70:break
 g=dict(passages=len(H),extras=sum(extra),closures=count,noncommuting=nc,triangle_agreements=support,max_offsets=max((len(x) for x in offs.values()),default=0),triangle_failures=bad,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT')
 hits={k:None if k=='closures' and unknown else g[k]>=v and (k!='triangle_agreements' or bad==0) for k,v in T.items()};return g,hits
def joint(vals):return False if any(x is False for x in vals) else None if any(x is None for x in vals) else True
def row(b,c):
 r={k:b[k] for k in ('trial','book','language')};r.update(dose=c['dose'],family='K0');r.update(lag(c['S']));r['graph'],r['hits']=graph(c['S'],c['H']);r['J5']=joint(list(r['hits'].values())[:5]);r['J6']=joint(r['hits'].values())
 for name in ('J5','J6'):
  early,late=(x['rate'] for x in r['bins'][:2]);j=r[name];r['C'+name[-1]]=False if j is False else None if j is None or early is None or late is None else 45<=r['S2']<=95 and early<=6/144 and late>=8/144
 r['tail_count']=sum(len(x)-25 for x in b['nat']);r['selected_count']=sum(c['dose']*(len(x)-25)//100 for x in b['nat']);r['selected_fraction']=r['selected_count']/r['tail_count']
 for name in ('nat','indep'):r['agreement_'+name]=sum(x==y for a,z in zip(c['pt'],b[name]) for x,y in zip(a[25:],z[25:]))/r['tail_count']
 r['coverage']=runs(c['pt']);return r
if __name__=='__main__':print('module only')
