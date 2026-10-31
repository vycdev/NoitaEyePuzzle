print('780_MECHANISM_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
clock('late_mechanism_before');z=read(D/'LAG_SOURCE_GEOMETRY.json');flat=read(D/'SAVED_FLATNESS_GAPS.json');out={}
for a in ['TWIN_ARC20','R_6_3_W2','K0_W1']:
 by=z['by_lag'][a];changes=[]
 for g0,g1 in [(23,24),(24,25),(52,53)]:
  x,y=by[str(g0)],by[str(g1)];s0,s1=x['tied_supply_per_block'],y['tied_supply_per_block'];op0=x['opportunities']/256;op1=y['opportunities']/256;p0=x['tied_returns_per_block']/s0;p1=y['tied_returns_per_block']/s1;q0=x['unequal_returns_per_block']/(op0-s0);q1=y['unequal_returns_per_block']/(op1-s1);parts=dict(source_tie_supply=(s1-s0)*(p0-q0),tied_rate=s1*(p1-p0),unequal_rate=(op1-s1)*(q1-q0),opportunity_change=(op1-op0)*q0);assert abs(sum(parts.values())-(y['raw_mean']-x['raw_mean']))<1e-10;changes.append(dict(from_lag=g0,to_lag=g1,raw_change=y['raw_mean']-x['raw_mean'],parts=parts))
 out[a]=dict(selected_lags={str(g):by[str(g)]for g in [14,23,24,25,32,52,53]},changes=changes,flatness=flat['cells'][a]['scalar'],B15=flat['cells'][a]['B15'])
save('MECHANISM_DECOMPOSITION.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,cells=out,identity='raw=source tied supply times tied rate + remaining opportunities times unequal rate. Sequential decomposition holds preceding-lag rates fixed for source-supply term; correlated histories are not a causal intervention.',geometry=z['geometry']['TWIN_ARC20'],null='NULL_BIN5_ANATOMY.json',no_new_ciphers=True));print(canon(out),flush=True);checkpoint('late_mechanism',passed=True)
