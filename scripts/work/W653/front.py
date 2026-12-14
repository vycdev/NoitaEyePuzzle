from routes import *
import subprocess
tmp=Path('generated/work_W653')

class Native:
    def __init__(self,name,*opts):
        self.last=None
        self.proc=subprocess.Popen([tmp/name,*opts],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def __call__(self,g,s,q,cap=599,extra=()):
        v=sorted(g[0])
        if self.last is not g:
            self.last=g
            self.rows=[''.join(str((g[0][i]>>j&1)+2*(g[1][i]>>j&1)) for j in v) for i in v]
        print(len(v),s,q,cap,*self.rows,*extra,file=self.proc.stdin,flush=True)
        a,b,c,*z=self.proc.stdout.readline().split()
        d=dict(status=['UNSAT','SAT','UNKNOWN'][int(a)],nodes=int(b),cpu=float(c))
        if a=='1':
            assert len(z)==len(v)
            d['route']=dict(zip(v,map(int,z)))
        return d
    def close(self):
        self.proc.stdin.close()
        assert self.proc.wait()==0

def test(fn):
    checked=Counter()
    for i in range(130):
        rng=random.Random(int.from_bytes(hashlib.sha256(f'W653|front|{i}'.encode()).digest(),'big'))
        a=rng.randint(1,5)
        runs=[(p,0,[rng.randrange(a) for _ in range(rng.randint(1,16))])
              for p in range(rng.randint(1,4))]
        if i==128:
            runs=[(0,0,list(range(5))*2),(1,0,list(range(5))+list(reversed(range(5))))]
        if i==129:
            # Three mutually incompatible signs plus two extras, one can only
            # join a stack, the other only a queue.
            runs=[]
            for x,y in itertools.combinations(range(5),2):
                if x!=3 and y!=3:runs.append((len(runs),0,[x,y,x,y]))
                if y!=4:runs.append((len(runs),0,[x,y,y,x]))
        g,_,n=conflicts(runs)
        v=list(g[0])
        for total in range(len(v)+1):
            for s in range(total+1):
                q=total-s
                ok=any(simulate(runs,dict(zip(v,ds)),s) for ds in itertools.product(range(total),repeat=len(v)))
                r=fn(g,s,q)
                check(r,runs,s,q,n)
                assert r['status']==('SAT' if ok else 'UNSAT')
                if i==128: assert ok==(total==5)
                if i==129 and total==3:assert ok==(s in (1,2))
                checked[r['status']]+=1
    return checked

if __name__=='__main__':
    f=Native('typed')
    print(test(f))
    for name,runs in frames().items():
        g,b,n=conflicts(runs)
        for k in (range(13,20) if name!='M' else range(4,10)):
            vals=[]
            for s in range(k+1):
                r=f(g,s,k-s,.15)
                check(r,runs,s,k-s,n)
                vals.append(dict(UNSAT='-',SAT='+',UNKNOWN='?')[r['status']])
            print(name,k,''.join(vals),flush=True)
    f.close()
