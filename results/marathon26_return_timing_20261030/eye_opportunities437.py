"""Stage1-only descriptive aggregate opportunity census. Never exports/hashes Eye arrays."""
import sys,json,itertools
from pathlib import Path
sys.dont_write_bytecode=True
from counters426 import lag_count,lcp
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
assert sys.argv[1:] == ['stage1-descriptive-only']
assert (OUT/'REHEARSAL.json').exists() and not (OUT/'EYE_OPPORTUNITIES.json').exists()
raw=json.loads((ROOT/'data/derived/messages.json').read_text())
names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
S=[raw['messages'][n]['values'][1:] for n in names]
v=lag_count(S)
# Check only the already-published counts; do not expose additional Eye counts.
assert v['counts']==[4,11,17,34,17] and v['S2']==66
risk=[0]*65;censor=[0]*64
for a,b in itertools.combinations(S,2):
    d=lcp(a,b)
    if not 0<d<min(len(a),len(b)):continue
    alive=True
    for ell in range(1,66):
        if d+ell>=min(len(a),len(b)):break
        risk[ell-1]+=alive
        if alive and a[d+ell]==b[d+ell]:alive=False
# All pairs remain observable through65 here. Record only aggregate opportunities.
assert all(min(len(a),len(b))-lcp(a,b)>65 for a,b in itertools.combinations(S,2))
out=dict(scope='One descriptive census; no fit, parameter choice, raw export or target hash.',first_return_risk=risk,recurrent_opportunities=v['opportunities'],published_return_bins=[4,11,17,34,17],uncensored_through_lag=65,pairs=36,detector='Exact byte-copied426 counters.lag_count; first-risk extension follows frozen ACCESS_PROTOCOL.')
(OUT/'EYE_OPPORTUNITIES.json').write_text(json.dumps(out,indent=2)+'\n')
