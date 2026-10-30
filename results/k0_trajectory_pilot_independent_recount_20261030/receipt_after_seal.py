import json,pathlib,statistics
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';z=json.loads((G/'independent_v2.json').read_text());cmp=json.loads((G/'comparison.json').read_text())
lines=['# Fixed eight-group census','', 'NAT and partition values are counts/opportunities by lag bin 1–4, 5–8, 9–16, 17–32, 33–64. Event/risk values use first returns; H is the ratio of the 5–8 hazard to the 1–4 hazard. All statistics are descriptive for these eight paired groups.','']
def fmt(c):
 h=c['H']; H=h[1]/h[0] if h[0] and h[1] is not None else None
 return ('; '.join(f'{a}/{b}' for a,b in zip(c['counts'],c['opportunities']))+' | '+'; '.join(f'{a}/{b}' for a,b in zip(c['events'],c['risks']))+f" | {H} | {c['S2']} | {c['E8']}")
lines+=['| Group | Arm | Recurrent hits/opportunities | First events/risk | H | S2 | E8 |','|---|---|---|---|---:|---:|---:|']
for group in z['groups']:
 for name,c in zip(('NAT','PARTITION'),group['counts']):lines.append(f"| {group['identity']['trial']} {group['identity']['language']} | {name} | {fmt(c)} |")
lines+=['','| Pool | Arm | Recurrent hits/opportunities | First events/risk | H | S2 | E8 | Median S2 | Median E8 | Undefined E8 |','|---|---|---|---|---:|---:|---:|---:|---:|---:|']
for lang in ('en','fi','balanced'):
 for arm,name in enumerate(('NAT','PARTITION')):
  groups=[g for g in z['groups'] if lang=='balanced' or g['identity']['language']==lang];c=z['summaries'][arm] if lang=='balanced' else z['languages'][lang][arm]; cs=[g['counts'][arm] for g in groups]; vals=[x['E8'] for x in cs if x['E8'] is not None]
  lines.append(f"| {lang} | {name} | {fmt(c)} | {statistics.median(x['S2'] for x in cs)} | {statistics.median(vals) if vals else None} | {len(cs)-len(vals)} |")
lines+=['','Original 97.5% paired-stratified bootstrap intervals (4,000 draws; 1.25th–98.75th percentiles):']
for name,v in zip(('NAT late-minus-early','paired late-minus-early change','NAT E8','partition E8','NAT H','partition H'),cmp['intervals']):lines.append(f"- {name}: [{v['lower']}, {v['upper']}]; undefined {v['undefined']}.")
lines+=['',f"NAT late-minus-early: {cmp['NAT_late_minus_early']}; paired change: {cmp['paired_change']}. The historical contrast uses 5–8 minus 1–4. The frozen v2 wrapper mistakenly used 17–32 minus 1–4; its alternate interval is not the historical interval. The above corrected calculation was implemented after sealing.",'']
(G/'census.md').write_text('\n'.join(lines))
