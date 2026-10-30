import json
from pathlib import Path
p=Path(__file__).resolve().parent; r=json.loads((p/'generated/independent/report.json').read_text()); roles=('DICE24','DP24','K0'); breaks=[(0,4),(4,8),(8,16),(16,32),(32,64)]
out=['# Token split: descriptive S2','',f"Blocks: {r['n_blocks']}",'','| Role | Total mean | Equal mean | Unequal mean |','|---|---:|---:|---:|']
for name in roles:
 t=r['tables'][name]['all'];out.append('| {} | {:.6f} | {:.6f} | {:.6f} |'.format(name,t['total']['mean'],t['equal']['mean'],t['unequal']['mean']))
out+=['','| Contrast | Total | Equal | Unequal |','|---|---:|---:|---:|']
for name,t in r['contrasts'].items():out.append('| {} | {:.6f} | {:.6f} | {:.6f} |'.format(name,t['total'],t['equal'],t['unequal']))
out+=['','## Paired intervals and shares','','Intervals use paired source blocks within language/book strata; shares are signed and may be negative or exceed 100% when components oppose one another.','','| Contrast | Component | Mean | 95% interval | Share | Share interval | Undefined draws |','|---|---|---:|---|---:|---|---:|']
for name,c in r['contrasts'].items():
 for field in ('total','equal','unequal'):
  q=c['shares'].get(field,{});out.append('| {} | {} | {:.6f} | {} | {} | {} | {} |'.format(name,field,c[field],c['intervals'][field],q.get('point'),q.get('interval'),q.get('undefined_draws','—')))
for name in roles:
 out+=['',f'## {name} strata','','| Stratum | n | Total mean / median / 95% band | Equal mean / median / 95% band | Unequal mean / median / 95% band |','|---|---:|---|---|---|']
 t=r['tables'][name];groups=[('all',{'all':t['all']})]+[(x,t[x]) for x in ('language','book','prototype')]
 def f(x):return '{:.4f} / {:.1f} / {}'.format(x['mean'],x['median'],x['central95_nearest_rank'])
 for kind,items in groups:
  for label,v in items.items():out.append('| {}:{} | {} | {} | {} | {} |'.format(kind,label,v['n'],f(v['total']),f(v['equal']),f(v['unequal'])))
 out+=['','| Stratum | Lags | Equal hits / opportunities (rate) | Unequal hits / opportunities (rate) |','|---|---|---|---|']
 for kind,items in groups:
  for label,v in items.items():
   for (lo,hi),x in zip(breaks,v['bins']):
    def g(z):return '{} / {} ({})'.format(z['hits'],z['opportunities'],z['rate'])
    out.append('| {}:{} | {}–{} | {} | {} |'.format(kind,label,lo+1,hi,g(x['equal']),g(x['unequal'])))
out+=['',f"Opportunity-class mismatched blocks: {len(r['opportunity_mismatch_blocks'])}.",'','These intervals are conditional on the fixed source law, nine books and finite prototypes. Equal source tokens do not imply equal machine states; unequal-token hits need not be state-independent chance. Reader and update-pool changes are confounded, so attribution is not a parity-only causal effect.','']
rendered='\n'.join(out); original=(p/'generated/report.md').read_text();assert rendered==original
(p/'generated/independent/separate_renderer.md').write_text(rendered)
print('separate renderer byte match')
