"""Unchanged relation puzzle consumer wrapper, pinned finite oracle, source constructor.

The same complete unknown-key task is used for synthetic gates and admitted eyes.
"""
from rf1017_common import *
from rf1017_freeze import entries
from rf1017_plants import menu_plant
from rf1017_models import readers,pull
from rf1017_physical import encrypt,decode

def run(name,ct,known,A,N=83,cap=300,mode=0,fault=0,table=None,rt=28):
 check(cap);ds=[list(range(A)),list(range(A)),[0],[0]];args=[N,A,len(ct),A,cap,10000,mode,fault,-1,rt]
 for d in ds:args+=[len(d)]+d
 args+=[-1]*N
 for c,k in zip(ct,known):args+=[len(c),len(k)]+c+k
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists();ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'relation_engine'),str(table or(G/'tables'/f'{A}_M61_A4.actions'))],stdin=fi,stdout=fo,check=True,timeout=cap+15)
 raw=[json.loads(s)for s in op.read_text().splitlines()];s=raw[-1];hs=[h for h in raw if'q'in h];assert len(hs)==s['hits'];s.update(name=name,A=A,N=N,cap=cap,fault=fault,wall_seconds=time.monotonic()-start,input_sha256=sha(ip),output_sha256=sha(op));append(G/'RELATION_CALLS1017.jsonl',s)
 if N==83 and not fault:
  for h in hs:
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
   assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(known)for t,a in enumerate(row))
 return s,hs

def reduced_actions(N=6,A=2):
 rs=[3*a for a in range(A)];out={};buf=bytearray()
 for u in range(A):
  for v in range(A):
   readers_old=[2*((a+v)%A)for a in range(A)];H=[None]*N
   for p,r in zip(rs,readers_old):H[p]=r
   rest=iter(p for p in range(N)if p not in readers_old)
   for p in range(N):
    if H[p]is None:H[p]=next(rest)
   inv=[H.index(p)for p in range(N)];rows=[]
   for a in range(A):
    b=(a+v)%A
    if b==0:old=[(p+1)%N for p in range(N)]
    else:
     bank=list(range(0,2*A,2));P=list(range(N))
     for group in[bank,[p for p in range(N)if p not in bank]]:
      shift=(b+u)%len(group)if group==bank else(3*b+u)%len(group)
      for i,p in enumerate(group):P[p]=group[(i+shift)%len(group)]
     old=[P[(p+1)%N]for p in range(N)]
    row=[inv[old[H[p]]]for p in range(N)];assert sorted(row)==list(range(N));rows.append(row);buf.extend(row)
   out[u,v,0,0]=rows
 p=G/'tables/reduced_A4.actions';p.write_bytes(buf);return out,p

def red_encode(w,q,pt,actions,N=6):
 rows=actions[tuple(w)];out=[]
 for text in pt:
  d=[q.index(p)for p in range(N)];body=[]
  for a in text:body.append(d[3*a]);d=[d[p]for p in rows[a]]
  out.append(body)
 return out

def oracle(ct,known,actions,N=6,A=2):
 # Enumerate every legal keyword and complete naming; decode in a separate
 # forward physical positions-of-cards representation, not lazy engine sites.
 hits=set()
 for w,rows in actions.items():
  inverse=[[P.index(p)for p in range(N)]for P in rows]
  for q in itertools.permutations(range(N)):
   texts=[];valid=True
   for b,cipher in enumerate(ct):
    positions=list(q);text=[]
    for t,y in enumerate(cipher):
     p=positions[y]
     if p%3 or p//3>=A:valid=False;break
     a=p//3
     if t<len(known[b])and known[b][t]>=0 and a!=known[b][t]:valid=False;break
     text.append(a);positions=[inverse[a][p]for p in positions]
    if not valid:break
    texts.append(tuple(text))
   if valid:hits.add((w,q,tuple(texts)))
 return hits

def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))

