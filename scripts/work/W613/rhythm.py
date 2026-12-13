from breaks import *
class CNF:
    proc=None
    def __init__(self,n):
        self.n=self.orig=n; self.db=[]
    def new(self):
        self.n+=1;return self.n
    def add(self,*lits):
        row=list(dict.fromkeys(lits))
        assert all(v and abs(v)<=self.n and -v not in row for v in row)
        self.db.append(row)
    def atmost(self,x,k):
        # y[j] is forced when the prefix has at least j+1 true inputs.
        prev=[]
        for v in x:
            row=[self.new() for _ in range(min(k,len(prev)+1))]
            if k:self.add(-v,row[0])
            else:self.add(-v)
            for j,u in enumerate(prev):
                self.add(-u,row[j])
                self.add(-u,-v,*([row[j+1]] if j+1<k else []))
            prev=row
    def balance(self):
        for sign in (1,-1):self.atmost([sign*i for i in range(1,self.orig+1)],(self.orig+1)//2)
    def solve(self,cap=120):
        if CNF.proc is None:
            CNF.proc=subprocess.Popen([G/'sat'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        p=CNF.proc
        p.stdin.write(f'{self.n} {len(self.db)} {self.orig} {cap}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in self.db))
        p.stdin.flush()
        status,conf,dec,cpu,b=p.stdout.readline().split()
        if status=='+':
            assert len(b)==self.n and all(any((b[abs(v)-1]=='1')==(v>0) for v in row) for row in self.db)
        return b,dict(status=status,conflicts=int(conf),decisions=int(dec),cpu=float(cpu),clauses=len(self.db),variables=self.n)

def allowed(ts,d):
    last={-d}
    for t in ts:
        last={c for c in (t+1,t+2) if any(c==p or c>=p+d for p in last)}
    return bool(last)
def phases(ts,d):
    return [r for r in range(d) if all((t+1-r)%d==0 or (t+2-r)%d==0 for t in ts)]
def domain(ts,mode,d):
    if mode=='gap':return allowed(ts,d)
    if mode=='period':return bool(phases(ts,d))
    return allowed(ts,d) or any(phases(ts,k) for k in range(3,d))

def decide(n,P,W,mode,d,bal):
    c=CNF(n);c.add(1)
    cuts=[]
    for p in P:
        x={t:c.new() for t in range(1,len(p))}
        cuts.append(x)
        if mode!='period':
            switch=[c.new()] if mode=='mix' else []
            for t in x:
                for u in range(t+1,min(t+d,len(p))):
                    c.add(-x[t],-x[u],*[-v for v in switch])
        if mode!='gap':
            choices=[] if mode=='period' else switch
            for k in ([d] if mode=='period' else range(3,d)):
                for r in range(k):
                    v=c.new(); choices.append(v)
                    for t in x:
                        if t%k!=r:c.add(-v,-x[t])
            c.add(*choices)
    for j,t,e in W:
        for sign in (1,-1):
            c.add(*(sign*(v+1) for v in e),cuts[j][t+1],cuts[j][t+2])
    if bal:c.balance()
    b,rec=c.solve()
    if b not in '-?':
        assert not bal or max(Counter(b[:n]).values())<=(n+1)//2
        real=True; counts=[]
        for h,p in enumerate(P):
            ts=[t for j,t,e in W if h==j and len({b[v] for v in e})==1]
            assert domain(ts,mode,d)
            used=[t for t,v in cuts[h].items() if b[v-1]=='1']
            assert all(t+1 in used or t+2 in used for t in ts)
            if mode=='gap': assert all(y-x>=d for x,y in zip(used,used[1:]))
            if mode=='mix': real &= any(phases(ts,k) for k in range(3,max(4,len(p)+1)))
            counts.append(len(used))
        rec.update(real=real,cuts=counts)
    return rec

def tiny():
    counts=Counter()
    for i in range(120):
        r=rng('rhythm',i);n=r.randrange(3,9);d=r.randrange(3,8)
        P=[[r.randrange(n) for _ in range(r.randrange(6,15))] for j in range(3)]
        W=starts(P,None,'body')
        for mode in ('period','gap','mix'):
            bal=i%2
            def ok(x):
                if bal and max(Counter(x).values())>(n+1)//2:return False
                return all(domain([t for j,t,e in W if j==h and len({x[v] for v in e})==1],mode,d) for h in range(3))
            good=any(ok(x) for x in itertools.product('01',repeat=n))
            rec=decide(n,P,W,mode,d,bal)
            assert rec['status']==('+' if good else '-')
            counts[mode+rec['status']]+=1
    return counts

def main():
    t=time.monotonic();P,S=read(); out={}
    if sys.argv[1]=='tiny':
        out['tiny']=tiny();print(out)
    else:
        f=sys.argv[1];W=starts(P,S,f)
        def run(mode,d,bal):
            key=f'{mode}{d}_{bal}'
            rec=decide(83,P,W,mode,d,bal)
            print(f,key,rec,flush=True)
            out[key]=rec
            return rec
        top=137
        for d in range(3,138):
            rec=run('gap',d,0)
            if rec['status']=='-':
                top=d;break
            if rec['status']=='?':break
            if run('gap',d,1)['status']=='?':break
        for d in range(3,top):
            rec=run('period',d,0)
            if rec['status']=='+':run('period',d,1)
            if rec['status']=='?':break
        for d in range(5,139,3):
            rec=run('mix',d,0)
            if rec['status']!='+':break
            if rec['real']:
                q=run('mix',d,1)
                if q.get('real') or q['status']!='+':break
    out['seconds']=time.monotonic()-t
    (D/('rhythm_'+sys.argv[1]+'.json')).write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
