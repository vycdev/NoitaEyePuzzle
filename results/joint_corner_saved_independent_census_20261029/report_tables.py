"""Render sealed cohort summaries and matched assignment tables."""
import json,statistics
from pathlib import Path
p=Path(__file__).resolve().parent/'generated';x=json.loads((p/'aggregate_clean.json').read_text());rows=[r for r in map(json.loads,(p/'main_rows.jsonl').open()) if 'footer' not in r]
order=[f'{m}-{s}'+suffix for suffix in ('','-control') for s in ('S0','S1') for m in ('TB3','DP2','GX')]
def fmt(d):return f"{d['median']:.4g} [{d['endpoints'][0]:.4g}, {d['endpoints'][1]:.4g}]"
lines=['| Cell | onset /32 [95% count interval] | S2 | b | C6 | E8 | surviving copy |','|---|---|---|---|---|---|---|']
for name in order:
 z=x['cells'][name];lo,hi=z['onset_interval'];lines.append(f"| {name} | {z['onsets']} [{lo:.4g}, {hi:.4g}] | {fmt(z['S2'])} | {fmt(z['scalars']['b'])} | {fmt(z['C6'])} | {fmt(z['E8'])} | {fmt(z['copy_fraction'])} |")
lines+=['','| Cell | six hits | veto | EN/FI onset | v3/v5 | failed card scalars | S2 / exact E8 / current E8 / four 155 marginals |','|---|---|---|---|---|---|---|']
for name in order:
 z=x['cells'][name];hits='/'.join(str(z['structure'][k]['lower']) for k in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'));bad=','.join(k for k,v in z['scalars'].items() if not v['contains']) or 'none'; flags=[z['S2']['contains'],z['E8_exact']['contains'],z['E8']['contains']]+[z['marginals'][k]['contains'] for k in ('early_share','late_share','slope','ratio')];yes='/'.join('Y' if a else 'N' for a in flags)
 lines.append(f"| {name} | {hits} | {z['vetoes']} | {z['languages']['en']['onsets']}/{z['languages']['fi']['onsets']} | {z['v3']}/{z['v5']} | {bad} | {yes} |")
lines+=['','Paired onset outcomes, neither / reference only / alternative only / both:','']
for name,v in x['paired'].items():lines.append(f"- {name}: {' / '.join(map(str,v))}.")
lookup={(r['trial'],r['id'],r['control']):r['onset'] for r in rows}
for name in order[:6]:
 trials=sorted({r['trial'] for r in rows}); pairs=[0]*4
 for t in trials:pairs[int(bool(lookup[t,name,False]))+2*int(bool(lookup[t,name,True]))]+=1
 lines.append(f"- {name} assignment control versus original: {' / '.join(map(str,pairs))}.")
(p/'report_tables.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
