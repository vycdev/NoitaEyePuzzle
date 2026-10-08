"""Validate the extracted native raw-text DP against independent toy enumeration."""
import json,math,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;EXE=OUT/'contextual_text_scorer.exe'
COUNTS=[((0,),5),((1,),3),((2,),2),((3,),4),((0,0),1),((0,1),2),((1,2),1),((2,0),1),((3,1),2),((0,1,2),2),((2,1,0),1)]
WORDS={(0,1):0.4,(2,):0.35,(1,2,0):0.25}
BODIES=[[0,1,0,2,3,2],[1,3,2,0]]
def payload(maps,bodies=BODIES):
 lines=[f'4 {len(COUNTS)}']
 for token,count in COUNTS:lines.append(str(len(token))+' '+' '.join(map(str,token))+' '+str(count))
 lines.append(str(len(WORDS)))
 for w,p in WORDS.items():lines.append(str(len(w))+' '+' '.join(map(str,w))+' '+format(p,'.17g'))
 lines.append(str(len(bodies)))
 for b in bodies:lines.append(str(len(b))+' '+' '.join(map(str,b)))
 lines.append(str(len(maps)))
 for m in maps:lines.append(' '.join(map(str,m)))
 return ('\n'.join(lines)+'\n').encode('ascii')
def wb_prob(hist,char):
 uni={c:sum(count for t,count in COUNTS if len(t)==1 and t[0]==c) for c in range(4)};den=sum(uni.values())+2.0
 base={c:(uni[c]+0.5)/den for c in range(4)}
 def dist(h):
  if not h:return base
  low=dist(h[1:]);f={c:sum(n for t,n in COUNTS if len(t)==len(h)+1 and t[:-1]==h and t[-1]==c) for c in range(4)}
  N=sum(f.values());T=sum(v>0 for v in f.values())
  if not N:return low
  return {c:(f[c]+T*low[c])/(N+T) for c in range(4)}
 return dist(tuple(hist))[char]
def logadd(a,b):
 if a==-math.inf:return b
 if b==-math.inf:return a
 x=max(a,b);return x+math.log1p(math.exp(min(a,b)-x))
def py_body_score(text):
 n=len(text);dp=[-math.inf]*(n+1);dp[0]=0;h=.5
 for i in range(n):
  if dp[i]==-math.inf:continue
  dp[i+1]=logadd(dp[i+1],dp[i]+math.log(h*wb_prob(text[max(0,i-5):i],text[i])))
  for w,p in WORDS.items():
   if tuple(text[i:i+len(w)])==w:dp[i+len(w)]=logadd(dp[i+len(w)],dp[i]+math.log(h*p))
 return dp[n]
def main():
 maps=[tuple((i+j)%4 for i in range(83)) for j in range(4)]
 fixture=OUT/'NATIVE_CONTROL_INPUT.txt'
 if __import__('hashlib').sha256(payload(maps)).hexdigest()!=__import__('hashlib').sha256(fixture.read_bytes()).hexdigest():raise RuntimeError('pinned synthetic input differs from control payload')
 proc=subprocess.run([str(EXE)],input=payload(maps),capture_output=True,timeout=30,cwd=ROOT)
 if proc.returncode:raise RuntimeError(proc.stderr.decode(errors='replace'))
 out=json.loads(proc.stdout);checks=[]
 for m,row in zip(maps,out['scores']):
  texts=[[m[q] for q in b] for b in BODIES];py=[py_body_score(t) for t in texts]
  native=row['body_log_masses'];err=max(abs(x-y) for x,y in zip(py,native))
  agg=math.fsum(py);checks.append({'max_body_abs_error':err,'aggregate_abs_error':abs(agg-row['raw_log_mass'])})
  assert err<1e-11 and abs(agg-row['raw_log_mass'])<1e-11
 # Exercise persistent batch-scoring mode, used by bounded repair and chain search.
 prefix=payload([],BODIES).decode('ascii').rsplit('\n',2)[0]+'\n'
 proc=subprocess.Popen([str(EXE),'--server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT)
 proc.stdin.write(prefix);proc.stdin.flush();server_checks=0
 for m,row in zip(maps,out['scores']):
  proc.stdin.write(' '.join(map(str,m))+'\n');proc.stdin.flush();reply=json.loads(proc.stdout.readline())
  assert reply['body_log_masses']==row['body_log_masses'] and reply['raw_log_mass']==row['raw_log_mass']
  server_checks+=1
 proc.stdin.close();rc=proc.wait(timeout=10);assert rc==0,(rc,proc.stderr.read())
 print(json.dumps({'status':'PASS','native_binary_sha256':__import__('hashlib').sha256(EXE.read_bytes()).hexdigest(),'maps':len(maps),'body_score_checks':len(maps)*len(BODIES),'max_abs_error':max(max(x.values()) for x in checks),'persistent_server_map_checks':server_checks,'illegal_map_scoring':'PASS; scorer accepts arbitrary maps without legality filtering','scope':'Tiny synthetic counts/bodies only; no corpus, generated target, candidate or truth input.'},indent=2))
if __name__=='__main__':main()
