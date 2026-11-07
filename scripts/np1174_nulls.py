"""Deterministic matched puzzle controls, preserving source opening literals.

A block-permuted parent control preserves each body's exact glyph histogram,
all first49 cells and thus openings; no mixing or p-value claim is made.
Unlike inherited strict copy controls, continuous-source plants have no imposed
copy cores or equality mask beyond their exact opening tree.
"""
from np1174_common import *
import copy

def parent_null(parent,seed):
 rng=random.Random(seed);out=copy.deepcopy(parent)
 for b,row in enumerate(parent):
  chunks=[row[t:min(t+4,len(row))] for t in range(49,len(row),4)];rng.shuffle(chunks);out[b][49:]=sum(chunks,[])
 changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(out,[])));assert changes>=30
 assert all(a[:49]==b[:49] and collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,out))
 return out,dict(seed=seed,changes=changes,law='Independent 4-cell block permutation after cell49 in each body; first49 fixed literally, per-body histograms fixed; no solution conditioning')

def random_packet(seed,conditioned):
 rng=random.Random(seed)
 if not conditioned:return [[rng.randrange(83) for _ in range(n)] for n in L]
 cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
 for x,y in neq:nb[x].add(y);nb[y].add(x)
 for row in cc:
  for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
 vals={}
 for row in cc:
  for x in row:
   if x not in vals:
    banned={vals[y] for y in nb[x] if y in vals};vals[x]=rng.choice([g for g in range(83) if g not in banned])
 return [[vals[x] for x in row] for row in cc]

def strict_eye_null(parent,seed):
 import ctypes,numpy as np
 def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
 def pattern(a):
  seen={};return [seen.setdefault(x,len(seen)) for x in a]
 ns=dict(globals(),ctypes=ctypes,np=np,lcp=lcp,pattern=pattern)
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns)
 defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 return ns['make_null'](None,parent,seed,truth=None)
