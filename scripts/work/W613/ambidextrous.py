from rhythm import *
def instance(n,P,W,k,balanced=False,relax=False,cap=120):
    c=CNF(n);c.add(1)
    exceptions=[c.new() for _ in range(n)]
    # At-most budget on ranks. Include all relaxed clauses for propagation.
    c.atmost(exceptions,k)
    for h,t,e in W:
        for sign in (-1,1):
            c.add(*(sign*(v+1) for v in e),*(exceptions[v] for v in e))
    if not relax:
        choices=[]
        for p in P:
            local=[]
            for v in p:
                z=c.new()
                local.append(z)
                c.add(exceptions[v],-z,v+1)
                c.add(exceptions[v],z,-v-1)
            choices.append(local)
        for h,t,e in W:
            for sign in (-1,1):c.add(*(sign*v for v in choices[h][t:t+3]))
    if balanced:c.balance()
    b,rec=c.solve(cap)
    if b not in '-?':
        allowedset={i for i,v in enumerate(exceptions) if b[v-1]=='1'}
        assert len(allowedset)<=k
        assert not balanced or max(Counter(b[:n]).values())<=(n+1)//2
        if not relax:
            hands=[''.join(b[v-1] for v in row) for row in choices]
            mismatch=[v for p,x in zip(P,hands) for v,y in zip(p,x) if y!=b[v]]
            assert set(mismatch)<=allowedset
            assert all(len(set(hands[j][t:t+3]))==2 for j,t,_ in W)
            assert all(physical(p,j,W,b[:n],allowedset) for j,p in enumerate(P))
            rec.update(used=len(set(mismatch)),cells=len(mismatch))
    return rec

def physical(p,j,W,x,free):
    starts_here={t for h,t,e in W if h==j}
    tails={''}
    for t,v in enumerate(p):
        tails={(s+y)[-2:] for s in tails for y in ('01' if v in free else x[v])
               if t-2 not in starts_here or len(set(s+y))>1}
        if not tails:return False
    return True

def exhaust(n,P,W,k,bal,relax):
    for x in itertools.product('01',repeat=n):
        if bal and max(Counter(x).values())>(n+1)//2:continue
        for free in itertools.combinations(range(n),k):
            if relax:
                if all(set(e)&set(free) or len({x[v] for v in e})>1 for j,t,e in W):return True
            elif all(physical(p,j,W,x,free) for j,p in enumerate(P)):return True
    return False

def tinyflex():
    out=Counter()
    for i in range(90):
        r=rng('ambidextrous',i);n=r.randrange(3,8)
        P=[[r.randrange(n) for _ in range(r.randrange(4,12))] for j in range(3)]
        W=starts(P,None,'body')
        k=r.randrange(3)
        for relax in (True,False):
            bal=i%2==0
            ok=exhaust(n,P,W,k,bal,relax)
            rec=instance(n,P,W,k,bal,relax)
            assert rec['status']==('+' if ok else '-')
            out[str(relax)+rec['status']]+=1
    return out

def main():
    t=time.monotonic();P,S=read(); out={}
    CNF.proc=subprocess.Popen([G/'sat2','compact'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    f=sys.argv[1]
    if f=='tiny':
        out['tiny']=tinyflex()
        # Independent exact enumeration of all unordered pairs on inner windows.
        W=starts(P,S,'inner')
        s=Solver(); counts=Counter()
        for a,b in itertools.combinations(range(83),2):
            E=[e for _,_,e in W if a not in e and b not in e]
            z,c=s(E,83);counts[c]+=1
            assert z=='-'
        out['pairs']=counts;print(out,flush=True)
    else:
        W=starts(P,S,f)
        def run(k,bal,cap):
            rec=instance(83,P,W,k,balanced=bal,cap=cap)
            print(f,k,bal,rec,flush=True)
            out[str(k)+'_'+str(bal)]=rec
            return rec
        lo=0;hi=84
        for k in range(1,31):
            if sum(v['cpu'] for v in out.values())>185:break
            rec=run(k,False,120)
            if rec['status']!='-':break
            lo=k
        left=lo;right=31
        while left+1<right:
            used=sum(v['cpu'] for v in out.values())
            if used>=415:break
            k=30 if right==31 else (left+right)//2
            rec=run(k,True,min(60,int(420-used)))
            if rec['status']=='+':
                hi=right=min(k,rec['used'])
            else:left=k
        out['lower_free']=lo+1;out['upper_balanced']=hi
    out['seconds']=time.monotonic()-t
    (D/('ambi_'+f+'.json')).write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
