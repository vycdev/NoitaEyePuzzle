#!/usr/bin/env python3
"""Exhaustive two-body, two-clock tiny law, including an absent cell."""
import itertools, math, json
from collections import defaultdict
from pathlib import Path
out={}
for A in (2,3):
 direct=defaultdict(float)
 # body 0 has two positions, body 1 has only fork position; motif acts on body 0 clock 1.
 for base in itertools.product(range(A),repeat=2):
  for x,y in itertools.permutations(range(A),2):
   for replacement in range(A):
    pr=.88 if replacement==base[1] else .12/(A-1)
    for motif in range(A):
     for child in (0,1):
      for be in range(A):
       cell=be if child==0 else motif
       direct[(x,cell,y)]+=pr/(A**2*(A*(A-1))*A*2*A)
 # Independently eliminate ignored base, replacement, absent child BE token; motif last in bad variant.
 calc={}; bad={}
 for x,c,y in itertools.product(range(A),repeat=3):
  calc[(x,c,y)] = (1/(A*(A-1)) if x!=y else 0)*(0.5/A+0.5/A)
  # Missing child mixture weight doubles mass.
  bad[(x,c,y)] = (1/(A*(A-1)) if x!=y else 0)*(1/A+1/A)
 assert abs(sum(direct.values())-1)<1e-12
 assert max(abs(direct[k]-calc[k]) for k in calc)<1e-12
 assert all(direct[k]==0 for k in calc if k[0]==k[2])
 assert abs(sum(bad.values())-2)<1e-12 and any(abs(direct[k]-bad[k])>1e-10 for k in calc)
 assert abs(sum(.88 if v==0 else .12/(A-1) for v in range(A))-1)<1e-15
 out[str(A)]={'states':len(calc),'normalization':sum(direct.values()),'max_error':max(abs(direct[k]-calc[k]) for k in calc),'missing_mixture_detected':True,'fork_equal_zero':True,'replacement_equal':.88,'replacement_other':.12/(A-1)}
Path(__file__).with_name('FIXTURES.json').write_text(json.dumps(out,indent=2)+'\n')
