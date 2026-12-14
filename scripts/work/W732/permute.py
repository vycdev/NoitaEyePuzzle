"""One pool membership per rank but permit completely fresh panel orderings."""
from common import *
import sys
import controls
import eyes
from random import Random


def view(packet,n=N):
    return [list(z) for z in zip(*(clocks([line],n) for line in packet))]


def direct(ts,first,p,g,a,mode,books=None):
    n=len(ts)
    draws=[[{first*pow(g,t,p)%p for t in row} for row in rank] for rank in ts]
    def vals(row,m,f):
        return {ordinal(s,m,f,p) for s in row}
    q=sum(any(len(vals(row,2,1))>1 and len(vals(row,3,1))>1 for row in rank) for rank in draws)
    eligible=set()
    pairs=set()
    for m in range(2,n-a+2):
        tags=[[vals(row,m,mode) for row in rank] for rank in draws]
        live={r for r,z in enumerate(tags) if all(len(x)<=1 for x in z)}
        eligible.update(live)
        ok={(i,j) for i in live for j in live-{i} if all(not x&y for x,y in zip(tags[i],tags[j]))}
        while True:
            bad=[i for i in live if sum((i,j) in ok for j in live)<m-1]
            if not bad:
                break
            live.remove(min(bad))
        pairs.update((i,j) for i,j in ok if i in live and j in live)
    group=set(range(n))
    while group:
        scores={i:sum((i,j) in pairs for j in group) for i in group}
        pick=min(group,key=lambda i:(-scores[i],i))
        if not scores[pick]:
            break
        group.remove(pick)
    stage=next(i for i,reject in enumerate([q>=a,len(eligible)<=n-a,
              len({i for i,j in pairs})<=n-a,len(group)>a,True]) if reject)
    if books is not None:
        # Explicit independent orders per panel rather than pair constraints.
        def allowed(pool):
            if len(pool)==1:
                return True
            return all(any(all(vals(draws[y][j],len(pool),mode)<={k} for k,y in enumerate(order))
                       for order in itertools.permutations(pool)) for j in range(len(ts[0])))
        usable={pool:allowed(pool) for book in books for pool in book}
        feasible=sum(all(usable[row] for row in book) for book in books)
        assert not feasible or stage==4
        return q,stage,feasible
    return q,stage


def checks():
    start=time.monotonic()
    rng=Random(732)
    stats=Counter()
    for p,g in [(5,2),(7,3),(11,2),(17,3),(67,2)]:
        n=5
        widths=(2,3,4)
        traces={str(i):view([[rng.randrange(n) for _ in range(i+1)] for k in range(i%3+2)],n)
                for i in range(15)}
        z=scan(traces,'forward',p,g,1,widths=widths,reorder=True)
        assert z['traces']==scan(traces,'reverse',p,g,2,widths=widths,reorder=True)['traces']
        for k,ts in traces.items():
            hist=Counter()
            for a in widths:
                books=sorted({tuple(sorted(tuple(sorted(group)) for group in book))
                              for book in controls.ordered_books(n,a)})
                for mode in (0,1):
                    stages=Counter()
                    for first in range(1,p):
                        q,stage,f=direct(ts,first,p,g,a,mode,books)
                        stages[stage]+=1
                        stats['cases']+=1
                        stats['feasible']+=bool(f)
                        stats['partitions']+=len(books)
                        if mode==0 and a==widths[0]:
                            hist[q]+=1
                    assert z['traces'][k]['stages']['FR'[mode]+str(a)]==[stages[i] for i in range(5)]
            assert z['traces'][k]['histogram']==[hist[i] for i in range(n+1)]
    for letters,text in controls.books():
        a=len(letters)
        for b,rule in RULES:
            for mode in (0,1):
                first=pow(G,rng.randrange(P-1),P)
                stream=tape(first,max(LENS))
                ranks=list(range(N))
                rng.shuffle(ranks)
                pools={c:[ranks.pop()] for c in letters}
                for r in ranks:
                    pools[rng.choice(letters[:-1])].append(r)
                packet=[]
                wires=[]
                base=w.decks()[b]
                begin=w.start_of(*rule)
                for i,n in enumerate(LENS):
                    for z in pools.values():
                        rng.shuffle(z)
                    off=rng.randrange(len(text)-n)
                    vals=[pools[c][ordinal(stream[t],len(pools[c]),mode)]
                          for t,c in enumerate(text[off:off+n+1-begin])]
                    packet.append(vals)
                    enc,arg=(w.enc_sd,begin) if rule[0]=='SD' else (w.enc_machine,rule[1])
                    wires.append(enc(base,vals,arg,[base[74+i],66,5][:begin]))
                replay(base,rule,packet,wires)
                ts=view(packet)
                assert direct(ts,first,P,G,a,mode)[-1]==4
                for d,sign in [('forward',1),('reverse',-1)]:
                    result=scan({'plant':ts},d,first=first,limit=1,reorder=True)
                    assert result['traces']['plant']['stages']['FR'[mode]+str(a)][4]==1
                    anchor=first*pow(G,-130*sign,P)%P
                    result=scan({'plant':ts},d,first=anchor,limit=263,reorder=True)
                    h=Counter()
                    for s in tape(anchor,263,P,pow(G,sign,P)):
                        v=tape(s,max(LENS))
                        def forced(row):
                            if len(row)<2:
                                return False
                            h=[v[t] for t in row]
                            return 2*min(h)<P<2*max(h) and (4*min(h)<P or 4*max(h)>3*P)
                        q=sum(any(map(forced,rank)) for rank in ts)
                        h[q]+=1
                    assert result['traces']['plant']['histogram']==[h[i] for i in range(N+1)]
                    stats['scalar_windows']+=263
                stats['plants']+=1
    save('permute_controls.json',dict(stats=stats,wall=time.monotonic()-start))
    print(stats)


def main():
    mode=sys.argv[1]
    if mode=='controls':
        checks()
    elif mode=='compare':
        a,b=[json.loads((OUT/('permute_'+k+'.json')).read_text()) for k in ('forward','reverse')]
        assert a['traces']==b['traces'] and a['covered']==b['covered']==P-1
        for k,r in a['traces'].items():
            print(k,r['minimum'],r['stages']['F37'],r['stages']['R37'])
    else:
        assert json.loads((OUT/'permute_controls.json').read_text())['stats']['plants']==48
        info,_,packets=eyes.inputs()
        assert info==json.loads((OUT/'named.json').read_text())['inputs']
        z=scan({k:view(packet) for k,packet in packets.items()},mode,reorder=True)
        save('permute_'+mode+'.json',z)
        print(mode,z['cpu'],z['wall'])


if __name__=='__main__':
    main()
