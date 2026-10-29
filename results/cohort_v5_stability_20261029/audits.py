import runpy,sys,json,collections,pathlib
sys.path.insert(0,'results/canonical_saved_card_census_20261029');import counters as C
x=runpy.run_path('results/cohort_v5_stability_20261029/identity_check.py');packets=x['packets'];rs=x['rs'];results=[];done=set()
for name,rows in rs.items():
 for lang in ('en','fi'):
  for r in sorted((r for r in rows if r['language']==lang),key=lambda a:a['trial'])[:2]:
   q=packets[r['uid']];a=C.independent_returns(q['S']);assert a['lag_counts']==r['lag_counts'] and a['opportunities']==r['opportunities']
   for actual,expected in zip(a['marginals'],r['marginals']):assert (actual is expected) if actual is None or expected is None else abs(actual-expected)<1e-12
   source=name.split('|')[0];physical=None
   if (source,lang) not in done:physical=C.physical_decode(q);done.add((source,lang))
   results.append({'uid':r['uid'],'independent_returns':True,'physical':physical})
pathlib.Path('results/cohort_v5_stability_20261029/AUDITS.json').write_text(json.dumps(results,indent=2)+'\n');print('audited',len(results),'physical',len(done))
