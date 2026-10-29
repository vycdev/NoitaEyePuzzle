#!/Users/vycdev/eyeloop/venv/bin/python
"""Throwaway source/key comparison against completed 341 fixture implementation."""
import hashlib,json,os,subprocess,time
from pathlib import Path
import source350 as s
O=Path(__file__).resolve().parent;ROOT=O.parents[1];G=O/'generated'
def main():
 out=[]
 for family in ('contiguous','unigram','markov'):
  for index in (0,3):
   trial=350000000+index
   env={**os.environ,'NOITA_DATA_ROOT':str(ROOT),'UV_THREADPOOL_SIZE':'1'}
   proc=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'reference_fixture.cjs'),family,str(trial),str(index)],env=env,check=True,capture_output=True)
   ref=json.loads(proc.stdout);new=s.make(family,trial,s.book(index),341000000)
   assert new==ref['pt']
   k=ref['key8'];assert len(k['actions'])==len(k['read'])
   for a,pairs in enumerate(k['core_pairs']):
    assert len(pairs)==8
    t=list(range(83))
    for x,y in pairs:
     assert x!=y;t[x],t[y]=t[y],t[x]
    assert [k['S'][x] for x in t]==k['actions'][a]
    assert all(k['actions'][a][p]!=k['read'][a] for p in k['read'])
   out.append({'family':family,'book':ref['book'],'trial':trial,'source_exact':True,'key_action_count':len(k['actions']),'eight_swaps_each':True,'accepted_rejection_condition':True,'source_sha256':hashlib.sha256(json.dumps(new,separators=(',',':')).encode()).hexdigest()})
 (O/'SOURCE_FIXTURES.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out))
if __name__=='__main__':main()
