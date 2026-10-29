import importlib.util,json,os,subprocess
from pathlib import Path
import physical350,returns350,source350
O=Path(__file__).resolve().parent;ROOT=O.parents[1];refpath=O.parent/'lf4_fresh_source_generalization_20261029/counts.py'
spec=importlib.util.spec_from_file_location('completed_count_oracle',refpath);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
rows=[]
for family in ('contiguous','unigram','markov'):
 for idx in (0,3):
  trial=350000000+idx;env={**os.environ,'NOITA_DATA_ROOT':str(ROOT),'UV_THREADPOOL_SIZE':'1'}
  x=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'reference_fixture.cjs'),family,str(trial),str(idx)],check=True,capture_output=True,env=env).stdout)
  pt=source350.make(family,trial,source350.book(idx),341000000)
  for arm in ('LF4','K0'):
   S=[physical350.pull(x['key8'],p,arm) for p in pt];a=returns350.measure(S);b=ref.check(S)
   assert a['hits']==b['lag_counts'] and a['opportunities']==b['opportunities'] and a['S2']==b['S2'] and a['E8']==b['E8'] and a['histogram']==b['run_histogram'] and a['d24_opportunities']==b['eligibility'] and a['d24_masks']==b['templates']
   rows.append({'family':family,'book':x['book'],'arm':arm,'S2':a['S2'],'E8':a['E8'],'oracle_equal':True})
(O/'RETURNS_AUDIT.json').write_text(json.dumps({'unit':returns350.test(),'physical_fixtures':rows},indent=2)+'\n')
print(json.dumps(rows))
