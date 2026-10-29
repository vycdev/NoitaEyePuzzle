"""Compare independent measurements and canonical counters on varied synthetic carriers."""
import importlib.util, math, random, sys
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('canonical',here.parents[1]/'results/canonical_saved_card_census_20261029/counters.py'); C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
from scalars342 import measure
r=random.Random(342000000); checked=0
for case in range(100):
 S=[[r.randrange(83) for _ in range(n)] for n in C.LENGTHS]
 H=[] if case%2 else [dict(i=0,j=1,start=25,end=35,other_start=26,other_end=36)]
 a=measure(S,H); b=C.scalar_count(S,H); lag=C.lag_count(S); m=C.marginals(lag['counts'],lag['bin_opportunities'])
 for k in ('flatness','b','bc','T_b','T_bc','EW_b'):
  assert math.isclose(float(a[k]),b[k],abs_tol=1e-10), (case,k,a[k],b[k])
 assert a['counts']==lag['counts'][:4] and a['opportunities']==lag['bin_opportunities'][:4]
 for k,v in zip(('F_early','F_late','log_rate_slope','R_early_over_R_flat'),m):
  u=a[k]; assert (u is None and v is None) or (u is not None and v is not None and math.isclose(float(u),v,abs_tol=1e-10)),(case,k,u,v)
 checked+=1
print(f'{checked} synthetic carriers matched canonical scalar and lag counts')
