import json,os,subprocess
from pathlib import Path
import source350,physical350
O=Path(__file__).resolve().parent;ROOT=O.parents[1]
rows=[]
for f in ('contiguous','unigram','markov'):
 for i in (0,3):
  trial=350000000+i;env={**os.environ,'NOITA_DATA_ROOT':str(ROOT),'UV_THREADPOOL_SIZE':'1'}
  q=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'reference_fixture.cjs'),f,str(trial),str(i)],check=True,capture_output=True,env=env).stdout)
  pt=source350.make(f,trial,source350.book(i),341000000);assert pt==q['pt'];k=q['key8'];arms={}
  for arm in ('LF4','K0'):
   cipher=[physical350.pull(k,x,arm) for x in pt]
   assert all(physical350.locations(k,x,arm)==c and physical350.locations(k,c,arm,True)==x and physical350.pull(k,c,arm,True)==x for x,c in zip(pt,cipher))
   assert all(all(a!=b for a,b in zip(c,c[1:])) for c in cipher)
   arms[arm]=cipher
  rows.append({'family':f,'book':q['book'],'trial':trial,'characters_per_arm':sum(map(len,pt)),'roundtrip_both':True,'reader_outputs_differ':arms['LF4']!=arms['K0']})
assert all(r['reader_outputs_differ'] for r in rows)
(O/'PHYSICAL_FIXTURES.json').write_text(json.dumps({'exhaustive_tiny_cases':physical350.test(),'fixtures':rows},indent=2)+'\n')
print(json.dumps(rows))
