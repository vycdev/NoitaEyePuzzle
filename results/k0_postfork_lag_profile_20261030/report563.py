import json
from pathlib import Path
P=Path('results/k0_postfork_lag_profile_20261030');M=P/'generated/main'
def get(f):return json.loads((M/f).read_text())
def put(f,x):(P/f).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
p=get('PROFILE.json');p['rise'].pop('differences');put('PROFILE.json',p)
t=get('PAIRS.json');put('PAIRS.json',t);d=get('DECOMPOSITION.json');put('DECOMPOSITION.json',d)
f=lambda v:f'{v:.5f}'
out=['# Step 563 tables','','Nearest-rank group quantiles are 2.5%, median, 97.5%. Pooled occupancy is returns / existing opportunities.','','| Lag | Pooled | Group quantiles |','|---:|---:|---:|']
for x in p['lags']:
 a,b=x['pooled'];out.append(f"| {x['lag']} | {a}/{b} | {' / '.join(map(f,x['group_quantiles_025_50_975']))} |")
out+=['','| Positional pair | Lag 1–4 | Lag 5–8 |','|---|---:|---:|']
for x in t:
 a,b=x['1-4'];c,e=x['5-8'];out.append(f"| {'–'.join(x['roles'])} | {a}/{b} ({a/b:.5f}) | {c}/{e} ({c/e:.5f}) |")
out+=['','| Stratum | Groups | Lag 1 | Lag 2 | Lags 3–4 | Lags 5–8 | E8 numerator / S2 |','|---|---:|---:|---:|---:|---:|---:|']
for label,x in [('All',d['total'])]+[(k.upper(),v) for k,v in d['language'].items()]+[(f'Book {k}',v) for k,v in d['book'].items()]:out.append(f"| {label} | {x['groups']} | {x['lag_1']} | {x['lag_2']} | {x['lag_3_4']} | {x['lag_5_8']} | {x['numerator']}/{x['S2']} ({x['E8']:.5f}) |")
(P/'TABLES.md').write_text('\n'.join(out)+'\n')