def finite():
 clock('stage4_finite_before');actions,table=reduced_actions();rng=random.Random(1016600000);cases=[];checks=[];faults={1:False,2:False,3:False}
 for i in range(12):
  # Include actual postfork returns with unequal plaintext readers. The form
  # constraint at a return must transport readers, never assert copied letters.
  for attempt in range(100000):
   w=list(rng.choice(list(actions)));q=list(range(6));rng.shuffle(q);x=[rng.randrange(2)for _ in range(5)];y=x[:1]+[rng.randrange(2)for _ in range(4)];ct=red_encode(w,q,[x,y],actions)
   if x[1]!=y[1]and ct[0][3]==ct[1][3]and x[3]!=y[3]:break
  else:raise AssertionError('No reduced unequal-reader return witness')
  known=[x[:],y[:]]
  for b in range(2):
   for t in[1,2,3]:known[b][t]=-1
  if i%3==2:ct[1][-1]=(ct[1][-1]+1)%6
  truth=oracle(ct,known,actions);s,hs=run(f'REL_TINY_{i:02}',ct,known,2,N=6,cap=10,mode=1,table=table,rt=3);got={sig(h)for h in hs};assert s['exhaustive']and got==truth,(i,len(got),len(truth))
  case=dict(i=i,ct=ct,known=known,oracle_keys=len(truth),consumer_keys=len(got),input_sha256=s['input_sha256'],output_sha256=s['output_sha256']);checks.append(case);cases.append((ct,known,truth))
 for fault in[1,2,3]:
  for i,(ct,known,truth)in enumerate(cases):
   s,hs=run(f'REL_FAULT{fault}_{i:02}',ct,known,2,N=6,cap=10,mode=1,fault=fault,table=table,rt=3)
   if {sig(h)for h in hs}!=truth:faults[fault]=True;break
  assert faults[fault],fault
 write(R/'RELATION_FINITE1017.json',dict(passed=True,instances=checks,faults_caught=faults,fault_definitions={'1':'missing body1 reset','2':'copied letter substituted for transported-reader equation','3':'reversed permutation composition'},oracle='all4keywords ×720complete namings, independently move positions of cards',full_key_sets_equal=True));clock('stage4_finite_done',instances=12,faults=3)

def known(entry,A):
 k=[[ABC[A].index(c)for c in s]for s in entry['prefixes']]
 for b in[0,1]:
  for t in range(24,28):k[b][t]=-1
 for t in range(24,30):k[2][t]=-1
 return k

def make_return(e,source,A,seed):
 # Supplied synthetic key conditions the disclosed differ/return mask.
 # The task authorizes the same conditioning for fresh owner gates.
 kr=random.Random(seed+10000);w=[kr.choice(d)for d in[list(range(A)),list(range(A)),[0],[0]]];q=list(range(83));kr.shuffle(q);rs=readers(A);P=[pull('M61_A4',tuple(w),a,A)for a in range(A)];rng=random.Random(seed+5000)
 texts=[[ABC[A].index(c)for c in s]for s in e['prefixes']];d=list(range(83))
 for a in texts[0][:24]:d=[d[p]for p in P[a]]
 for attempt in range(100000):
  ds=[d[:],d[:]];branches=[[],[]];good=True
  for t in range(4):
   a,b=rng.randrange(A),rng.randrange(A)
   if(t==0 and len({a,b,texts[2][24]})<3)or ds[0][rs[a]]==ds[1][rs[b]]:good=False;break
   branches[0].append(a);branches[1].append(b);ds=[[ds[j][p]for p in P[c]]for j,c in enumerate([a,b])]
  if good and ds[0][rs[texts[0][28]]]==ds[1][rs[texts[1][28]]]:break
 else:raise AssertionError('No return-conditioned form draw in100000trials')
 for b in[0,1]:texts[b][24:28]=branches[b]
 edited=dict(e,prefixes=[''.join(ABC[A][a]for a in b)for b in texts]);ans,ct=menu_plant(edited,source,A,seed)
 assert ans['w']==w and ans['q']==q and ct[0][28]==ct[1][28]and all(ct[0][t]!=ct[1][t]for t in range(24,28));ans.update(return_conditioning_attempts=attempt+1,original_entry=e['id'],return_conditioned=True)
 return ans,ct

