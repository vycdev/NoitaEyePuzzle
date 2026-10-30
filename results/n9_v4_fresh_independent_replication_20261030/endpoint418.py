"""Find a fresh artificial endpoint-reason counterexample to the v3 mutation."""
import hashlib,json,random,subprocess
from pathlib import Path
from finite418 import G,domain,brute
R=Path(__file__).resolve().parent
assert hashlib.sha256((R/'source/search349.cpp').read_bytes()).hexdigest()==json.loads((R/'SOURCE_MANIFEST.json').read_text())['source_sha256']['source/search349.cpp']
rng=random.Random(418009992)
for i in range(10000):
 n=5;a=3;f=3;m=1+i%2;read=list(range(a));dom=domain(n,f,m)
 while True:
  S=list(range(n));rng.shuffle(S)
  allowed=[[k for k,(t,w) in enumerate(dom) if all(S[t[r]]!=read[j] for r in read)] for j in range(a)]
  if all(allowed):break
 ops=[dom[rng.choice(v)][0] for v in allowed]; ct=[]
 for b in range(9):
  d=list(range(n));row=[]
  for z in range(3+i%5):
   j=rng.randrange(a);row.append(d[read[j]]);d=[d[S[ops[j][x]]] for x in range(n)]
  ct.append(row)
 if i%2==0:ct[rng.randrange(9)][-1]=rng.randrange(n)
 ip=G/'endpoint.input';ip.write_text(' '.join(map(str,[n,a,f,m]))+'\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in ct)+'\n'+' '.join(map(str,S+read+list(range(f))))+'\n')
 for mode in range(3):
  op=G/'endpoint.tsv';p=subprocess.run([str(G/'v3bug'),str(ip),str(op),str(mode)],capture_output=True,text=True,timeout=10)
  if p.returncode and 'UNSOUND NOGOOD' in p.stderr:
   q=subprocess.run([str(G/'v4'),str(ip),str(op),str(mode)],capture_output=True,text=True,timeout=10,check=True)
   expected,_=brute(n,a,f,m,S,read,ct)
   found={}
   for line in op.read_text().splitlines():
    text,vec,num=line.split('\t');found[text,tuple(map(int,vec.split(',')))]=int(num)
   assert expected==found
   result={'status':'PASS','cases_examined':i+1,'mode':mode,'mutant_rejected':True,'v4_matches_bruteforce':True,'counterexample_input':ip.read_text(),'mutant_error':p.stderr[:500]}
   (R/'ENDPOINT_CONTROL.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True);raise SystemExit
 if i%500==0:print('examined',i+1,flush=True)
raise RuntimeError('No endpoint reason witness in fixed search')
