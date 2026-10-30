"""Public synthetic graph fixtures, not source-law sampling or target data."""
import json,random,subprocess,pathlib,os,time
from graph683 import recount,L
from scan683 import clock
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';clock('detector_controls_before');rng=random.Random(683683); packets=[]
for n in range(4):
 S=[[rng.randrange(83) for _ in range(k)] for k in L]
 for i,j in ((0,1),(2,3),(4,5))[:n]:
  a=[rng.randrange(8) for _ in range(30)];S[i][30:60]=a;S[j][30:60]=[(v+31)%83 for v in a];S[i][29]=S[i][60]=a[0];S[j][29]=S[j][60]=(a[0]+32)%83
 packets.append(S)
t=time.monotonic();env=os.environ.copy();env.update(UV_THREADPOOL_SIZE='1');p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'detector661.cjs')],input=json.dumps(packets),text=True,capture_output=True,check=True,env=env);H=json.loads(p.stdout);result=[recount(h) for h in H];expected=[(0,0,0,0),(1,60,30,30),(2,120,60,60),(3,180,90,90)];assert result==expected,(result,expected)
(D/'DETECTOR_CONTROL.json').write_text(json.dumps({'status':'PASS','results':result,'published_detector':'unchanged authenticated 661 detector wrapper','purpose':'physical realizability of full-allocation graph rows; no new source law','seconds':time.monotonic()-t},indent=2)+'\n');clock('detector_controls_checkpoint')
