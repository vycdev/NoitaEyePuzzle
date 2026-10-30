import json
from pathlib import Path

def render(z):
 out=['# K0 NAT cohort calibration tables','', 'Eight- and sixteen-group tables reuse the same 512 groups; they are paired descriptions, not independent experiments.','']
 for size in ('8','16'):
  v=z['tables'][size];out+=['## '+size+'-group cohorts','','|Cohort|S2 median|E8 median|Conditional E8|Joint|UNKNOWN|E8 missing|','|---:|---:|---:|---:|---:|---:|---:|']
  for i,x in enumerate(v['cohorts']):out.append(f"|{i}|{x['S2']}|{x['E8']}|{x['E8_conditional']}|{x['joint']}/{x['n']}|{x['unknown']}|{x['E8_missing']}|")
  out+=['','Nearest-rank 2.5%, 50%, 97.5% endpoints and ECDFs, including ties and denominators, appear in SUMMARY.json.','']
  for k,b in v['bands'].items():out.append(f"- {k}: {b['nearest_rank']}, finite n={b['n']}, missing={b['missing']}.")
  out.append('')
  for name,w in v['windows'].items():out.append(f"- {name}: {w['misses']}/{w['n']} misses; exact binomial 95% interval {w['exact95']}; missing {w['missing']}.")
  out.append('')
 out+=['## Paired blocks','','|Block|Absolute 8-group S2 difference|16-group S2|Absolute 8-group E8 difference|16-group E8|Joint rates (8a, 8b, 16)|','|---:|---:|---:|---:|---:|---|']
 for p in z['paired']:out.append(f"|{p['block']}|{p['S2_difference']}|{p['S2_union']}|{p['E8_difference']}|{p['E8_union']}|{p['joint_rates']}|")
 out+=['','Paired spreads and component summaries by language are in SUMMARY.json. The 16-group rate is the mean of its two 8-group rates.','']
 return '\n'.join(out)
if __name__=='__main__':
 import sys
 z=json.loads(Path(sys.argv[1]).read_text());Path(sys.argv[2]).write_text(render(z))
