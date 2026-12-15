"""Loss of evidence from substitutions or exceptional predecessor slots."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT,turns
from decide import valid
from practice809 import material
from collections import Counter
import itertools,subprocess,time,sys,json
from functools import lru_cache

def subsets(l):
    return sorted({sum(1<<((j+k)%l) for k in range(4)) for j in range(l)}|
                  {j for j in range(1,1<<l) if j.bit_count()<=3})

class Runner:
    def __init__(self,route):
        self.p=subprocess.Popen([GEN/'blocks'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.rev=route;self.cpu=Counter()
    def close(self):
        self.p.stdin.close();assert self.p.wait()==0
    def trial(self,ev,dr,s,l,n=82,A=27,tag='control'):
        lines=[f'{n} {l} {A} {self.rev} {int(s=="R")} {len(ev)} 1']
        lines.extend(f'{x} {y} {dr[t]}' for x,y,t in ev)
        self.p.stdin.write('\n'.join(lines)+'\n');self.p.stdin.flush()
        out=self.p.stdout.readline().split()
        assert out[0]=='OK'
        self.cpu[tag]+=float(out[-1])
        values={}
        expected=0
        for j in range(2,len(out)-1,3):
            mask,k,q=map(int,out[j:j+3])
            assert k==n**(mask.bit_count()-1)
            expected+=k
            values[mask]=q
        assert list(values)==subsets(l) and int(out[1])==expected
        return values

def disjoint(weights,l):
    D=[0]*(1<<l)
    for t in range(1,1<<l):
        v=t
        while v:
            if v in weights:D[t]=max(D[t],weights[v]+D[t^v])
            v=(v-1)&t
    blocks=[sum(1<<((j+k)%l) for k in range(4)) for j in range(l)]
    return max(D[-1],(sum(weights[b] for b in blocks)+3)//4)

def cover(weights,l):
    # For every S a lower bound k(S) on sum e_r. Branch on one more
    # exception inside an unmet S. Unbounded nonnegative counts relax slot limits.
    v=[(tuple(i for i in range(l) if mask>>i&1),k) for mask,k in weights.items() if k]
    v.sort(key=lambda t:(len(t[0]),-t[1]))
    @lru_cache(None)
    def solve(e):
        for rows,k in v:
            if sum(e[i] for i in rows)<k:
                return 1+min(solve(e[:i]+(e[i]+1,)+e[i+1:]) for i in rows)
        return 0
    result=solve((0,)*l)
    solve.cache_clear()
    return result

def bound(values,ev,l,A,n=82,check=False):
    # 252//(n-A+1) is a valid floor, including when relaxing sizes to 56.
    diff=252-252//(56 if n==82 else n-A+1)
    lost={h:max(0,(c-252*A+diff-1)//diff) for h,c in values.items()}
    y=[set() for _ in range(n+1)]
    for x,r,t in ev:y[x].add(r)
    slots={}
    for mask,d in lost.items():
        total=k=0
        if d:
            for a in sorted((len(v) for x,v in enumerate(y) if mask>>(x%l)&1),reverse=True):
                total+=a;k+=1
                if total>=d:break
            assert total>=d
        slots[mask]=k
    count=disjoint(lost,l)
    h=cover(slots,l)
    if check:
        assert h>=disjoint(slots,l)
        for t in range(h+1):
            possible=any(all(sum(mask>>i&1 for i in z)>=v for mask,v in slots.items() if v)
                         for z in itertools.combinations_with_replacement(range(l),t))
            assert possible==(t==h)
    return [count,(count+1)//2,h]

def oracle(ev,dr,s,l,n,A):
    @lru_cache(None)
    def price(points):
        for m in range(n-A+1,0,-1):
            for others in itertools.combinations(range(1,n),m-1):
                if all(sum(j<=y for j in others)==L.ORD[s](m,dr[t]) for y,t in points):return 252//m
        raise AssertionError
    def cost(mask,w):
        grouped=[[[] for _ in range(n)] for _ in range(l)]
        for x,y,t in ev:
            r=x%l
            if mask>>r&1:grouped[r][(x+w[r]+y)%n].append((y,t))
        rows=[i for i in range(l) if mask>>i&1]
        return sum(max(price(tuple(grouped[i][b]+grouped[j][b])) for i,j in
                   itertools.combinations_with_replacement(rows,2)) for b in range(n))
    out={}
    for mask in subsets(l):
        rows=[i for i in range(l) if mask>>i&1]
        out[mask]=min(cost(mask,dict(zip(rows,(0,)+tail))) for tail in itertools.product(range(n),repeat=len(rows)-1))
    return out

def controls(p):
    r=rng('blockchecks')
    total=Counter()
    for j in range(32):
        n=4+j%2; l=4+j%2
        A=r.randint(1,n-1)
        dr=tape(j%3);s='RF'[j//2%2]
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(3+j%9)]
        z=p.trial(ev,dr,s,l,n,A)
        assert z==oracle(ev,dr,s,l,n,A)
        D,_,H=bound(z,ev,l,A,n,True)
        total['positive_bounds']+=D>0
        # Exact minimum omitted visits over words and books.
        books=[b for b in old.partitions(n) if len(set(b))==A]
        for tail in itertools.product(range(n),repeat=l-1):
            w=(0,)+tail
            for b in books:
                failed=[x for x,y,t in ev if not valid([(x,y,t)],dr,s,w,b)]
                assert len(failed)>=D and len(set(failed))>=H
                total['deletions']+=1
        total['tiny']+=1
    for lang in range(2):
        text=old.P.kal(lang)
        for j in range(24):
            l=5+j%4
            i,B,f,s,_,book=material(r,'free',lang,j)
            w=[r.randrange(82) for _ in range(l)]
            turn=turns(B,w)
            exceptions=0
            if j>=12:
                exceptions=(1,3,6,12,24,40)[(j-12)%6]
                for x in r.sample(range(83),exceptions):
                    turn[B[x]]=(turn[B[x]]+r.randrange(1,82))%82
            ws=[]
            for h,size in enumerate(old.P.LENS):
                o=r.randrange(len(text)-size)
                letters=text[o:o+size-f]
                ws.append([W.C0[h],66,5][:f]+old.encode(B,f,s,book,turn,tape(i),letters))
            if not exceptions:
                changes=(1,5,20,50,100,250)[j%6]
                for _ in range(changes):
                    a=r.choice(ws);k=r.randrange(f,len(a))
                    a[k]=r.choice([v for v in B if v not in (a[k],a[k+1] if k+1<len(a) else None,
                                 a[k-1] if k>f else (B[0] if f==1 else 5))])
            ev=trace(ws,B,f)
            assert ev is not None
            z=p.trial(ev,tape(i),s,l)
            D,G,H=bound(z,ev,l,len(set(book)),check=True)
            if exceptions:
                assert H<=exceptions
                total['exceptions']+=1
            else:
                assert G<=changes
                total['substitutions']+=1
            total['altered_nonzero']+=int(D>0)
    return total

def main(route):
    p=Runner(route)
    start=time.monotonic()
    stats=controls(p)
    print(route,stats,p.cpu,flush=True)
    records=[]
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        rows=[]
        for i,f,s in C.SETTINGS:
            ev=trace(ws,D[L.NAMED[i][0]],f)
            if ev is None:continue
            for l in range(5,9):
                if p.cpu[tag]>165:continue
                z=p.trial(ev,tape(i),s,l,tag=tag)
                rows.append([i,f,s,l,list(z.values())])
        print(name,len(rows),p.cpu,flush=True)
        records.append([name,rows])
    p.close()
    save('blocks'+str(route),dict(packets=records,practice=stats,cpu=p.cpu,elapsed=time.monotonic()-start))

def collect():
    left,right=[dict(json.loads((OUT/f'blocks{r}.json').read_text())['packets']) for r in range(2)]
    rows=[]
    for name,ws,D in packets():
        for u,v in zip(left[name],right[name]):
            assert u==v
            i,f,s,l,scores=u
            ev=trace(ws,D[L.NAMED[i][0]],f)
            z=dict(zip(subsets(l),scores))
            results=[bound(z,ev,l,A,check=name=='eye') for A in C.A_LIST]
            rows.append([name,i,f,s,l,results])
    save('losses',dict(columns='packet i f s L (ignored visits, substitutions, slots) per A',rows=rows))

if __name__=='__main__':
    if sys.argv[1]=='collect':collect()
    else:main(int(sys.argv[1]))
