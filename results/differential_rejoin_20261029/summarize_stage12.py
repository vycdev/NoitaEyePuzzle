import csv,datetime as dt,hashlib,json,math,statistics
from pathlib import Path
O=Path(__file__).resolve().parent;v=json.loads((O/'VERIFY.json').read_text());t=json.loads((O/'TINY.json').read_text())
with (O/'LAG_RATES.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['design','lag_after_edit','return_rate_1000pairs','uniform_probe_rate']);
 for r in v['rows']:
  for lag,rate in enumerate(r['lag_rates'],1):w.writerow([r['design'],lag,rate,r['uniform_site_rate']])
rows=[r for r in t['rows'] if r['status']=='EXACT']
def stats(x):return {'median':statistics.median(x),'min':min(x),'max':max(x),'mean':statistics.mean(x),'n':len(x)}
x={'exact_cells':len(rows),'capped_cells':len(t['rows'])-len(rows),'card_label_bits_cancelled':math.lgamma(84)/math.log(2),'tiny_bits':{m:{str(k):stats([r['bits'][m][j] for r in rows]) for j,k in enumerate([1,2,4,8])} for m in 'KEU'},'tiny_scope':'Threeletters, known canonical readers, fourpostfork characters, uniformdistinctactionprior; median across heterogeneous cells is descriptive, not a pooled fullsize information estimate.','n83_single_pair_extrapolations':[r for r in t['scaling_fits'] if r['pairs']==1],'extrapolation_warning':'Exploratory unconstrained OLS on one draw per n/cell. Negative fitted values are physically invalid and demonstrate extrapolation failure, not negative information. Insufficient complete unknown-S deck sizes; no fit. No n83 bits claim for the 27/30-letter unknown-key problem.'}
(O/'INFORMATION_SUMMARY.json').write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');print(json.dumps(x['tiny_bits'],indent=2));print('D_bits',x['card_label_bits_cancelled'])
