"""One implicit free seam. Test all offsets by monotone skip counts."""
import itertools as it,json,time
from collections import Counter
import crib as c
from replay import controls,raw
from insertions import chronological,feasible,domains,powers,compatible

def family(bs,rows):
    ds=[(t,y,domains(t,y)) for t in bs for y in rows.values()]
    out=[]
    for s in powers(sorted(ds[0][-1])):
        if out and len(s)>len(out[0]): break
        if not any(feasible(d,s) for t,y,d in ds):
            assert all(not chronological(t,y,s) for t,y,d in ds)
            out.append(''.join(s))
    return out


class Table:
    def __init__(self,t,y):
        self.d=domains(t,y)
        self.live={a:(1<<len(q))-1 for a,q in self.d.items()}
        self.cache={}
        self.nodes=0

    def solve(self,sub):
        def visit(state):
            self.nodes+=1
            if not state: return True
            a=min(state,key=lambda k:bin(state[k]).count('1'))
            z=state.pop(a)
            if not state: return bool(z)
            while z:
                i=(z&-z).bit_length()-1
                z&=z-1
                nxt={}
                for b,w in state.items():
                    key=a,i,b
                    if key not in self.cache:
                        p=self.d[a][i]
                        self.cache[key]=sum(1<<j for j,q in enumerate(self.d[b]) if compatible(p,q))
                    opts=w & self.cache[key]
                    if not opts: break
                    nxt[b]=opts
                else:
                    if visit(nxt): return True
            return False
        return visit({k:self.live[k] for k in sub})


def test():
    r=c.rng('seam_tiny',1)
    n=0
    for _ in range(250):
        t=r.choices('ABCD',k=r.randrange(3,10))
        y=r.choices(range(4),k=len(t)+r.randrange(5))
        table=Table(t,y)
        for sub in powers(table.d):
            ok=any(all(len({z for a,z in zip(t,w) if a==v})==1 for v in sub)
                   for w in it.combinations(y,len(t)))
            assert ok==table.solve(sub)
            n+=1
    return n


if __name__=='__main__':
    start=time.monotonic()
    rows,a,bs=controls(0,'E',raw())
    result=dict(common=family(bs,rows),tiny=test(),pairs={})
    print(result,flush=True)
    for m,b in zip(c.MODES,bs):
        t=a+b
        for i in range(1,43):
            y=list(t[:i])+[0,1]+list(t[i:])
            table=Table(t,y)
            assert table.solve(table.d)
        stats=result['pairs'][m]={}
        order=[v for v,n in Counter(t).most_common() if n>1]
        for u,v in it.permutations(rows,2):
            table=Table(t,rows[u]+rows[v])
            s=order[:]
            if table.solve(s):
                s=[]
            else:
                for k in order[::-1]:
                    sub=[a0 for a0 in s if a0!=k]
                    if not table.solve(sub): s=sub
            stats[u+v]=[''.join(s),table.nodes]
            if time.monotonic()-start>600: raise TimeoutError
        print(m,Counter(s for s,n in stats.values()),flush=True)
    result['seconds']=time.monotonic()-start
    (c.OUT/'seam.json').write_text(json.dumps(result,indent=1)+'\n')
