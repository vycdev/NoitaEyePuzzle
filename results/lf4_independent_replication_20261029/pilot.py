#!/usr/bin/env python3
import os,subprocess,json,time,hashlib,datetime,math
from pathlib import Path
from fractions import Fraction
from instrument import gather,scatter
from counts import check
O=Path(__file__).resolve().parent;G=O/'generated';R=O.parents[1]
def select(start,n):
 en=[];fi=[];i=start
 while len(en)<n//2 or len(fi)<n//2:
  a=en if i%9<3 else fi
  if len(a)<n//2:a.append(i)
  i+=1
 return [v for pair in zip(en,fi) for v in pair]
def stage(name,start,n,ids=None):
 out=G/(name+'.jsonl');
 if out.exists():raise RuntimeError('output exists')
 env=os.environ.copy();env.update(EDIT_NAMESPACE='305000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
 tic=time.monotonic(); rows=[]
 with out.open('x') as f:
  for trial in (select(start,n) if ids is None else ids):
   p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),str(trial)],env=env,check=True,capture_output=True,timeout=180)
   x=json.loads(p.stdout); k8=x['key8'];k16=x['key16'];
   for k in ['deck','read','S','regionF','regionN','favorites']:assert k8[k]==k16[k]
   assert len(k8['actions'])==len(k16['actions'])
   result={'trial':trial,'language':x['language'],'arms':{},'equal_common_arrays':True}
   for arm,key,mode in [('LF4',k8,'LF4'),('K0',k8,'K0'),('TB3',k16,'K0')]:
    S=[]; guards=0
    for pt in x['pt']:
     c,g=gather(key,pt,mode);q,h=scatter(key,pt,mode);assert c==q and g==h
     assert scatter(key,c,mode,True)[0]==pt and gather(key,c,mode,True)[0]==pt
     assert not any(a==b for a,b in zip(c,c[1:]));S.append(c);guards+=g
    result['arms'][arm]={'S':S,'measurement':check(S),'guards':guards}
   f.write(json.dumps(result,separators=(',',':'))+'\n');f.flush();rows.append(result)
 print(name,'seconds',time.monotonic()-tic,flush=True)
 return rows
if __name__=='__main__':
 import sys
 stage(*({'pilot':('pilot',305010000,8),'calibration':('calibration',305020000,16)}[sys.argv[1]]))
