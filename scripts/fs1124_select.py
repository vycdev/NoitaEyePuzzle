"""Frozen SELECTOR1076 likelihood; optional source-name substitution search."""
from fs1124_solver import *

def substitute_select(w,seed,deadline):
 # Same order5 table, no A27v3 pruning. Deterministic finite search over27! names.
 import numpy as np
 lp=np.memmap(G/'selector27.bin',dtype='<f8',mode='r');grams=[];offsets=[]
 for row in w['text']:
  for t in range(len(row)):
   k=min(5,t+1);grams.append([0]*(5-k)+row[t-k+1:t+1]);offsets.append(sum(27**j for j in range(1,k)))
 gr=np.asarray(grams,dtype=np.int32);lens=np.array([min(5,t+1) for row in w['text'] for t in range(len(row))]);weights=np.array([27**j for j in range(4,-1,-1)],dtype=np.int64);active=np.arange(5)[None,:]>=5-lens[:,None];off=np.asarray(offsets);rng=random.Random(seed)
 def score(p):return float(lp[off+(np.asarray(p)[gr]*active*weights).sum(axis=1)].sum())
 freq=collections.Counter(sum(w['text'],[]));rank=sorted(range(27),key=lambda a:(-freq[a],a));english=' etaoinshrdlucmfwypvbgkjqxz';initial=[0]*27
 for a,c in zip(rank,english):initial[a]=ABC.index(c)
 best=None;order=None
 for restart in range(4):
  p=initial[:] if restart==0 else rng.sample(range(27),27);val=score(p)
  for step in range(1600):
   if time.monotonic()>=deadline:return None
   a,b=rng.sample(range(27),2);p[a],p[b]=p[b],p[a];nv=score(p);temp=max(.1,18*(1-step/1600))
   if nv>=val or rng.random()<math.exp(max(-700,(nv-val)/temp)):val=nv
   else:p[a],p[b]=p[b],p[a]
   flat=[p[a] for row in w['text'] for a in row];candidate=(-val,flat)
   if order is None or candidate<order:order=candidate;best=p[:]
 dd=[0]*27
 for a,c in enumerate(best):dd[c]=w['D'][a]
 return dict(w,D=dd,text=[[best[a] for a in row] for row in w['text']],source_permutation=best,log_likelihood=-order[0])

def select_complete(obj,rung,label,deadline):
 if obj['status']!='COMPLETE':return obj
 best=None;order=None;seen={}
 with (ROOT/obj['all_keys']['path']).open() as f:
  for i,line in enumerate(f):
   w=json.loads(line)
   if time.monotonic()>=deadline:obj.update(status='CAPPED',reason='complete key census but selector budget exhausted',selected=None);return obj
   if rung=='R4':
    patternkey=tuple(pattern(sum(w['text'],[])))
    if patternkey in seen:
     bestmap=seen[patternkey];unique=[]
     for a in sum(w['text'],[]):
      if a not in unique:unique.append(a)
     p=list(range(27));used=set()
     for a,c in zip(unique,bestmap):p[a]=c;used.add(c)
     unused=iter(sorted(set(range(27))-used))
     for a in set(range(27))-set(unique):p[a]=next(unused)
     dd=[0]*27
     for a,c in enumerate(p):dd[c]=w['D'][a]
     selected=dict(w,D=dd,text=[[p[a] for a in row] for row in w['text']],source_permutation=p)
     selected['log_likelihood']=score_text(selected['text'])
    else:
     selected=substitute_select(w,1124600000+i,deadline)
     if selected is None:obj.update(status='CAPPED',reason='substitution selector budget exhausted',selected=None);return obj
     unique=[]
     for a in sum(w['text'],[]):
      if a not in unique:unique.append(a)
     seen[patternkey]=[selected['source_permutation'][a] for a in unique]
   else:selected=dict(w,log_likelihood=score_text(w['text']))
   candidate=(-selected['log_likelihood'],sum(selected['text'],[]),selected['key'],selected['naming'],selected['D'])
   if order is None or candidate<order:order=candidate;best=selected
 obj['selected']=best;obj['selector']='SELECTOR1076 table; R4 fixed4x1600 substitution moves, frequency start+3 random starts, seed1124600000+key index';return obj
