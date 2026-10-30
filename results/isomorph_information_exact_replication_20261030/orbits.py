#!/usr/bin/env python3
import importlib.util,itertools,json,math,pathlib,sys
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('exact580',P/'run.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
def freeze(k):return (tuple(k['r']),tuple(k['s']),tuple(map(tuple,k['u'])),tuple(k['d']))
def build():
 rows=[]
 for n in (5,6,7):
  k=r.key(n);perms=list(itertools.permutations(range(n)));sp=next(x for x in range(n) if x not in k['r'])
  for lf in (0,1):
   orbit=set()
   for g in perms:
    target=[g[x] for x in k['r']];targetsp=next(x for x in range(n) if x not in target)
    if lf and g[sp]!=targetsp:continue
    orbit.add(freeze(r.trans(k,g)))
   expected=math.factorial(n)//(n-2) if lf else math.factorial(n)
   assert len(orbit)==expected
   rows.append(dict(N=n,reader='LF4' if lf else 'TC1',distinct_full_keys=len(orbit),stabilizer=1))
 return rows
r.clock('orbit_start');a=build();b=build();assert a==b
for path in (P/'ORBITS.json',P/'generated'/'empty_rebuild'/'ORBITS.json'):path.write_text(json.dumps(a,indent=2,sort_keys=True)+'\n')
r.clock('orbit_pass');print(json.dumps(a))
