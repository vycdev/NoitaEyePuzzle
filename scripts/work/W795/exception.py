"""One independently sampled size per book. 0 row, 1 propagation, 2 branch, 3 yes, 4 cap."""
from digits import *
from practice import material
from fractions import Fraction

def validate(ev,b,a,e,s):
    sizes=(e,) if isinstance(e,int) else e
    choice={};lim=defaultdict(lambda:(0,1))
    for t,m,o in requests(ev,b,a):
        if m in sizes:
            if choice.setdefault((t,m),o)!=o:return False
        else:
            l,r=C.bins(m,o,s)
            i,j=lim[t]
            lim[t]=max(i,l),min(j,r)
            if lim[t][0]>=lim[t][1]:return False
    pools=L.make_pools(b)
    for g,y,t in ev:
        x=(a[g]+y)%len(b)
        pool=pools[b[x]]
        m=len(pool)
        u=Fraction(sum(lim[t]))/2
        q=choice[t,m] if m in sizes else int(m*u if s=='F' else (m-1)*u+Fraction(1,2))
        if sorted((z-a[g])%len(b) for z in pool)[q]!=y:return False
    return True

class ExceptionPair:
    def __init__(self,two=False,fast=False):
        self.p=[subprocess.Popen([GEN/('fast' if fast else 'two' if two else 'exception'),mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
                for mode in ('pair','clock')]
        self.cpu=[0.,0.]
        self.k=None
    def load(self,ev,k=83,n=82,full=None):
        for i,p in enumerate(self.p):
            if self.k is not None:p.stdin.write('0\n')
            p.stdin.write(f'{n} {k} {len(ev)}\n'+''.join('%d %d %d\n'%v for v in (ev if i==0 else ev[::-1])))
            p.stdin.flush()
        self.k=k;self.ev=ev;self.full=full
    def trial(self,b,e,s,seconds=.012,which=(0,1)):
        sizes=(e,) if isinstance(e,int) else e
        assert all(m>1 and m in Counter(b).values() for m in sizes)
        num=e if isinstance(e,int) else 100*e[0]+e[1]
        for i in which:
            f=self.p[i].stdin
            f.write(f'{num} {s} {seconds} '+' '.join(map(str,form(b)))+'\n')
            f.flush()
        rows=[]
        for i in which:
            result=self.p[i].stdout.readline().split()
            assert result
            code,nodes=map(int,result[:2])
            self.cpu[i]=float(result[3])
            if code==3:
                a=list(map(int,result[4:]))
                assert len(a)==self.k and all(0<=x<len(b) for x in a)
                assert validate(self.ev,b,a,e,s)
                if self.full:assert validate(self.full,b,a,e,s)
            rows.append([code,nodes])
        assert len({q[0]==3 for q in rows if q[0]!=4})<=1
        return rows
    def close(self):
        for p in self.p:
            p.stdin.close()
            assert p.wait()==0

def test(E):
    stats=Counter()
    r=rng('single_size')
    for n in range(2,6):
        for b in old.partitions(n):
            ev=[(r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(14)]
            E.load(ev,3,n)
            for e in sorted(set(Counter(b).values())-{1}):
                for s in 'RF':
                    ok=False
                    for a in product(range(n),repeat=3):
                        need=defaultdict(set)
                        rest=[]
                        for v,(t,m,o) in zip(ev,requests(ev,b,a)):
                            if m==e:need[t].add(o)
                            else:rest.append(v)
                        ok|=all(len(v)==1 for v in need.values()) and old.direct(rest,a,b,s,None)
                    rows=E.trial(b,e,s)
                    assert all((u[0]==3)==ok and u[0]!=4 for u in rows)
                    stats['tiny_'+str(ok)]+=1
    plants=[]
    for lang in range(2):
        for j in range(24):
            idx,B,f,s,b,a,dr=material('free',lang,j,r)
            e=r.choice(sorted(set(Counter(b).values())-{1}))
            digit=[r.randrange(e) for _ in range(150)]
            ws=[]
            for h,n in enumerate(old.P.LENS):
                z=r.randrange(len(old.P.kal(lang))-200)
                g=L.prev0(B,f)
                w=[W.C0[h],66,5][:f]
                for t,c in enumerate(old.P.kal(lang)[z:z+n-f]):
                    seq=b[a[g]:]+b[:a[g]]
                    ys=[y for y,x in enumerate(seq) if c==x]
                    o=digit[t] if len(ys)==e else L.ORD[s](len(ys),dr[t])
                    g=[x for x in B if x!=g][ys[o]]
                    w.append(g)
                ws.append(w)
            ev,full=ranks(ws,B,f)
            assert validate(ev,b,a,e,s)
            E.load(ev)
            rows=E.trial(b,e,s,.5)
            assert all(v[0]>=3 for v in rows)
            plants.append(rows)
    return stats,plants

def settings():
    return [(label,e,s) for label in menu() for e in sorted(set(Counter(books()[label]).values())-{1}) for s in 'RF']

def main():
    before=time.monotonic()
    E=ExceptionPair()
    stats,plants=test(E)
    print(stats,Counter((x[0],y[0]) for x,y in plants),E.cpu,flush=True)
    opt=settings()
    records=[]
    for name,d,ev,full in alltraces():
        E.load(ev,full=full)
        out=[]
        for label,e,s in opt:
            pair=E.trial(books()[label],e,s)
            out.append(pair)
        print(name,d,Counter((x[0],y[0]) for x,y in out),E.cpu,flush=True)
        records.append([name,d,out])
        save('exception.json',dict(controls=stats,plants=plants,settings=opt,fields='packet deck [[pair,clock] per setting]',
            entry='code nodes',rows=records,cpu=E.cpu,elapsed=time.monotonic()-before))
        if max(E.cpu)>230:break
    E.close()
if __name__=='__main__':main()
