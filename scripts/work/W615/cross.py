"""Cross-pivot equalities in isolation."""
import itertools as it,json,time
from collections import Counter
import crib as c
from replay import controls,raw
from seam import Table
from check import possible


def routes():
    chunks=[]
    for w in c.B:
        n=sum(map(len,chunks))
        chunks.append(list(range(n,n+len(w))))
    return [list(range(32)),list(range(31,-1,-1)),sum(chunks[::-1],[])]


def witness(freq,indices):
    # Every mask marks passed equations, including any inactive prediction.
    live=set(freq)
    best=[]
    for n in range(1,len(indices)+1):
        for subset in it.combinations(indices,n):
            mask=sum(1<<j for j in subset)
            if not any(w&mask==mask for w in live):
                best.append(subset)
        if best: break
    return best


def scan(rows,a,bs):
    out={}
    ix=[i for i,v in enumerate(bs[0]) if v in a]
    left=[(k,i,y[i:i+11]) for k,y in rows.items() for i in range(len(y)-10)]
    right=[(k,i,y[i:i+32]) for k,y in rows.items() for i in range(len(y)-31)]
    masks=[Counter(),Counter()]
    for m,b,p in zip(c.MODES,bs,routes()):
        eq=[(a.index(z),j,1<<p[j]) for j,z in enumerate(b) if z in a]
        off=sum(1<<j for j in ix)-sum(bit for _,_,bit in eq)
        assert off in (0,1<<10)
        plant=c.code(a+b)
        for i,j,bit in eq:
            assert plant[i]==plant[11+j]
            z=plant[:]
            z[11+j]=-1
            assert sum(z[x]!=z[11+y] for x,y,_ in eq)==1
        stats=[Counter(),Counter()]
        ties=[[],[]]
        # independent route: bitset of B starts where each projected rank agrees
        index={}
        for h,(_,_,y) in enumerate(right):
            for i,j,bit in eq:
                index[j,y[j]]=index.get((j,y[j]),0)|(1<<h)
        for u,i,x in left:
            passed=[index.get((j,x[h]),0) for h,j,bit in eq]
            perfect=(1<<len(right))-1
            for z in passed: perfect&=z
            assert not perfect or all(u==v and max(i,j)<min(i+11,j+32)
                for r,(v,j,y) in enumerate(right) if (perfect>>r)&1)
            for r,(v,j,y) in enumerate(right):
                if u==v and max(i,j)<min(i+11,j+32): continue
                primary=(u==v and i+11==j) or (i==0 and u[0]=='E' and v=='W'+u[1] and j+32==len(rows[v]))
                mask=off
                n=0
                for h,k,bit in eq:
                    if x[h]==y[k]:
                        mask|=bit
                        n+=1
                for f in range(1+primary):
                    if not stats[f] or n>max(stats[f]): ties[f]=[]
                    stats[f][n]+=1
                    masks[f][mask]+=1
                    if n==max(stats[f]): ties[f].append([u,i,v,j])
        out[m]=dict(freq=stats,ties=ties)
        print(m,stats,flush=True)
    for f,name in enumerate(['wide','primary']):
        best=witness(masks[f],ix)
        out[name]=dict(count=len(best),example=best[0])
        # Check the minimality and first certificate without integer mask containment.
        sets=[{j for j in ix if w>>j&1} for w in masks[f]]
        assert all(not set(best[0])<=s for s in sets)
        assert all(any(set(z)<=s for s in sets) for z in it.combinations(ix,len(best[0])-1))
        print(name,out[name],flush=True)
    return out


def gapped(rows,a,bs):
    out={}
    for m,b in zip(c.MODES,bs):
        t=''.join(v if a.index(v)==j else '?' for j,v in enumerate(a))+b
        letters=sorted(set(a)&set(b),key=lambda v:(-t.count(v),v))
        allpairs=out[m]={}
        for u,v in it.permutations(rows,2):
            y=rows[u]+rows[v]
            table=Table(t,y)
            s=letters[:]
            if table.solve(s):
                assert possible(t,y,s)
                s=[]
            else:
                for z in reversed(letters):
                    sub=[k for k in s if k!=z]
                    if not table.solve(sub): s=sub
                assert not possible(t,y,s)
            allpairs[u+v]=''.join(s)
        print(m,Counter(allpairs.values()),flush=True)
    return out


if __name__=='__main__':
    start=time.monotonic()
    rows,a,bs=controls(0,'E',raw())
    out=scan(rows,a,bs)
    out['gaps']=gapped(rows,a,bs)
    out['seconds']=time.monotonic()-start
    (c.OUT/'cross.json').write_text(json.dumps(out,indent=1)+'\n')
