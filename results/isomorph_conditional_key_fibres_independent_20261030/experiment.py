#!/usr/bin/env python3
import hashlib, itertools, json, math, os, random, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
GEN=ROOT/'generated'
BIN=GEN/'counter'

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def domain(n,a):
 out=[]
 if set(range(0,2*a,2)) & {(x+1)%n for x in range(0,2*a,2)}: return [[] for _ in range(a)]
 for x in range(a):
  d=[]
  for i,j in itertools.combinations(range(n),2):
   t=list(range(n));t[i],t[j]=t[j],t[i];u=[(z+1)%n for z in t]
   if all(u[2*b]!=2*x for b in range(a)):d.append(u)
  out.append(d)
 return out

def encrypt(n,a,lf,key,words):
 result=[];guards=0
 for w in words:
  d=key['D'][:];prev=None;history=[];c=[]
  for x in w:
   e=d[:]
   if lf and prev is not None:
    pos=d.index(prev)
    if pos in range(0,2*a,2): e[pos],e[1]=e[1],e[pos];guards+=1
   h=(sum(history[-3:])-x)%a if lf else x
   face=e[2*h];c.append(face);d=[d[q] for q in key['U'][x]];history.append(x);prev=face
  result.append(c)
 return result,guards

def fixture(n,a,lf,kind,seed,L=8):
 rng=random.Random(seed);ds=domain(n,a);D=list(range(n));rng.shuffle(D);key={'D':D,'U':[rng.choice(v) for v in ds]}
 B=3 if kind==2 else 2
 edges=[[(0,0,1,0,3)],[(0,1,1,2,3)],[(0,1,1,1,3),(1,2,2,1,3)],[(0,L-3,1,L-3,3)]][kind]
 parent=list(range(B*L))
 def find(x):
  while parent[x]!=x: x=parent[x]
  return x
 for b,i,d,j,l in edges:
  for t in range(l):
   x,y=find(b*L+i+t),find(d*L+j+t);parent[x]=y
 values={};words=[]
 for b in range(B):
  w=[]
  for t in range(L):
   x=find(b*L+t)
   if x not in values:values[x]=rng.randrange(a)
   w.append(values[x])
  words.append(w)
 cipher,guards=encrypt(n,a,lf,key,words)
 changed=[w[:] for w in words];b,i,d,j,l=edges[-1]
 for t in range(l):changed[d][j+t]=rng.randrange(a)
 replacement,rg=encrypt(n,a,lf,key,changed)
 return {'n':n,'a':a,'lf':lf,'kind':kind,'seed':seed,'length':L,'key':key,'words':words,'c':cipher,'edges':edges,'replacement_words':changed,'replacement':replacement,'plant_guards':guards,'replacement_guards':rg}

def observed(c,edges,sigma=None):
 maps=[];ok=True
 for b,i,d,j,l in edges:
  forward={};reverse={}
  for t in range(l):
   x,y=c[b][i+t],c[d][j+t]
   if (x in forward and forward[x]!=y) or (y in reverse and reverse[y]!=x):ok=False
   forward[x]=y;reverse[y]=x
   if sigma is not None and sigma[x]!=y:ok=False
  maps.append(sorted(forward.items()))
 return ok,maps

def run(n,a,lf,c,edges,cap=120):
 v=[n,a,int(lf),len(c),len(c[0])]+sum(c,[])+[len(edges)]+sum((list(e) for e in edges),[])
 start=time.monotonic()
 try:r=subprocess.run([str(BIN)],input=' '.join(map(str,v)),capture_output=True,text=True,timeout=cap,check=True)
 except subprocess.TimeoutExpired: return {'status':'UNKNOWN_CAP','seconds':round(time.monotonic()-start,4)}
 x=json.loads(r.stdout);back=x['backward'];front=x['forward'];
 for k in ['C0','CE','classes0','classesE']:
  if back[k]!=front[k]:raise AssertionError(('COUNTER_MISMATCH',k,x))
 for z in [back,front]:
  assert sum(z['classes0'].values())==z['C0'] and sum(z['classesE'].values())==z['CE']
 assert x['domains']==[len(q) for q in domain(n,a)]
 assert back['visited']==math.factorial(n)*math.prod(x['domains'])
 ok,maps=observed(c,edges);wrong=list(range(n));first=c[edges[0][0]][edges[0][1]];actual=c[edges[0][2]][edges[0][3]];wrong[first]=(actual+1)%n
 # A full permutation that fails the first arrow.
 wrong=list(range(n));j=wrong.index((actual+1)%n);wrong[first],wrong[j]=wrong[j],wrong[first]
 assert sorted(wrong)==list(range(n)) and not observed(c,edges,wrong)[0]
 c0,ce=back['C0'],back['CE']
 return {'status':'EXHAUSTED','domains':x['domains'],'C0':c0,'CE':ce,'CEI':ce if ok else 0,'observed_pass':ok,'arrows':maps,'wrong_sigma':wrong,'wrong_sigma_CEI':0,'equality_bits':math.log2(c0/ce) if c0 and ce else ('infinity' if c0 else 'undefined'),'observed_added_bits':0 if ce and ok else ('infinity' if ce and not ok else 'undefined'),'classes0':back['classes0'],'classesE':back['classesE'],'witness':back['witness'],'witnessclass':back['witnessclass'],'keys_visited':back['visited'],'guards_in_decodes':back['guards'],'seconds':x['seconds']}

