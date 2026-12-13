from rhythm import *
def bases(m):
    return [k for k in range(3,m+1) if k==4 or all(k%a for a in range(2,int(k**.5)+1))]
def modulo(P,W,n,threshold,bal,cap=450):
    c=CNF(n);c.add(1)
    cuts=[]
    for p in P:
        x={t:c.new() for t in range(1,len(p))}
        cuts.append(x)
        options=[]
        for k in bases(threshold-1 if threshold else max(len(p),4)):
            v=c.new();options.append(v)
            for bit in range((k-1).bit_length()):
                flags=[c.new(),c.new()]
                for t in x:c.add(-x[t],flags[((t%k)>>bit)&1])
                c.add(-flags[0],-flags[1],-v)
        space=c.new() if threshold else None
        if space:options.append(space)
        c.add(*options)
        for t in x:
            for u in range(t+1,min(t+max(3,threshold),len(p))):
                if u-t<3:c.add(-x[t],-x[u])
                else:c.add(-x[t],-x[u],-space)
    for j,t,e in W:
        for sign in (-1,1):
            c.add(*(sign*(v+1) for v in e),cuts[j][t+1],cuts[j][t+2])
    if bal:c.balance()
    b,rec=c.solve(cap)
    if b not in '-?':
        assert not bal or max(Counter(b[:n]).values())<=(n+1)//2
        real=True
        for h,p in enumerate(P):
            ts=[t for j,t,e in W if h==j and len({b[v] for v in e})==1]
            ok=any(phases(ts,k) for k in range(3,max(4,len(p)+1)))
            assert ok or (threshold and allowed(ts,threshold))
            real &= ok
        rec['real']=real
    return rec
def main():
    CNF.proc=subprocess.Popen([G/'sat2','compact'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    t=time.monotonic(); f=sys.argv[1]
    if f=='tiny':
        out=Counter()
        for i in range(100):
            r=rng('moduli',i);n=r.randrange(3,8)
            P=[[r.randrange(n) for _ in range(r.randrange(6,16))] for j in range(3)]
            W=starts(P,None,'body')
            for d in (0,11):
                def ok(x):
                    for h,p in enumerate(P):
                        ts=[a for j,a,e in W if h==j and len({x[v] for v in e})==1]
                        if not ((d and allowed(ts,d)) or any(phases(ts,k) for k in range(3,len(p)+1))):return False
                    return True
                ans=any(ok(x) for x in itertools.product('01',repeat=n))
                rec=modulo(P,W,n,d,False)
                assert rec['status']==('+' if ans else '-')
                out[str(d)+rec['status']]+=1
        for i in range(300):
            r=rng('modulipacket',i);m=r.randrange(98,137)
            ts=r.sample(range(m-2),r.randrange(3,12))
            brute=any(phases(ts,k) for k in range(3,m+1))
            reduced=any(phases(ts,k) for k in bases(m))
            assert brute==reduced
            out['full'+str(brute)]+=1
    else:
        P,S=read(); W=starts(P,S,f)
        d,bal=map(int,sys.argv[2:])
        out=modulo(P,W,83,d,bal)
    out['seconds']=time.monotonic()-t
    print(sys.argv[1:],out,flush=True)
    (D/('moduli_'+'_'.join(sys.argv[1:])+'.json')).write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
