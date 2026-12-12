"""Count all-L survival under a uniform keyword rearrangement, synthetic only."""
from collections import Counter
from functools import lru_cache
from itertools import permutations
from math import factorial
import json,time
import trial as T
import replay as R
import returns as U
import specificity as S


def pop(m):
    return bin(m).count('1')


class CounterDP:
    def __init__(self,key,b,data,clips):
        self.z=sorted(set(map(T.A.index,key)))
        self.n=len(key)
        self.counts=tuple(key.count(T.A[j]) for j in self.z)
        self.full=(1<<len(self.z))-1
        self.allowed=[sum(1<<j for j,z in enumerate(self.z) if (p-z)%83 in U.SETS[2]) for p in range(83)]
        self.rules=[]
        for panel,start,text in clips:
            constraints=[]
            x=data[panel]
            for t in range(start,start+len(text)):
                c=x[t]
                prev=set(x[:t])
                base=0 if b else len(prev)
                if c in prev:
                    gap=x[t-1::-1].index(c)
                    recent=len(set(x[t-gap:t]))
                    p=82-recent if b else recent
                    constraints.append((t%self.n,-1,0,p,-1))
                elif c not in self.z:
                    before={a for a in range(c)}|set(self.z)
                    p=base+len(before-prev)
                    constraints.append((t%self.n,-1,0,p,-1))
                else:
                    # Rank among the remaining keyword labels in candidate first-use order.
                    group=sum(1<<j for j,v in enumerate(self.z) if v!=c and v not in prev)
                    constraints.append((t%self.n,self.z.index(c),group,base,-1))
            self.rules.append(constraints)

    def start(self,mask):
        domains=[self.full]*self.n
        pending=[]
        for i,rs in enumerate(self.rules):
            if mask>>i&1:
                for t,c,g,p,z in rs:
                    if c<0:
                        domains[t]&=self.allowed[p]
                    else:
                        pending.append((t,c,g,p,z))
        return self.simplify(0,0,domains,pending)

    def simplify(self,t,used,domains,pending):
        keep=[]
        for a,c,g,p,z in pending:
            lo=p+pop(used&g)
            hi=p+pop(g)
            any_ok,all_ok=0,self.full
            for y in range(lo,hi+1):
                any_ok|=self.allowed[y]
                all_ok&=self.allowed[y]
            current=(1<<z) if a<t else domains[a]
            if not (current&any_ok):
                return None
            if a>=t:
                domains[a]&=any_ok
            if current&any_ok&~all_ok:
                keep.append((a,c,g,p,z))
        if not all(domains[t:]):
            return None
        return tuple(domains),tuple(keep)

    def step(self,t,j,used,state):
        domains,pending=state
        if not (domains[t]>>j&1):
            return None
        domains=list(domains)
        domains[t]=0
        left=[]
        for a,c,g,p,z in pending:
            if a==t:
                z=j
            if c==j:
                valid=self.allowed[p+pop(used&g)]
                if a<=t:
                    if not (valid>>z&1):
                        return None
                else:
                    domains[a]&=valid
            else:
                left.append((a,c,g,p,z))
        return self.simplify(t+1,used|(1<<j),domains,left)

    def accepts(self,key,mask):
        state=self.start(mask)
        used=0
        for t,ch in enumerate(key):
            if state is None:
                return False
            j=self.z.index(T.A.index(ch))
            state=self.step(t,j,used,state)
            used|=1<<j
        return state is not None

    def count(self,mask):
        @lru_cache(None)
        def walk(counts,state):
            if state is None:
                return 0
            t=self.n-sum(counts)
            if t==self.n:
                assert not state[1]
                return 1
            if not state[1] and all(v==self.full for v in state[0][t:]):
                return mult(counts)
            used=sum(1<<j for j,n in enumerate(counts) if n<self.counts[j])
            total=0
            for j,n in enumerate(counts):
                if n:
                    nxt=self.step(t,j,used,state)
                    if nxt is not None:
                        total+=walk(counts[:j]+(n-1,)+counts[j+1:],nxt)
            return total
        v=walk(self.counts,self.start(mask))
        walk.cache_clear()
        return v


def mult(counts):
    v=factorial(sum(counts))
    for n in counts:
        v//=factorial(n)
    return v


def direct(data,clips,key,b):
    mask=0
    for i,(panel,start,p) in enumerate(clips):
        q=T.cipher(data[panel][:start+len(p)],key,'back' if b else 'front',False)
        if all(j in U.SETS[2] for j in q[start:]):
            mask|=1<<i
    return mask


def tiny():
    keys=['EEGORS','GGS E',' RSOEG']
    g=T.seed('Tiny',0)
    checks=0
    for key in keys:
        for b in (0,1):
            for _ in range(4):
                data=[]
                for i in range(3):
                    x=list(map(T.A.index,key))+[g.randrange(83) for _ in range(8)]
                    g.shuffle(x)
                    data.append(x)
                clips=[(i,i,[0]*6) for i in range(3)]
                dp=CounterDP(key,b,data,clips)
                hist=Counter(direct(data,clips,''.join(k),b) for k in set(permutations(key)))
                for mask in range(1,8):
                    assert dp.count(mask)==sum(v for k,v in hist.items() if k&mask==mask)
                    checks+=1
    return checks


def main():
    start=time.monotonic()
    report={'tiny':tiny(),'cases':[]}
    print(report)
    short=json.loads((T.DEST/'Short.json').read_text())
    verse=list(T.verse())
    for rec in short['cases']:
        i=rec['case']
        h,lang,place=i//6,(i//3)%2,i%3
        n,b,r=R.specs[h]
        if r:
            continue
        data,clips=S.restore(h,lang,place,rec,verse[lang])
        dp=CounterDP(T.KEYS[n],b,data,clips)
        den=mult(dp.counts)
        counts=[dp.count(mask) for mask in range(8)]
        union=sum((1 if pop(a)%2 else -1)*counts[a] for a in range(1,8))
        assert counts[0]==den and 0<=union<=den
        sampled=0
        for rep in range(199):
            k=S.shuffles(f'Short-{i}-Keyword',rep)[n]
            hit=direct(data,clips,k,b)
            sampled+=int(bool(hit))
            for a in (1,2,4,7):
                assert dp.accepts(k,a)==(hit&a==a)
        print(i,union,den,round(union/den,5),sampled,flush=True)
        report['cases'].append(dict(case=i,counts=counts,union=union,sampled=sampled))
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'exact.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()
