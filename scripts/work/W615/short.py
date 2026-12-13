"""Audit E by transposed masks. F indexes two shorter clauses."""
import itertools as it,json,time
from collections import Counter,defaultdict
import crib as c
from replay import controls,raw


def audit(rows,a,bs):
    old=json.loads((c.OUT/'cross.json').read_text())
    # Original B index -> oriented B index, maintaining letter order within reversed words.
    wordmap=[30,31,28,29,*range(22,28),*range(15,22),*range(11,15),
             *range(7,11),5,6,*range(5)]
    bank=defaultdict(int)
    valid=0
    lookup={}
    for h,(k,y) in enumerate(rows.items()):
        for j in range(len(y)-31):
            idx=h*144+j
            lookup[k,j]=1<<idx
            valid|=1<<idx
            for z,v in enumerate(y[j:j+32]):
                bank[z,v]|=1<<idx
    ix=[j for j,v in enumerate(bs[0]) if v in a]
    counts={}
    for mode,b,route in zip(c.MODES,bs,[list(range(32)),list(reversed(range(32))),wordmap]):
        equations=[(i,route[i],a.index(bs[0][i])) for i in ix if b[route[i]] in a]
        assert all(b[j]==bs[0][i] for i,j,z in equations)
        freq=[Counter(),Counter()]
        for h,(k,y) in enumerate(rows.items()):
            for p in range(len(y)-10):
                lo=h*144+max(0,p-31)
                hi=h*144+p+11
                all_ok=valid&~((1<<hi)-(1<<lo))
                main=lookup.get((k,p+11),0)
                if p==0 and h in (0,2,4,6):
                    v='W'+k[1]
                    main|=lookup[v,len(rows[v])-32]
                bits={i:bank[j,y[p+z]] for i,j,z in equations}
                scores=[all_ok]
                for mask in bits.values():
                    scores=[scores[0]&~mask]+[(r&~mask)|(l&mask) for l,r in zip(scores,scores[1:])]+[scores[-1]&mask]
                for f,active in enumerate([all_ok,main]):
                    for n,s in enumerate(scores):
                        if s&active: freq[f][str(n)]+=bin(s&active).count('1')
                    for j in old[['wide','primary'][f]]['example']:
                        active&=bits[j]
                    assert active==0
        assert freq==old[mode]['freq']
        counts[mode]=freq
    return counts


def blocks(rows,words):
    for gaps in it.product(range(2),repeat=len(words)-1):
        ids=[]
        p=0
        for w,g in zip(words,(*gaps,0)):
            ids.extend(range(p,p+len(w)))
            p+=len(w)+g
        for k,r in rows.items():
            for j in range(len(r)-p+1):
                z=tuple(r[j+x] for x in ids)
                # Independent extraction by literal word slices
                pos=j
                other=[]
                for w,g in zip(words,(*gaps,0)):
                    other.extend(r[pos:pos+len(w)])
                    pos+=len(w)+g
                assert z==tuple(other)
                yield (k,j,j+p,gaps),z


def disjoint(u,v):
    return u[0]!=v[0] or u[2]<=v[1] or v[2]<=u[1]


def solve(rows,full,m):
    left=('WHAT','IS','ABOVE') if full else ('WHAT','IS')
    right=('WHAT','IS','BELOW') if full else ('WHAT','IS')
    right=[right,tuple(w[::-1] for w in reversed(right)),right[::-1]][m]
    a=''.join(left)
    b=''.join(right)
    eq=[b.index(v) for v in 'WHATIS']
    l=list(blocks(rows,left))
    r=list(blocks(rows,right))
    by_key=defaultdict(list)
    by_value=defaultdict(set)
    for idx,(v,z) in enumerate(r):
        by_key[tuple(z[i] for i in eq)].append(idx)
        for i,j in enumerate(eq): by_value[i,z[j]].add(idx)
    weak=[]
    good=[]
    for u,x in l:
        idx=by_key.get(x[:6],[])
        assert set(idx)==set.intersection(*(by_value[i,v] for i,v in enumerate(x[:6])))
        for j in idx:
            v,y=r[j]
            if not disjoint(u,v): continue
            weak.append([u,v])
            ok=c.code(a+b)==c.code(x+y)
            assert ok==(c.conflict(a+b,x+y)[0]==len(a+b))
            if ok: good.append([u,v])
    return dict(left=len(l),right=len(r),weak=weak,strict=good)


def plants():
    for full in [True,False]:
        for m in range(3):
            for i in range(4):
                def join(w):
                    return list(w[0])+[99]*(i%2)+list(w[1])+([98]*(i//2)+list(w[2]) if full else [])
                l=['WHAT','IS','ABOVE'][:2+full]
                r=['WHAT','IS','BELOW'][:2+full]
                r=[r,[z[::-1] for z in reversed(r)],r[::-1]][m]
                x=join(l)
                y=[v if isinstance(v,str) else v+2 for v in join(r)]
                assert solve({'a':x,'b':y},full,m)['strict']
                y[y.index('H')]='?'
                assert not solve({'a':x,'b':y},full,m)['weak'], (x,y,m,solve({'a':x,'b':y},full,m))


if __name__=='__main__':
    start=time.monotonic()
    plants()
    rows,a,bs=controls(0,'E',raw())
    out=dict(check=audit(rows,a,bs))
    for full in [True,False]:
        for m,name in enumerate(c.MODES):
            d=out[str(full)+name]=solve(rows,full,m)
            print(full,name,d['left'],len(d['weak']),len(d['strict']),flush=True)
    out['seconds']=time.monotonic()-start
    (c.OUT/'short.json').write_text(json.dumps(out,indent=1)+'\n')
