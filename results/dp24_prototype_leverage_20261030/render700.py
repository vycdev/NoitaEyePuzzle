import json
from pathlib import Path
P=Path('results/dp24_prototype_leverage_20261030');r=json.loads((P/'CENSUS.json').read_text());u=json.loads((P/'UNCERTAINTY.json').read_text());hist=json.loads(Path('results/dice_parity_lock_20261030/MAIN_REPORT.json').read_text())
for scope in ('pooled','en','fi'):
 table=r['pooled'] if scope=='pooled' else r['strata'][scope]
 for a,b in [('DP24','K0'),('DP24','DP24_NULL'),('DICE24','DP24')]:
  q=table['paired'][a+'-'+b];h=hist['paired_transitions']['C5/'+scope][a+'_vs_'+b];assert q['counts']==h['counts_00_01_10_11'] and abs(q['p']-h['p'])<1e-14
selections=[('pooled',r['pooled'],'pooled')]+[(k,v,k) for k,v in r['strata'].items()]+[('delete/'+k,v,'delete/'+k) for k,v in r['deletions'].items()]
f=lambda x:'undefined' if x is None else format(x,'.9g')
lines=['# Complete allocated census tables','','The 00/01/10/11 order is first role then second. Intervals are 2.5%/97.5% whole-block, fixed-cell resampling percentiles. Exact p is for actual complete pairs. Language and book entries are retained block counts.','', '| Selection | Allocation EN/FI | Books (id: n) | Role: complete/failed/J5/C5 | Comparison | Pairs; missing | 00/01/10/11 | Difference | 50:50 difference | p | Interval | Completion difference bounds |','|---|---|---|---|---|---:|---|---:|---:|---:|---|---|']
for label,t,key in selections:
 w=t['weights'];weight=f"{w['languages'].get('en',0)}/{w['languages'].get('fi',0)}";books=', '.join(f'{a}:{b}' for a,b in w['books'].items()) or 'none'
 role='; '.join(f"{k}: {v['complete']}/{v['failed']}/{v['J5']}/{v['C5']}" for k,v in t['roles'].items())
 for comp,v in t['paired'].items():
  ci=u['intervals'][key][comp];interval='undefined' if ci is None else '/'.join(map(f,ci));bounds='/'.join(map(f,v['bounds']))
  lines.append(f"| {label} | {weight} | {books} | {role} | {comp} | {v['n']}; {v['missing']} | {'/'.join(map(str,v['counts']))} | {f(v['difference'])} | {f(t['standardized_50_50'][comp])} | {f(v['p'])} | {interval} | {bounds} |")
(P/'DETAIL.md').write_text('\n'.join(lines)+'\n')
assert len(lines)==6+3*len(selections)
(P/'HISTORICAL_COMPARISON.json').write_text(json.dumps({'status':'PASS','scope':'pooled and each language, three C5 contrasts','tables_checked':9},indent=2)+'\n')
print('PASS',len(selections),'selections',len(lines),'lines')
