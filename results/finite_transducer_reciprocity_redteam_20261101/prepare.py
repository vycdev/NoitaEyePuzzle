import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import *
mark('PREPARATION_NO_DECISIONS')
a=specs();b=literal_specs();assert a==b
count=sum(len(m['words']) for m in a)
r={m['id']:reach_only(m) for m in a}
oracle=sum(sum(m['A']**k for k in range(r[m['id']]+1)) for m in a if not m['native'])
assert count==1196 and len(a)==148
# Same local binary map at both states implies reciprocity; only 64 differing-map
# rooted binary tables can require an extra word. Q1 shortest<=1, already present.
# All four fixture reach bounds<=3 except BAD<=4; BAD100 directly furnished as a
# control, never used as an outcome filter. Allow ALL4 fixture additions anyway.
# Native words never extended. Thus extra<=68, giving1264 (<1324 owner bound).
upper=count+64+4
assert oracle*3<=5900 and 8*upper+800<=11000
put(D/'DOMAIN_PREFLIGHT.json',dict(models=len(a),base_traces=count,trace_upper=upper,owner_upper=1324,base_empty=len(a),tiny_models=sum(not m['native'] for m in a),tiny_oracle_words=oracle,reachable_pairs_by_input=r,accounting=dict(M),outcomes_computed=False))
mark('PREPARATION_COMPLETE')
