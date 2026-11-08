"""Frozen column decay profiles and fresh classifier power pilot."""
from jf1190_common import *
from jf1190_sources import source_packet
import numpy as np
BINS=[(1,4),(5,8),(9,16),(17,24),(25,36),(37,48)]
FAMILIES=['T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK']
@lru_cache(None)
def design():
 cc,neq=union_geometry(copies=[]);eligible=[]
 for i,j,f in TREE:
  for t in range(f+1,49):
   if cc[i][t]!=cc[j][t]:eligible.append((i,j,t,t-f))
 return eligible

def statistic(rows):
 ks=[0]*6;ns=[0]*6;pair={};side={x:[0,0]for x in ('same_side','cross_side')};sub={x:[0,0]for x in ('A_A','B_B','A_B')};per=[0]*49;den=[0]*49
 for i,j,t,d in design():
  eq=int(rows[i][t]==rows[j][t]);bi=next(k for k,(a,b)in enumerate(BINS)if a<=d<=b);ks[bi]+=eq;ns[bi]+=1;per[t]+=eq;den[t]+=1
  pc=NAMES[i]+'/'+NAMES[j];pair.setdefault(pc,[0,0]);pair[pc][0]+=eq;pair[pc][1]+=1
  s='same_side'if i%2==j%2 else'cross_side';side[s][0]+=eq;side[s][1]+=1
  s='A_A'if j<3 else'B_B'if i>=3 else'A_B';sub[s][0]+=eq;sub[s][1]+=1
 return dict(K=sum(ks),n=sum(ns),bins_K=ks,bins_n=ns,side=side,subtree=sub,body_pair=pair,per_cell_K=per,per_cell_n=den)

def features(x):return [x['K'],*x['bins_K'],*[x['side'][s][0]for s in ('same_side','cross_side')],*[x['subtree'][s][0]for s in ('A_A','B_B','A_B')]]
@lru_cache(None)
def rank(h):
 order=sorted(range(83),key=lambda x:((x+(7*h+5)%83)%83).bit_count()%(1+h%6),) if False else sorted(range(83),key=lambda x:(((x+7*h+5)%83).bit_count()%(1+h%6),(x+7*h+5)%83))
 inv=[0]*83
 for i,x in enumerate(order):inv[x]=i
 return inv

def encode_profile(pt,family,seed):
 rng=random.Random(seed);q=max(max(row)for row in pt)+1
 if family=='T0':return pt # Exact injective-map invariant, independently checked below.
 if family.startswith('M1'):
  r=int(family.split('-')[1]);P=rng.choice([13,17,19,23]);k=rng.randrange(6);u=rng.randrange(1,83);e=rng.choice([x for x in range(1,82)if math.gcd(x,82)==1]);c=rng.randrange(83);tau=[rng.randrange(r)for _ in range(q)];sites=[(u*pow(a+1,e,83)+c)%83 for a in range(q)]
  return [[rank(((t+(tau[row[t-1]]if t else 0))%P)+P*k)[sites[a]]for t,a in enumerate(row)]for row in pt]
 init=list(range(83));rng.shuffle(init);readers=rng.sample(range(83),q)
 if family=='RK':
  actions=[]
  for a in range(q):v=list(range(83));rng.shuffle(v);actions.append(v)
 else:
  s=int(family.split('-')[1]);actions=[[rng.sample(range(83),2)for _ in range(s)]for a in range(q)]
 out=[]
 for row in pt:
  deck=init.copy();rr=[]
  for a in row:
   rr.append(deck[readers[a]])
   if family=='RK':deck=[deck[x]for x in actions[a]]
   else:
    for x,y in actions[a]:deck[x],deck[y]=deck[y],deck[x]
  out.append(rr)
 return out

def band(v):
 a=np.asarray(v);return dict(n=len(a),min=int(a.min()),max=int(a.max()),mean=float(a.mean()),q005=float(np.quantile(a,.005,method='inverted_cdf')),q995=float(np.quantile(a,.995,method='inverted_cdf')))
def summarize(v):
 a=np.asarray(v);return [band(a[:,j])for j in range(a.shape[1])]
