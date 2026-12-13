"""Fewest token omissions needed for the equality-only subsequence test."""
import itertools as it,json,time,functools
from collections import Counter
import crib as c
from replay import controls,raw


class Relax:
    def __init__(self,row):
        self.row=row
        self.tuples={}
        for n in range(2,6):
            self.tuples[n]=[q for z in set(row)
                            for q in it.combinations([i for i,w in enumerate(row) if w==z],n)]
        self.domains=functools.lru_cache(maxsize=50000)(self.domain)

    def domain(self,places,n):
        out=[]
        for js in self.tuples[len(places)]:
            if js[0]<places[0] or len(self.row)-js[-1]<n-places[-1]: continue
            ds=tuple(j-i for i,j in zip(places,js))
            if all(a<=b for a,b in zip(ds,ds[1:])):
                out.append(tuple(zip(places,ds)))
        return out

    def solve(self,t):
        sets=[]
        for a,w in Counter(t).most_common():
            if w<=1: break
            opts=self.domains(tuple(i for i,v in enumerate(t) if v==a),len(t))
            if not opts: return None
            sets.append(opts)
        def search(groups,fixed):
            if not groups:
                sol=[]
                skip=0
                for i in range(len(t)):
                    skip=fixed.get(i,skip)
                    sol.append(i+skip)
                return sol
            groups.sort(key=len)
            for x in groups[0]:
                rem=[]
                for choices in groups[1:]:
                    options=[q for q in choices if all((i-j)*(u-v)>=0 for i,u in x for j,v in q)]
                    if not options: break
                    rem.append(options)
                else:
                    ans=search(rem,{**fixed,**dict(x)})
                    if ans is not None: return ans
        ans=search(sets,{})
        if ans is not None:
            assert len(ans)==len(set(ans))==len(t) and ans==sorted(ans)
            assert all(len({self.row[j] for i,j in enumerate(ans) if t[i]==a})==1 for a in set(t))
        return ans


def words(m):
    for i in range(8):
        v=c.B[:i]+c.B[i+1:]
        s=''.join(v)
        yield ''.join(z.lower() if f else z for z,f in c.flags([s,s[::-1],''.join(v[::-1])][m]))


def solve(t,z):
    n=0
    for d in range(6):
        for sub in it.combinations(range(len(t)),d):
            n+=1
            if n%1000==0 and time.monotonic()-start>720: raise TimeoutError
            w=''.join(v for i,v in enumerate(t) if i not in sub)
            ans=z.solve(w)
            if ans is not None: return dict(minimum=d,omit=sub,at=ans,tried=n)
    return dict(minimum=None,tried=n)


def tiny():
    for i in range(1,301):
        r=c.rng('drop',i)
        y=r.choices(range(4),k=10)
        t=''.join(r.choices('ABCD',k=5))
        ok=any(all(len({z for a,z in zip(t,w) if a==v})==1 for v in set(t))
               for w in it.combinations(y,len(t)))
        assert (Relax(y).solve(t) is not None)==ok


if __name__=='__main__':
    start=time.monotonic()
    tiny()
    rows,a,bs=controls(0,'E',raw())
    result={}
    for k,y in rows.items():
        z=Relax(y)
        for h,b in enumerate(bs):
            info=solve(b,z)
            info['word']=[i for i,w in enumerate(words(h)) if z.solve(w) is not None]
            print(k,h,info['minimum'],info['tried'],info['word'],flush=True)
            result[k+str(h)]=info
        z.domains.cache_clear()
    result['seconds']=time.monotonic()-start
    (c.OUT/'omit.json').write_text(json.dumps(result,indent=1)+'\n')
