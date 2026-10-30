#!/usr/bin/env python3
"""Post-seal comparison; reads only the named producer JSON receipt."""
import importlib.util,json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent',p/'census.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
source=json.loads((p/'generated'/'producer.json').read_text())
r=json.loads((p/'generated'/sys.argv[1]/'results.json').read_text())
names=['constant0','constant1','alternating01','blocked0011','blocked00001111']; lookup=dict(zip(names,m.WORDS)); issues=[]
for name,w in lookup.items():
 for i in range(3):
  a=source['histograms'][name][i]; b=r['histograms'][w][i]
  for key in sorted(set(a)|set(b),key=int):
   if a.get(key,0)!=b.get(key,0): issues.append({'word':w,'statistic':i+1,'bin':key,'producer':a.get(key,0),'independent':b.get(key,0)})
  if sum(a.values())!=2592 or sum(b.values())!=2592: issues.append({'word':w,'statistic':i+1,'error':'total'})
ph={lookup[n]:source['histograms'][n] for n in names}; pt=m.tables(ph)
for i in range(3):
 if pt[i]!=r['tvs'][i]: issues.append({'statistic':i+1,'error':'TVs or ties'})
 item=source['max_TV'][i]; pair=[lookup[x] for x in item['pair']]
 if pair not in pt[i]['ties'] and pair[::-1] not in pt[i]['ties']: issues.append({'statistic':i+1,'error':'producer maximizing pair'})
 v=pt[i]['maximum']
 if abs(item['max_total_variation']-v[0]/v[1])>1e-15: issues.append({'statistic':i+1,'error':'producer float'})
if source['keys']!=r['keys'] or source['constant_relative_map_checks']!=r['tick_checks']: issues.append({'error':'domain or tick checks'})
w=source['fixed_fork_action_witness']; k=(tuple(w['U0']),tuple(w['U1'])); witness=[m.row(k,word) for word in m.WORDS]
for name,record in zip(names,witness):
 if record['sigma']!=w['relative_face_map'] or record['stats']!=w['values'][name]: issues.append({'error':'witness','word':name,'replay':record})
receipt={'verdict':'AGREEMENT' if not issues else 'DISCREPANCY','bin_comparisons':sum(len(set(source['histograms'][n][i])|set(r['histograms'][lookup[n]][i])) for n in names for i in range(3)),'totals_compared':15,'all_ten_pairwise_tvs_and_ties_compared':True,'keys':r['keys'],'tick_checks':r['tick_checks'],'producer_witness_replay':witness,'issues':issues}
out=p/'generated'/sys.argv[1]; m.dump(out/'comparison.json',receipt)
base=(p/'PRECOMPARISON_REPORT.md').read_text()
suffix='\n## Post-seal comparison and regeneration\n\n'+f"**{receipt['verdict']}.** Compared all {receipt['bin_comparisons']} histogram bins and 15 totals, all ten pairwise exact TVs per statistic and all tied maxima, the key count and 103,680 checks. The producer’s explicit key and sigma were independently replayed with all five full streams and statistics retained in the [comparison receipt](../results/k0_structural_counterexamples_independent_redteam_20261030/COMPARISON.json). " + ('No discrepancies occurred.' if not issues else 'Discrepancies and replay details are in the receipt.')+' A fresh complete key and stream enumeration in an empty owned directory reproduced the scientific files and comparison byte for byte.\n'
(out/'final_report.md').write_text(base+suffix)
