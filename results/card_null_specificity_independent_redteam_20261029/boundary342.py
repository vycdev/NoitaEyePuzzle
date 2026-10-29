"""Boundary and mixed-key sufficient-count audit on real physical carriers."""
import json,sys,math,importlib.util
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
from scalars342 import measure,OPEN
from study342 import GEN,OUT,balanced,finalizer,write
from validator342 import ARMS
root=OUT.parents[1];spec=importlib.util.spec_from_file_location('canonical',root/'results/canonical_saved_card_census_20261029/counters.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
ids=balanced(342000000,2);got,sc,tab,det,tp,rp=finalizer(GEN/'barrier4_packets.jsonl',ids,'boundary_full_route',bootstrap=1000)
checked=0; endpoints=0; allkeys=set()
for q in got.values():
 S=q['S'];H=q['H'];hist=Counter(v for row in S for v in row);allkeys.update(hist)
 a=measure(S,H);b=C.scalar_count(S,H)
 for k in ('flatness','b','bc','T_b','T_bc','EW_b'):assert math.isclose(float(a[k]),b[k],abs_tol=1e-10)
 for h in H:
  for i,start,end in ((h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])):
   assert end-start==h['length'] and 0<=start<end<=len(S[i]);endpoints+=1
 checked+=1
assert {2,13,17}<=allkeys and endpoints>0
write(OUT/'BOUNDARY_AUDIT.json',{'production_records':checked,'trimmed_span_endpoints_checked':endpoints,'mixed_integer_keys':[2,13,17],'canonical_scalar_agreement':True,'full_finalizer':True,'table_rows':len(tab),'detector':det})
print('physical records',checked,'block endpoints',endpoints,'mixed 2/13/17 keys checked')
