print('NATURAL_ARITHMETIC761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('natural_arithmetic_late_before',delivery=True)
rows=list(stream(G/'fresh/rows.jsonl'))+list(stream(G/'frame_rows.jsonl'));transfer=load(P/'TRANSFER_ARITHMETIC.json');removed={int(k):v for k,v in transfer['forbidden_by_lag'].items()};out={}
def reduce(v,arm):
 n=len(v);lags=[]
 for lag in range(1,65):
  opportunities=sum(e['cross']and e['lag']==lag for e in TREE);forbidden=removed.get(lag,0);unconstrained=(opportunities-forbidden)*n;ties=sum(r['transfer_lag'][lag-1]['ties']for r in v);assert ties<=unconstrained
  natural=ties/unconstrained if unconstrained else None;gain=transfer['arms'][arm]['transfer_by_lag'][lag-1]['net_gain'];effect=forbidden*natural*gain if natural is not None and gain is not None else None
  lags.append(dict(lag=lag,opportunities=opportunities,forbidden=forbidden,unconstrained_source_ties=ties,unconstrained_comparisons=unconstrained,natural_tie_rate=natural,net_tie_transfer=gain,estimated_restoration_effect=effect))
 return dict(n=n,lags=lags,natural_X_suppression=sum(x['estimated_restoration_effect']for x in lags[:32]if x['estimated_restoration_effect']is not None),natural_all64_suppression=sum(x['estimated_restoration_effect']for x in lags if x['estimated_restoration_effect']is not None),missing_forbidden_X=sum(x['forbidden']for x in lags[:32]if x['estimated_restoration_effect']is None),forced_tie_X_gain_original=transfer['arms'][arm]['expected_suppression_X'],actual_S0_ties_X_mean=sum(sum(r['transfer_lag'][j]['ties']for j in range(32))for r in v)/n,extra_ties_uniform_positions=transfer['arms'][arm]['extra_ties_to_lift_median_to18'])
for arm in dict.fromkeys(r['arm']for r in rows):out[arm]=reduce([r for r in rows if r['arm']==arm],arm)
value=dict(status='LATE_DESCRIPTIVE',arms=out,qualification='Original TRANSFER_ARITHMETIC numbers condition on replacing every forbidden unequal position by a tie. This table instead weights restoration by each lag actual source tie rate among positions not subject to the83 inequalities. It is report-only transport arithmetic, not a new source law, regraded value or cipher draw; masked ciphertext-label E is not a plaintext tie probability. No gate,label,fit or threshold changes.')
save('NATURAL_RATE_ARITHMETIC_LATE_DESCRIPTIVE.json',value)
# A separate call from serialized rows repeats the full reduction in empty storage.
d=G/'natural_arithmetic_empty';d.mkdir(exist_ok=True);again={a:reduce([r for r in list(stream(G/'fresh/rows.jsonl'))+list(stream(G/'frame_rows.jsonl'))if r['arm']==a],a)for a in out};assert objsha(out)==objsha(again);save('NATURAL_RATE_ARITHMETIC_LATE_DESCRIPTIVE.json',dict(value,arms=again),d)
clock('natural_arithmetic_late_checkpoint',delivery=True)
