"""Re-pair without using shared-prefix filter. Reprove the remaining failures."""
import itertools
import random
from collections import Counter, defaultdict
from common import *
from assign import pop


def arcs(n,a,b):
    return sum(1<<((a+i)%n) for i in range((b-a)%n))


def two(n,r,s):
    a,b,p=r
    c,d,q=s
    fixed=(1<<b)|(1<<d)
    f=pop(fixed)
    x=arcs(n,a,b);y=arcs(n,c,d)
    free=((1<<n)-1)^fixed
    left=pop(x&~y&free);right=pop(y&~x&free)
    either=pop(x&y&free);neither=pop(free&~(x|y))
    u=pop(x&fixed);v=pop(y&fixed)
    for m in range(f,n+1):
        # t copies in intersection. Residuals i-t, j-t, m-f-i-j+t.
        i=p[m]-u;j=q[m]-v
        if max(0,i-left,j-right,i+j-m+f)<=min(either,i,j,neither+i+j-m+f):
            return True
    return False


def any_size(n,rows,ban,limit):
    """Uncompressed W719 negative-cycle oracle extended to arbitrary events."""
    required={b for a,b,q in rows}
    edges=[]
    for j in range(n):
        edges.extend(((j,j+1,int(j not in ban)),(j+1,j,-int(j in required))))
    for m in range(len(required),limit+1):
        eq=[(0,n,m),(n,0,-m)]
        for a,b,q in rows:
            d=q[m]-m*int(a>b)
            eq.extend(((a,b,d),(b,a,-d)))
        # Arithmetic of prefix equations with queue propagation.
        adj=[[] for _ in range(n+1)]
        for a,b,d in edges+eq:adj[a].append((b,d))
        curr=set(range(n+1))
        values=[0]*(n+1)
        for rep in range(n+1):
            nxt=set()
            for a in curr:
                for b,d in adj[a]:
                    z=values[a]+d
                    if z<values[b]:
                        values[b]=z;nxt.add(b)
            if not nxt:
                pool={j for j in range(n) if values[j]<values[j+1]}
                assert len(pool)==m and pool>=required and not pool&ban
                assert all(sum((a+t)%n in pool for t in range((b-a)%n))==q[m] for a,b,q in rows)
                return True
            curr=nxt
    return False


def tiny():
    rng=random.Random(742)
    ct=0
    for n in range(3,9):
        for rep in range(300):
            rows=[(rng.randrange(n),rng.randrange(n),[0]+[rng.randrange(m) for m in range(1,n+1)])
                  for _ in range(2)]
            endpoints={b for a,b,q in rows}
            expected=False
            for m in range(1,n+1):
                for sub in itertools.combinations(range(n),m):
                    if endpoints<=set(sub) and all(sum((j-a)%n<(b-a)%n for j in sub)==q[m]
                                                    for a,b,q in rows):expected=True
            assert two(n,*rows)==expected==any_size(n,rows,set(),n)
            ct+=1
    return ct


def refute(rows,A):
    parts=defaultdict(list)
    for x,a,b,q in rows:parts[x].append((a,b,q))
    fixed={b for x,a,b,q in rows}
    for rr in parts.values():
        for r,s in itertools.combinations(rr,2):
            if not two(82,r,s):return 'two'
    for k in ('independent','ceiling','all'):
        for rr in sorted(parts.values(),key=len,reverse=True):
            if len(rr)<3 and k=='independent':continue
            forbidden=fixed-{b for a,b,q in rr} if k=='all' else set()
            if not any_size(82,rr,forbidden,82 if k=='independent' else 83-A):return k
    raise AssertionError('missing contradiction')


def main():
    before=time.process_time()
    tiny_ct=tiny()
    primary=json.loads((OUT/'primary.json').read_text())
    wires,meta=inputs()
    assert primary['inputs']==meta
    out=[]
    for st,r in zip(settings(),primary['cells']):
        assert r['cell']==label(st)
        data,starts,_=source(st.lang)
        left,right=[packet(st,w[st.start:st.start+t],True) for w,t in zip(wires,(24,20))]
        tables=[]
        for p,local in zip([left,right],r['local']):
            code,bad,_=screen(p,data,starts,True,remaining=before+1500-time.process_time())
            assert digest(code+bad)==local['receipt']
            tables.append([p.events(data[i:i+len(p.k)]) for i,c in zip(starts,code) if c==3])
        L,R=tables
        owner=defaultdict(int);used=defaultdict(int)
        for j,ev in enumerate(R):
            for x,a,b,q in ev:
                owner[b,x]|=1<<j
                used[b]|=1<<j
        tests=Counter();passed=probes=0
        for seq in L:
            mask=(1<<len(R))-1
            for x,a,b,q in seq:
                probes+=1
                mask&=~(used[b]^owner[b,x])
                if not mask:break
            while mask:
                j=(mask&-mask).bit_length()-1
                mask&=mask-1
                passed+=1
                assert passed<=2000000
                tests[refute(seq+R[j],len(st.alpha))]+=1
        assert passed==r['tiers'][0]['outcomes'][1]
        assert r['tiers'][0]['outcomes'][2:]==[0,0,0]
        shared=r['shared']
        hist=[Counter(tuple(x for x,a,b,q in ev[:shared]) for ev in tab) for tab in tables]
        paired=sum(a*hist[1][k] for k,a in hist[0].items())
        assert paired==r['joins']
        out.append(dict(cell=label(st),cartesian=len(L)*len(R),index_probes=probes,
                        post_prefix=paired,passed_names=passed,rejections=tests))
        assert time.process_time()<before+1500
    assert len(out)==160
    save('audit.json',dict(tiny=tiny_ct,cells=out,cpu=time.process_time()-before))
    print(sum((Counter(r['rejections']) for r in out),Counter()),time.process_time()-before,flush=True)


if __name__=='__main__':main()
