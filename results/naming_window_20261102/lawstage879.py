from laws879 import *
from decoder879 import decode

def run():
 checkpoint('law_before');tic=time.monotonic()
 bases=keybatch([dict(trial=879010000+i,index=i,A=27 if i%2==0 else 30)for i in range(256)],G/'law_bases')
 cells={};prices=collections.defaultdict(list);legacy=[];legal=0;notbuilt=[]
 # Check same 877 keys/trials, including the historical delay-one/two companions.
 import ctypes
 old=C.CDLL(str(ROOT/'results/reader_split_20261102/generated/native877.dylib'))
 old.encode877.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*5+[C.c_void_p]*3
 oldbases=keybatch([dict(trial=877010000+i,index=i,A=27 if i%2==0 else 30,check=True)for i in range(2)],G/'legacy_bases')
 for b in oldbases:
  k=tape(b,1,'W');assert k['actions']==b['old111']['actions']and k['tapes']==b['old111']['tapes']and k['core_attempts']==b['old111']['core_attempts']
  seq=[(i*i+7*i+3)%b['A']for i in range(1027)]
  for d in [1,2,3]:
   q=configure(k,d,d);c,g,s=encode(q,seq);out=(C.c_int*1027)();ng=C.c_int();ns=C.c_int()
   status=old.encode877(ints(seq),1027,ints(q['deck']),ints(q['read']),ints(sum(q['actions'],[])),ints(q['S']),b['A'],d,1,1,q['spare'],out,C.byref(ng),C.byref(ns))
   assert status==0 and c==list(out)and(g,s)==(ng.value,ns.value)
   legacy.append(dict(A=b['A'],delay=d,characters=1027,exact=True))
 with(G/'law_keys.jsonl').open('x')as f:
  for b in bases:
   rng=random.Random(b['trial']);bodies=[[rng.randrange(b['A'])for _ in range(n)]for n in L]
   tapes={(F,r):tape(b,F,r)for F in [0,1]for r in ['K','W']}
   for(F,route),k in tapes.items():
    if k.get('not_built'):notbuilt.append(dict(trial=b['trial'],F=F,route=route,key=k));continue
    audit(k);prices[F,route,b['A']].append(sum(math.log2(n)for n in k['core_attempts']))
    R=set(k['read'])
    if route=='W':
     assert not any(k['S'][p]in R for p in R)
     assert all(not any(u[p]in R for p in R)for u in k['actions']);legal+=1
    f.write(canon(dict(trial=b['trial'],F=F,route=route,A=b['A'],key=k))+'\n')
   jobs=[]
   for F in [0,1]:
    for route in ['K','W']:
     for N in [0,1]:jobs.append((f'A{F}{route}{N}',configure(tapes[F,route],3,3*N)))
   for d in range(5):
    for w in [0,1,2,3,5]:jobs.append((f'G{d}W{w}',configure(tapes[1,'W'],d,w)))
   for form,name in [(1,'WSUM'),(2,'TABLE'),(3,'OLD')]:jobs.append((name,configure(tapes[1,'W'],3,3,form)))
   for cell,k in jobs:
    if k.get('not_built'):continue
    z=cells.setdefault(cell,{}).setdefault(str(b['A']),dict(keys=0,characters=0,guards=0,selected=0,doubles=0))
    for body in bodies:
     cipher,g,s=encode(k,body);back,dg,ds=decode(cipher,k);assert back==body and(g,s)==(dg,ds)
     assert all(a!=b for a,b in zip(cipher,cipher[1:]));z['characters']+=len(body);z['guards']+=g;z['selected']+=s
    z['keys']+=1
   if b['index']%32==31:print('law',b['index']+1,round(time.monotonic()-tic,1),flush=True)
   assert time.monotonic()-tic<2100,'law stage time limit'
 price={f'F{F}_{route}_A{A}':dict(n=len(v),mean=sum(v)/len(v),median=sorted(v)[len(v)//2],min=min(v),max=max(v))for(F,route,A),v in prices.items()}
 write(D/'LAW.json',dict(passed=not notbuilt,cells=cells,whole_bank_legal_keys=legal,not_built=notbuilt,legacy=legacy,price_bits=price,seconds=time.monotonic()-tic))
 checkpoint('law_complete',seconds=time.monotonic()-tic,not_built=len(notbuilt),whole_bank_legal=legal)
if __name__=='__main__':run()
