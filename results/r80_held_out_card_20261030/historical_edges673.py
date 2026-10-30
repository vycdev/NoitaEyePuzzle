"""Reproduce 644 corner-case discrepancies without reading target values."""
import json,pathlib,sys
D=pathlib.Path(__file__).resolve().parent;old=D.parent/'r63_held_out_card_20261030'
sys.path.insert(0,str(old));sys.path.insert(0,str(old/'reused611/vendor/results/marathon31_delayed_commit_20261030'))
import reducers644,counters
from study644 import depth
s=[[0,1,2],[0,3,2]]
a=reducers644.primary(s,[],counters,opening=(0,0));b=reducers644.independent(s,[],opening=(0,0))
assert (a['F_early'],a['F_late'])==(None,None) and (b['F_early'],b['F_late'])==(1.,0.)
refs=[{f:0 for f in reducers644.H_ORDER} for _ in range(3)];target={f:0 for f in reducers644.H_ORDER};target['b']=None
try:depth(target,refs)
except TypeError as e:crash=type(e).__name__
else:raise AssertionError('expected historical depth missing-value failure')
out={'fixture':s,'opportunities_first_four_bins':[sum(a['opportunities'][lo:hi]) for lo,hi in ((0,4),(4,8),(8,16),(16,32))], 'primary':{k:a[k] for k in ('F_early','F_late','slope','E8')},'independent':{k:b[k] for k in ('F_early','F_late','slope','E8')},'definition_resolution':'644 explicitly invokes producer marginals; its F_early/F_late are missing when any first-four opportunity bin is empty. Full-size frozen nine-body packets have nonzero opportunities in all bins; this fixture does not imply historical full-size rows changed.', 'missing_target_depth_exception':crash,'missing_target_resolution':'Published protocol counts missing target outside; no numerical mid-quantile is defined. New depth consumer records the outlier without attempting a mid-quantile.'}
(D/'HISTORICAL_EDGES.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
