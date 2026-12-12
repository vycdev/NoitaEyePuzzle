"""Independent signed endpoint proof. Use Boolean transitivity for large trees."""
from itertools import combinations,product
from time import monotonic
import json
from pysat.solvers import Cadical195
from screen import OUT,books,eyes,repeats
from signed import encoded
from verify import check_tree


def possible(t,links):
    # A and its reversed mate get adjacent indices. Equality of two sites
    # uses the same Boolean as equality of their mates.
    n=len(t)
    sites=sorted({x for i,j in links for x in (i,i+1,j,j+1)})
    with Cadical195() as sat:
        add=sat.add_clause
        add([1])
        eq=[[1 if i==j else -1 for i in range(2*n+2)] for j in range(2*n+2)]
        top=1
        for i in sites:
            for j in sites:
                if i>j:
                    continue
                for bit in (0,1):
                    if i==j and not bit:
                        continue
                    top+=1
                    for a,b in [(2*i,2*j+bit),(2*i+1,2*j+1-bit)]:
                        eq[a][b]=eq[b][a]=top
        # Unlinked sites can be kept fresh, so have no identifications.
        for i,j,k in combinations([2*v+b for v in sites for b in (0,1)],3):
            if i%2:
                continue  # simultaneous mate flip gives an included triple
            a,b,c=eq[i][j],eq[j][k],eq[i][k]
            add([-a,-b,c])
            add([-a,b,-c])
            add([a,-b,-c])
        for i,j in links:
            assert t[i]==t[j]
            top+=1
            add([top,eq[2*i][2*j]])
            add([top,eq[2*i+2][2*j+2]])
            add([-top,eq[2*i][2*j+3]])
            add([-top,eq[2*i+2][2*j+1]])
        followers={(a,b) for a,b in zip(t,t[1:]) if b!=t[0] and
                   all(x==a or y!=b for x,y in zip(t,t[1:]))}
        for i,j in combinations(range(n),2):
            a,b=t[i],t[j]
            if a!=b and (a,b) not in followers and (b,a) not in followers:
                add([-eq[2*i][2*j],-eq[2*i+2][2*j+2]])
                add([-eq[2*i][2*j+3],-eq[2*i+2][2*j+1]])
        return sat.solve()


if __name__=='__main__':
    start=monotonic()
    report={'panels':[]}
    data=json.loads((OUT/'signed.json').read_text())
    for i,(t,links) in enumerate(zip(eyes(),data['signed'])):
        subset=links or list(repeats(t))
        sat=possible(t,subset)
        assert sat==(links is None)
        leaves=None
        if links and len(links)<=25:
            ok,leaves,_=check_tree('S',t,links)
            assert ok
        report['panels'].append([sat,len(subset),leaves])
        print(i,report['panels'][-1],flush=True)
    # Test all partitions of length five against direct orientation trees.
    from structure import partitions
    for t in partitions(5):
        links=list(repeats(t))
        assert possible(t,links)==(not check_tree('S',t,links)[0])
    for book in books().values():
        for i,r in enumerate(book[:12]):
            w=3+i%4
            t=encoded(''.join(r)[:w+96],w,(i//4)%2)
            assert possible(t,list(repeats(t)))
    report.update(seconds=monotonic()-start,tiny=52,natural=24)
    (OUT/'signed_replay.json').write_text(json.dumps(report)+'\n')