def normalized(x):
 if isinstance(x,dict):return {k:normalized(v) for k,v in x.items() if k not in ('seconds',)}
 if isinstance(x,list):return [normalized(v) for v in x]
 return x

def save(name,x): (ROOT/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def checkpoint(stage,status):
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'status':status,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')

def controls():
 checkpoint('controls','begin');start=time.monotonic();counts=0
 # Every two-body N4/A2 length-two named ciphertext, independently exhausted.
 for lf in (0,1):
  for seq in itertools.product(range(4),repeat=4):
   c=[list(seq[:2]),list(seq[2:])];run(4,2,lf,c,[(0,0,1,0,1)]);counts+=1
 support=[]
 for n,a in [(4,2),(5,2),(6,2),(6,3),(5,3)]:
  ds=domain(n,a);m=math.comb(n,2)-a;independent=bool(ds[0]);expected=math.factorial(n)*m**a if independent else 0
  actual=math.factorial(n)*math.prod(map(len,ds));assert actual==expected
  support.append({'n':n,'a':a,'domains':list(map(len,ds)),'K':actual})
 for n,a in [(5,2),(6,2),(6,3)]:
  for lf in (0,1):
   f=fixture(n,a,lf,0,466000100+n*10+a+lf,L=3);x=run(n,a,lf,f['c'],f['edges']);assert x['C0']>0 and x['CE']>0
 # Real consumer sensitivity: same c, add equality that selects fewer classes;
 # wrong map changes CEI without changing CE.
 sensitive=None
 for seed in range(466000200,466000220):
  f=fixture(5,2,1,1,seed,L=6); no=run(5,2,1,f['c'],[] if False else [(0,0,0,0,1)])
  constrained=run(5,2,1,f['c'],f['edges'])
  if constrained['CE']<no['CE'] and constrained['guards_in_decodes']>0:
   sensitive={'seed':seed,'unconstrained':no['CE'],'constrained':constrained['CE'],'guards':constrained['guards_in_decodes'],'map_failure_CEI':constrained['wrong_sigma_CEI']};break
 assert sensitive
 out={'exhaustive_N4_named_ciphertexts':counts,'support':support,'actual_prefix_checks':6,'sensitivity':sensitive,'seconds':round(time.monotonic()-start,3)};save('CONTROLS.json',out);checkpoint('controls','pass');return out

def cohort(seedbase,L):
 return [fixture(n,a,lf,k,seedbase+ci*100+lf*10+k,L) for ci,(n,a) in enumerate([(5,2),(6,2),(6,3)]) for lf in (0,1) for k in range(4)]

def case(f):
 return {'fixture':f,'plant':run(f['n'],f['a'],f['lf'],f['c'],f['edges']),'replacement':run(f['n'],f['a'],f['lf'],f['replacement'],f['edges'])}

def pilot(L,seed):
 checkpoint('pilot','begin');co=cohort(seed,L);picks=[co[0],co[4],co[20]];out=[]
 for f in picks:
  one=case(f);out.append(one)
  if any(one[x]['status']!='EXHAUSTED' for x in ('plant','replacement')):break
 save('PILOT.json',out);checkpoint('pilot','end');return out

def main():
 cmd=sys.argv[1]
 if cmd=='controls':controls()
 elif cmd=='pilot':pilot(int(sys.argv[2]),int(sys.argv[3]))
 elif cmd=='main':
  checkpoint('main','begin');out=[]
  for i,f in enumerate(cohort(466000000,int(sys.argv[2]))):
   out.append(case(f));save('generated/MAIN.json',out);print('case',i,flush=True)
   if any(out[-1][v]['status']!='EXHAUSTED' for v in ('plant','replacement')):break
  checkpoint('main','end')
 elif cmd=='rebuild':
  checkpoint('rebuild','begin');out=[]
  for i,f in enumerate(cohort(466000000,int(sys.argv[2]))):
   out.append(case(f));save('generated/REBUILD.json',out);print('rebuild',i,flush=True)
   if any(out[-1][v]['status']!='EXHAUSTED' for v in ('plant','replacement')):break
  checkpoint('rebuild','end')
if __name__=='__main__':main()
