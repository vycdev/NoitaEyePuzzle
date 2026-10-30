#!/usr/bin/env python3
"""Independent tiny physical oracle and direct state CNF, step 331."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[name]='1'
import itertools, random, json, time, signal, hashlib, multiprocessing
from functools import lru_cache
from pathlib import Path
from pysat.solvers import Glucose4
ROOT=Path(__file__).resolve().parent
G=ROOT/'generated'; G.mkdir(exist_ok=True)
@lru_cache(None)
def actions(n,a,A=2):
    reads=range(0,2*A,2); ans=[]
    for cycle in [()] + [c for s in itertools.combinations(range(n),3) for c in (s,(s[0],s[2],s[1]))]:
        p=list(range(n))
        for i,x in enumerate(cycle): p[x]=cycle[(i+1)%len(cycle)]
        if all((p[r]+1)%n != 2*a for r in reads): ans.append(tuple(p))
    return ans
def cribs(l): return [(0,0,1,0,max(1,l//5)),(0,0,2,0,max(1,l//10)),(1,l//2,2,l-max(1,l//4),max(1,l//4))]
def fixture(n,l,seed):
    r=random.Random(seed); deck=tuple(r.sample(range(n),n)); acts=tuple(r.choice(actions(n,a)) for a in range(2)); words=[[r.randrange(2) for _ in range(l)] for _ in range(3)]
    for b,i,d,j,k in cribs(l): words[d][j:j+k]=words[b][i:i+k]
    return deck,acts,words
def forward(n,deck,acts,words,mode):
    A=len(acts); out=[]; guards=0
    for word in words:
        d=list(deck); h=[]; prev=None; body=[]
        for a in word:
            s=2*(a if mode=='K0' else (sum(h)-a)%A)
            if d[s]==prev: s=1; guards+=1
            c=d[s]; body.append(c); prev=c
            new=[None]*n
            for x,y in enumerate(acts[a]): new[x]=d[(y+1)%n]
            d=new; h=(h+[a])[-3:]
        out.append(body)
    return out,guards
def inverse(n,deck,acts,cipher,mode):
    A=len(acts); result=[]; guards=0
    for body in cipher:
        d=list(deck); h=[]; prev=None; word=[]
        for c in body:
            options=[]
            for a in range(A):
                s=2*(a if mode=='K0' else (sum(h)-a)%A)
                if d[s]==prev:s=1
                if d[s]==c: options.append((a,s))
            if len(options)!=1:return None
            a,s=options[0];guards+=s==1;word.append(a);prev=c
            d=[d[(acts[a][x]+1)%n] for x in range(n)];h=(h+[a])[-3:]
        result.append(word)
    return result,guards
def scatter(n,deck,acts,words,mode):
    A=len(acts); out=[]
    for word in words:
        pos=[deck.index(c) for c in range(n)];prev=None;hist=[]; body=[]
        for a in word:
            read=2*(a if mode=='K0' else (sum(hist)-a)%A)
            if prev is not None and pos[prev]==read:read=1
            c=pos.index(read);body.append(c);prev=c
            inv=[0]*n
            for x,v in enumerate(acts[a]): inv[v]=x
            pos=[inv[(p-1)%n] for p in pos];hist=(hist+[a])[-3:]
        out.append(body)
    return out
def keyclass(deck,acts,words,observed): return tuple(deck.index(c) for c in observed)+sum((tuple(x) for x in acts),())+sum((tuple(w) for w in words),())
def admitted(words,level,ref):
    if level!='C0' and any(words[b][i+x]!=words[d][j+x] for b,i,d,j,k in cribs(len(ref[0])) for x in range(k)):return False
    return level!='C2' or words[0][:4]==ref[0][:4]
def physical(n,cipher,mode,ref,A=2):
    observed=sorted(set(sum(cipher,[]))); out={x:set() for x in ('C0','C1','C2')};raw={x:0 for x in out};total=0
    for deck in itertools.permutations(range(n)):
      for acts in itertools.product(*(actions(n,a,A) for a in range(A))):
        total+=1; got=inverse(n,deck,acts,cipher,mode)
        if got is None: continue
        words,_=got; sig=keyclass(deck,acts,words,observed)
        for lev in out:
            if admitted(words,lev,ref):out[lev].add(sig);raw[lev]+=1
    return out,raw,total
class CNF:
 def __init__(self):self.n=0;self.cl=[]
 def var(self):self.n+=1;return self.n
 def one(self,k):
    vs=[self.var() for _ in range(k)];self.cl.append(vs)
    for x,y in itertools.combinations(vs,2):self.cl.append([-x,-y])
    return vs
 def add(self,*l):self.cl.append(list(l))
def _sat_local(n,cipher,mode,level,ref,seconds=120,cap=4096,A=2):
    t=time.monotonic(); f=CNF(); obs=sorted(set(sum(cipher,[]))); m=len(obs); acts=[actions(n,a,A) for a in range(A)]; av=[f.one(len(x)) for x in acts]
    init=[f.one(n) for _ in obs]
    for i,j in itertools.combinations(range(m),2):
      for x in range(n):f.add(-init[i][x],-init[j][x])
    texts=[]
    for body in cipher:
      pos=init; letters=[]; prev=None
      for t0,c in enumerate(body):
        w=f.one(A); letters.append(w); ci=obs.index(c)
        # The read site is a deterministic function of the current input and the previous three inputs.
        prior=letters[max(0,t0-3):t0]
        for vals in itertools.product(range(A),repeat=len(prior)+1):
          aa=vals[-1]; site=2*(aa if mode=='K0' else (sum(vals[:-1])-aa)%A)
          cond=[-v[z] for v,z in zip(prior+[w],vals)]
          if prev is None:f.add(*cond,pos[ci][site])
          else:
            pi=obs.index(prev)
            # prev at nominal read implies guard; otherwise read nominal.
            f.add(*cond,-pos[pi][site],pos[ci][1])
            f.add(*cond,pos[pi][site],pos[ci][site])
        nxt=[f.one(n) for _ in obs]
        for j in range(m):
          for aa in range(A):
            for k,act in enumerate(acts[aa]):
              for x in range(n):
                dest=act.index((x-1)%n)
                f.add(-w[aa],-av[aa][k],-pos[j][x],nxt[j][dest])
        pos=nxt;prev=c
      texts.append(letters)
    if level!='C0':
      for b,i,d,j,k in cribs(len(ref[0])):
       for x in range(k):
        for a in range(A):f.add(-texts[b][i+x][a],texts[d][j+x][a]);f.add(-texts[d][j+x][a],texts[b][i+x][a])
    if level=='C2':
      for i,a in enumerate(ref[0][:4]):f.add(texts[0][i][a])
    results=set();status='EXHAUSTED'
    if time.monotonic()-t>=seconds:return results,'TIMEOUT',time.monotonic()-t
    solver=Glucose4(bootstrap_with=f.cl)
    def alarm(sig,frame):solver.interrupt()
    old=signal.signal(signal.SIGALRM,alarm); signal.setitimer(signal.ITIMER_REAL,max(.000001,seconds-(time.monotonic()-t)))
    try:
      while True:
        ok=solver.solve_limited(expect_interrupt=True)
        if ok is None:status='TIMEOUT';break
        if not ok:break
        model=set(x for x in solver.get_model() if x>0)
        choose=lambda row:next(i for i,v in enumerate(row) if v in model)
        ip=[choose(v) for v in init]; ai=[choose(v) for v in av]; ws=[[choose(w) for w in row] for row in texts]
        sig=tuple(ip)+sum((acts[a][ai[a]] for a in range(A)),())+sum((tuple(w) for w in ws),())
        if sig in results:raise AssertionError('duplicate projection')
        results.add(sig)
        block=[-init[j][x] for j,x in enumerate(ip)]+[-av[a][ai[a]] for a in range(A)]+[-texts[b][i][a] for b,row in enumerate(ws) for i,a in enumerate(row)]
        solver.add_clause(block)
        if len(results)>=cap:status='CAP';break
    finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old);solver.delete()
    return results,status,time.monotonic()-t

def _sat_worker(conn,args):
    try: conn.send((_sat_local(*args),None))
    except BaseException as e: conn.send((None,repr(e)))
    finally: conn.close()
def sat(n,cipher,mode,level,ref,seconds=120,cap=4096,A=2):
    start=time.monotonic(); ctx=multiprocessing.get_context('fork'); parent,child=ctx.Pipe(False)
    worker=ctx.Process(target=_sat_worker,args=(child,(n,cipher,mode,level,ref,seconds*2+5,cap,A)))
    worker.start(); child.close()
    try:
        remaining=max(0,seconds-(time.monotonic()-start))
        if not parent.poll(remaining):
            worker.terminate();worker.join();return set(),'TIMEOUT',time.monotonic()-start
        result,error=parent.recv();worker.join()
        if error:raise RuntimeError(error)
        classes,status,_=result
        return classes,status,time.monotonic()-start
    finally:
        parent.close()
        if worker.is_alive():worker.terminate();worker.join()
