"""Independent direct window detector used only for carrier audits."""
import json,subprocess,random,os
from pathlib import Path
O=Path(__file__).resolve().parent

def prefix(a,b):
 n=0
 while n<min(len(a),len(b)) and a[n]==b[n]:n+=1
 return n

def direct(S):
 cuts=[max([0]+[prefix(s,t) for t in S[:i]]) for i,s in enumerate(S)];hits=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    low=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off);prior=-1
    if hi-low<24:continue
    for s in range(low,hi):
     f={};rev={};equal=0;e=s
     while e<hi:
      a,b=x[e],y[e+off]
      if (a in f and f[a]!=b) or (b in rev and rev[b]!=a):break
      f[a]=b;rev[b]=a;equal+=a==b;e+=1
     length=e-s
     if e>prior and length>=24 and 4*equal<=length and length-len(f)>=3:
      hits.append({'i':i,'j':j,'start':s,'end':e,'other_start':s+off,'other_end':e+off,'offset':off,'length':length,'strength':length-len(f),'distinct':len(f),'literal_equalities':equal,'arrows':sorted([list(p) for p in f.items()])})
     prior=max(prior,e)
 return hits

def fast(packets):
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'detect.cjs')],input=json.dumps(packets),capture_output=True,text=True,check=True,env={**os.environ,'UV_THREADPOOL_SIZE':'1'},timeout=600)
 return json.loads(p.stdout)

def test():
 randomizer=random.Random(305000001); packets=[]
 for t in range(8):
  S=[[randomizer.randrange(83) for _ in range(49)] for _ in range(9)]
  # Offset, repeated symbols and a bijective label shift are deliberate.
  a=[randomizer.randrange(13) for _ in range(30)]
  S[0][8:38]=a;S[1][12:42]=[(x+17+t)%83 for x in a]
  packets.append(S)
 H=fast(packets);found=0
 for S,h in zip(packets,H):
  own=direct(S)
  assert sorted(own,key=lambda z:(z['i'],z['j'],z['offset'],z['start']))==sorted(h,key=lambda z:(z['i'],z['j'],z['offset'],z['start']))
  found+=len(h)
 assert found>=8
 return {'packets':len(packets),'matched_spans':found,'comparison':'direct maximal-window versus pinned sliding detector'}
if __name__=='__main__':print(json.dumps(test()))
