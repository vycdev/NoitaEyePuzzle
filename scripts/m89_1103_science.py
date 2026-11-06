"""Synthetic sources and strict 1084 nulls rebound to this run's storage."""
from m89_1103_inversion import *
import ctypes,urllib.request,unicodedata
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/m87_1091_source.py',{'base_source','source_join','structural','measures','facts','build_detectors'},globals())
transport_facts=facts
ns=dict(globals());tree=ast.parse((ROOT/'scripts/m81_1054_model.py').read_text());nodes=[z for z in tree.body if isinstance(z,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in z.targets) or isinstance(z,ast.AugAssign) and isinstance(z.target,ast.Name) and z.target.id=='COPIES'];exec(compile(ast.Module(body=nodes,type_ignores=[]),'copies1054','exec'),ns);COPIES=ns['COPIES']
defs(ROOT/'scripts/m81_1054_model.py',{'facts'},globals());invariant_facts=facts;target_lcp=fork
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())

def sources(number=8):
 res=read(R/'RESERVATIONS1103.json');inv=read(G/'freshness_1103_inventory.json');old=set(inv['hashes']);rows=[];rejected=[]
 for bid in res['reserved_ids'][:80]:
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Prior source hash'
   rows.append(b);print('SOURCE',bid,b['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(R/'SOURCES1103.json',dict(before_plants=True,books=rows,used_ids=[b['book'] for b in rows],rejected=rejected))
  if len(rows)>=number:break
 assert len(rows)==number,'Reserved public source pool exhausted'
 res['used_ids']=[b['book'] for b in rows];write(R/'RESERVATIONS1103.json',res);return rows

def random_params(seed,kind,n=83,A=27,bodies=9):
 rng=random.Random(seed)
 # Uniform gap compositions are not asserted; the design prior is explicit.
 gaps=[2]*A
 for _ in range(n-2*A):gaps[rng.randrange(A)]+=1
 B=[sum(gaps[:a]) for a in range(A)];starts=SWITCH[:bodies] if n==83 else [2]*bodies
 phases=[];early=[]
 allowed=[p for p in range(n) if not set(B)&{(a+p+1)%n for a in B}]
 for b in range(bodies):
  p=rng.choice(allowed);phases.append(p);E=list(range(n));first={(a+starts[b]+p)%n for a in B}
  if kind=='C1':
   rest=sorted(set(range(n))-first);dst=rest[:];rng.shuffle(dst)
   for a,z in zip(rest,dst):E[a]=z
  early.append(E)
 return dict(n=n,bank=B,starts=starts,late=49 if n==83 else 3,phases=phases,early=early,tail=[0]+[rng.randrange(n-A) for _ in range(bodies-1)])

def encoded(params,pt,naming):
 T=literal(params,list(map(len,pt)));return [[naming[T[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)]
