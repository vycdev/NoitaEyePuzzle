"""Late, isolated step320 reference on ciphertext-only sealed inputs."""
import json,sys,time,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'reference_adapter'))
import features as reference
from pipeline import NAMES,rename
src,dst,deadline=sys.argv[1:4];limit=int(sys.argv[4]) if len(sys.argv)>4 else 512
start=time.monotonic();n=0
with open(src) as f,open(dst,'x') as out:
 for line in f:
  if n>=limit:break
  if time.time()>=float(deadline):raise TimeoutError('reference deadline')
  packet=json.loads(line);S=packet['S'];R=rename(S,packet['seed']);views=[];windows=[]
  for body in (S,R):
   H=reference.detect(body);windows.append([[h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end']] for h in H]);vs=[]
   for drop in range(-1,9):
    values,_=reference.features(body,drop,H);assert set(values)==set(NAMES) and len(values)==189
    vs.append([float(values[name]) for name in NAMES])
   views.append(vs)
  out.write(json.dumps({'id':packet['id'],'original':views[0],'renamed':views[1],'windows':windows},separators=(',',':'),allow_nan=False)+'\n');n+=1
  if n%8==0:print('reference',n,'/',limit,file=sys.stderr,flush=True)
print(json.dumps({'packets':n,'views':n*10,'renamed_views':n*10,'seconds':time.monotonic()-start}),flush=True)
