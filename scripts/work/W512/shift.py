"""Simultaneous phase tests by symbolic modular potentials, all local gaps."""
from collections import Counter
from itertools import product
from time import perf_counter
from functools import lru_cache
import json
from price import OUT, atlas, offsets, shape
from gaps import graph, verify, wheel, omissions

R=range(17)
ALL=(1<<289)-1
BASE=1<<16
BIAS=32768*sum(BASE**i for i in R)


@lru_cache(maxsize=60000)
def zero(z):
    # z represents f(p)+g(q) in disjoint 16-bit lanes. Subtract the
    # per-lane bias after unpacking signed values.
    f,g=z
    a,b=f+BIAS,g+BIAS
    match=[0]*83
    for q in R:
        match[(32768-(b&65535))%83] |= 1<<q
        b>>=16
    mask=0
    for p in R:
        mask |= match[((a&65535)-32768)%83]<<(p*17)
        a>>=16
    return mask


def fusion(s,pairs,packed):
    # Each chain is gauged by one vertex. A potential is the signed
    # sum down a simple path of at most 33 edges, so no lane overflows.
    k=max(s)+1
    groups=[{u:(0,0)} for u in range(2*k)]
    ok=ALL
    for i,j in pairs:
        u,v=s[i],k+s[j]
        a,b=groups[u],groups[v]
        f=a[u][0]-packed[i]-b[v][0]
        g=a[u][1]+packed[j]-b[v][1]
        if a is b:
            ok &= zero((f,g))
        else:
            moved={t:(h+f,z+g) for t,(h,z) in b.items()}
            for t,(h,z) in moved.items():
                for w,(x,y) in a.items():
                    if t//k==w//k:
                        ok &= ~zero((h-x,z-y))
                        if not ok:
                            return 0
                groups[t]=a
            a.update(moved)
        if not ok:
            break
    return ok


def full(s,a,b,orig,stats):
    w,k=len(s),max(s)+1
    wheels=offsets(w)
    packed=[sum(wheels[p][i]*BASE**p for p in R) for i in range(w)]
    physical=[list(wheel(p,w,83)) for p in R]
    answers=[[],[]]
    for internal in range(2):
        for p,q in product(R,repeat=2):
            answers[internal].append([0] if orig[(p-a)%17][(q-b)%17]<=2 else None)
    todo=sum(1<<z for z,r in enumerate(answers[0]) if r is None)
    interior=todo
    hits=[0]*289
    ihits=[0]*289
    for d in range(w):
        for i in range(w-d):
            for u,v in ([(i,i+d),(i+d,i)] if d else [(i,i)]):
                pairs=omissions(w,u,v)
                inside=0<u<w-1 and 0<v<w-1
                possible=fusion(s,pairs,packed)
                stats['alignments']+=1
                # Tabulate exact local consistency regardless of prior success.
                if (b-a)%17:
                    for p in R:
                        z=p*17+(p+b-a)%17
                        if possible>>z&1:
                            hits[z]+=1
                            ihits[z]+=int(inside)
                candidates=possible&(interior if inside else todo)
                while candidates:
                    bit=candidates&-candidates
                    candidates^=bit
                    z=bit.bit_length()-1
                    p,q=divmod(z,17)
                    edges=[(s[l],s[r]+k,wheels[q][r]-wheels[p][l]) for l,r in pairs]
                    sol=graph(edges,k,83,stats)
                    if sol is None:
                        # Keep searching if a locally consistent outcome
                        # cannot be packed.
                        assert not stats['cycle'] and not stats['duplicate']
                        continue
                    verify(s,k,physical[p],physical[q],sol,pairs)
                    if todo&bit:
                        answers[0][z]=[d,u,v]
                        todo^=bit
                    if inside:
                        answers[1][z]=[d,u,v]
                        interior^=bit
    return answers,[sum(hits),sum(ihits)]


def summarize(rows,table):
    common=[max(table[row['id']][h][h] for row in rows) for h in R]
    result=dict(common=common)
    for group in [('E1','W1','E2'),('E3','E4','W4','E5')]:
        local=[]
        for r in rows:
            m,n=r['bodies']
            if m in group:
                a,b=r['starts']
                local.append((group.index(m),group.index(n),a-b,table[r['id']]))
        any_teeth,distinct=Counter(),Counter()
        for h in product(R,repeat=len(group)):
            cost=max(t[h[i]][h[j]] for i,j,d,t in local)
            any_teeth[cost]+=1
            if all((h[i]-h[j]+d)%17 for i,j,d,t in local):
                distinct[cost]+=1
        result[','.join(group)]=[dict(sorted(c.items())) for c in (any_teeth,distinct)]
    return result


def main():
    start=perf_counter()
    fixed=json.loads((OUT/'prices.json').read_text())
    resets=json.loads((OUT/'resets.json').read_text())['pairs']
    legs=iter(atlas())
    stats=Counter()
    report={}
    tables=[{},{}]
    for row in fixed:
        pid,m,a,x=next(legs)
        _,n,b,y=next(legs)
        assert row['id']==pid
        answers,hits=full(shape(x),a,b,resets[pid]['origin_costs'],stats)
        report[pid]=dict(answers=answers,diagonal_counts=hits)
        for t,ans in zip(tables,answers):
            t[pid]=[[ans[(a+i)%17*17+(b+j)%17][0] if ans[(a+i)%17*17+(b+j)%17] else 99
                     for j in R] for i in R]
        print(pid,hits,[min(t[pid][i][i] for i in R) for t in tables],perf_counter()-start,flush=True)
    report['profiles']=[summarize(fixed,t) for t in tables]
    report['stats']=stats
    report['seconds']=perf_counter()-start
    print(report['profiles'],stats,report['seconds'])
    (OUT/'shift.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
