from rhythm import *
def projected(n,P,W,mode,d,bal):
    c=CNF(n);c.add(1)
    for h in range(len(P)):
        panel=[(t,e) for j,t,e in W if j==h]
        if mode!='gap':
            phaseset=[]
            for k in ([d] if mode=='period' else range(3,d)):
                for r in range(k):
                    v=c.new();phaseset.append(v)
                    for t,e in panel:
                        if (t+1)%k!=r and (t+2)%k!=r:
                            for sign in (-1,1):c.add(-v,*(sign*(i+1) for i in e))
            if mode=='period':
                c.add(*phaseset)
                continue
            active=c.new()
            c.add(*phaseset,active)
        guard=[-active] if mode=='mix' else []
        cuts={}
        for t,e in panel:
            m,l,r=c.new(),c.new(),c.new()
            for sign in (-1,1):c.add(*(sign*(i+1) for i in e),m,*guard)
            c.add(-m,l,r)
            for u in range(t-d,t):
                if u not in cuts:continue
                q,a,b=cuts[u]
                if 2<=t-u<=d-2:
                    c.add(-m,-q)
                    if t-u==2:
                        for sign in (-1,1):c.add(*(sign*(i+1) for i in P[h][u:t+3]),*guard)
                for x,y in itertools.product((0,1),repeat=2):
                    if 0<t-u+x-y<d:c.add(-(l,r)[x],-(a,b)[y])
            cuts[t]=(m,l,r)
    if bal:c.balance()
    b,rec=c.solve(300)
    if b not in '-?':
        assert not bal or max(Counter(b[:n]).values())<=(n+1)//2
        real=True
        for h,p in enumerate(P):
            ts=[t for j,t,e in W if h==j and len({b[v] for v in e})==1]
            assert domain(ts,mode,d)
            if mode=='mix':real &= any(phases(ts,k) for k in range(3,max(4,len(p)+1)))
        rec['real']=real
    return rec
def main():
    t=time.monotonic();P,S=read();out={}
    CNF.proc=subprocess.Popen([G/'sat2','compact'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    f=sys.argv[1]
    if f=='tiny':
        import rhythm
        rhythm.decide=projected
        out['tiny']=tiny(); print(out)
    else:
        W=starts(P,S,f)
        for arg in sys.argv[2:]:
            mode,d,bal=arg.split('_')
            out[arg]=projected(83,P,W,mode,int(d),int(bal))
            print(f,arg,out[arg],flush=True)
    out['seconds']=time.monotonic()-t
    (D/('project_'+'_'.join(sys.argv[1:])+'.json')).write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
