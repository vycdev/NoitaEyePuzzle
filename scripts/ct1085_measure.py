"""Pinned passage detector plus naming-invariant transport measurements."""
from ct1085_models import *
import ctypes
import numpy as np
# Extract only pure detector/geometry functions. Libraries live in this task.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
def build_detectors():
 for source,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/source),'-o',str(G/name)],check=True)

def base_source(seed,corpus):
 ns=dict(globals());tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text());nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef)and z.name in ['opening','lcp','plaintext']or isinstance(z,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in z.targets)]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1065_1079_source','exec'),ns)
 return ns['plaintext'](seed,corpus),ns['COPIES']

def ring_join(seed,corpus):
 ns=dict(globals());ns['table']=lambda m:tuple(tuple((s+a+1)%83 for a in range(27))for s in range(83));ns['encode']=lambda m,q,pt:encode('BRAID',q,pt);ns['opening_ok']=lambda ct:all(lcp(ct[i],ct[j])==k for i,j,k in TREE)
 (_, _),copies=base_source(seed,corpus)
 ns['plaintext']=lambda sd,cp:base_source(sd,cp)[0];defs(ROOT/'scripts/m86_1084_source.py',{'source_join'},ns)
 return ns['source_join']('BRAID',random.Random(seed).randrange(83),seed,corpus),copies

def old_encode(m,q,pt):
 ns=dict(globals())
 if m in ['CYL7','MATRIX9']:defs(ROOT/'scripts/m85_1079_models.py',{'hvalue','table','encode'},ns)
 else:
  from functools import lru_cache
  ns['lru_cache']=lru_cache;defs(ROOT/'scripts/m86_1084_models.py',{'portscore','table','encode'},ns)
 return ns['encode'](m,q,pt)

def source_join_old(m,q,seed,corpus):
 ns=dict(globals());ns['encode']=lambda m,q,pt:old_encode(m,q,pt)
 if m in ['CYL7','MATRIX9']:defs(ROOT/'scripts/m85_1079_models.py',{'hvalue','table'},ns)
 else:
  from functools import lru_cache
  ns['lru_cache']=lru_cache;defs(ROOT/'scripts/m86_1084_models.py',{'portscore','table'},ns)
 ns['plaintext']=lambda sd,cp:base_source(sd,cp)[0];ns['opening_ok']=lambda ct:all(lcp(ct[i],ct[j])==k for i,j,k in TREE)
 defs(ROOT/'scripts/m86_1084_source.py',{'source_join'},ns)
 return ns['source_join'](m,q,seed,corpus)

def measures(ct,copies=None):
 hits=independent_detect(ct);assert hits==frozen_detect(ct)
 found=[]
 if copies:
  for i,s,j,u,n in copies:
   found.append(any(h['i']==i and h['j']==j and h['d']==u-s and min(h['t'],s+n)-max(h['s'],s)>=24 for h in hits))
 mm=merged(hits);stats=structural(ct)
 return dict(**stats,detected=len(hits),non_identity=sum(any(a!=b for a,b in h['arrows'])for h in hits),merged=len(mm['windows']),closures=mm['closures']['total'],raw_closures=closure(hits)['total'],noncommuting=commutation(hits)['noncommuting'],defined_comparisons=commutation(hits)['defined'],copies_found=sum(found),per_copy_found=found),hits

def loose_block_null(ct,seed):
 # Stage1 power null intentionally disrupts copies; unlike recovery nulls,
 # locking every detected passage would make <=1 false hit logically impossible.
 rng=random.Random(seed)
 for attempt in range(10000):
  child=copy.deepcopy(ct)
  for i,row in enumerate(ct):
   start=49 if i<2 else max(fork(min(i,j),max(i,j))for j in range(9)if i!=j)+1
   blocks=[row[t:t+4]for t in range(start,len(row),4)];rng.shuffle(blocks);child[i][start:]=sum(blocks,[])
  if any(a==b for row in child for a,b in zip(row,row[1:])):continue
  if pattern(sum(ct,[]))==pattern(sum(child,[])):continue
  assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,child))
  assert all(lcp(child[i],child[j])==k for i,j,k in TREE)
  return child,dict(seed=seed,attempt=attempt,histograms=True,forks=True,no_doubles=True,block_size=4,first49_E1W1_fixed=True,detected_blocks_not_locked=True)
 raise RuntimeError('Stage1 block null cap10000')
