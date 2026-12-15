"""Disjoint support of the local rejections and the residual clock problem."""
from time import process_time,monotonic
from itertools import combinations
from collections import Counter
import model as M
from model import D,I,IDS
from practice import plant
from decision import decide,process


def minimal_bad(c,obs):
    # All minimal failing subsets, not necessarily of minimum size.
    fails=[]
    for n in range(1,len(obs)+1):
        for subset in combinations(obs,n):
            ps=frozenset(p for p,y in subset)
            if any(row<=ps for row in fails):
                continue
            if not any(all(c.D[r][y]>=0 for p,y in subset) for r in range(c.A)):
                fails.append(ps)
    return fails


def hitting(sets):
    if not sets:
        return 0
    e=min(sets,key=len)
    return 1+min(hitting([f for f in sets if x not in f]) for x in e)


def independent(hyperedges):
    # Sweep actual columns. Each mask on the current column must
    # jointly cover that column's conflicts with the preceding mask.
    dp={0:0}
    last=None
    for i,cl in sorted(hyperedges.items()):
        ps=sorted(set.union(*map(set,cl)))
        masks=[sum(1<<p for p in s) for s in cl]
        if last!=i-1:
            dp={0:min(dp.values())}
        new={}
        for n in range(len(ps)+1):
            for subset in combinations(ps,n):
                b=sum(1<<p for p in subset)
                valid=[cost for a,cost in dp.items() if all((a|b)&m for m in masks)]
                if valid:
                    new[b]=min(valid)+n
        # A change in the preceding column can also be optimal in
        # the current one. Retaining current choices in ps is sufficient:
        # any other change can be postponed to the following column.
        dp=new
        last=i
    return min(dp.values())


def reduce(c,w):
    f=c.frame
    events={}
    for p,msg in enumerate(w):
        for i in range(4,len(msg)):
            g=msg[i-1]
            y=c.B.index(msg[i])-int(c.B.index(g)<c.B.index(msg[i]))
            events.setdefault((g,i),[]).append((p,y))
    bad,blocked,columns=[],set(),{}
    for (g,i),ps in events.items():
        if any(all(c.D[r][y]>=0 for p,y in ps) for r in range(30)):
            continue
        fail=minimal_bad(c,ps)
        assert fail
        bad.extend([[i,g,sorted(row)] for row in fail])
        columns.setdefault(i,[]).extend(fail)
        for p,y in ps:
            blocked.update([(p,i-1),(p,i)])
    a=hitting([{(p,j) for p in ps for j in (i-1,i)} for i,g,ps in bad])
    b=hitting([set(ps) for i,g,ps in bad])
    assert a==independent(columns)
    assert b==next(n for n in range(10) if any(all(set(q)&set(ps) for i,g,ps in bad)
                         for q in combinations(range(9),n)))
    data={}
    for (g,i),ps in events.items():
        for p,y in ps:
            if (p,i) not in blocked and (p,i-1) not in blocked:
                e=(g,83+i)
                data[e]=data.get(e,(1<<30)-1)&D.bits(r for r in range(30) if c.D[r][y]>=0)
    # Independent omitted positions from actual glyphs. Compile
    # forward domains without looking at the inverse sets above.
    lookup=[{r for r,row in enumerate(c.Q[:30]) if y in {row[x] for x in c.C}} for y in range(82)]
    full={}
    for p,msg in enumerate(w):
        for i in range(4,len(msg)):
            g=msg[i-1]
            deck=[x for x in c.B if x!=g]
            full.setdefault((g,i),[]).append((p,lookup[deck.index(msg[i])]))
    forbidden=set()
    for (g,i),obs in full.items():
        if not set.intersection(*(s for p,s in obs)):
            for p,s in obs:
                for j in (i-1,i,i+1):
                    forbidden.add((p,j))
    reverse={}
    num=0
    for (g,i),obs in reversed(list(full.items())):
        for p,s in obs:
            if (p,i) not in forbidden:
                reverse.setdefault((g,83+i),set(range(30))).intersection_update(s)
                num+=1
    assert data=={e:D.bits(s) for e,s in reverse.items()} and all(data.values())
    stats=dict(local=a,panels=b,cores=sorted(bad),positions=len(blocked),retained=num,edges=len(data))
    return stats,data,reverse,forbidden


def verify(c,w,sol,skip):
    for p,msg in enumerate(w):
        for i in range(4,len(msg)):
            if (p,i) in skip:
                continue
            g=msg[i-1]
            row=(sol[g]-sol[83+i])%30
            deck=list(c.B)
            deck.remove(g)
            assert msg[i] in {deck[c.Q[row][x]] for x in c.C}


def controls():
    out=[]
    for cid in IDS:
        c,w,js,r,H,k=plant(cid,'free','changes')
        sol=dict(enumerate(H))
        sol.update({83+i:-k[i-c.frame]%30 for i in range(4,max(map(len,w)))})
        rnd=M.rng('change',cid)
        for n in (0,1,2,6,20):
            v=[x[:] for x in w]
            changed=set()
            for p,i in rnd.sample([(p,i) for p,row in enumerate(w) for i in range(4,len(row))],n):
                v[p][i]=rnd.choice(sorted(set(range(83))-set(v[p][i-1:i+2])))
                changed.add((p,i))
            stats,data,rev,skip=reduce(c,v)
            assert stats['local']<=n and stats['panels']<=len({p for p,i in changed})
            verify(c,v,sol,skip|changed|{(p,i+1) for p,i in changed})
            out.append((cid,n,stats['local'],stats['panels']))
    # Adjacent obstructions, two constraints in a column and an isolated one.
    for i in range(200):
        rnd=M.rng('columns',i)
        cl={j:[set(rnd.sample(range(4),rnd.randrange(1,5))) for _ in range(2)] for j in (4,5,6,9)}
        assert independent(cl)==hitting([{(p,x) for p in ps for x in (j-1,j)}
                                         for j,groups in cl.items() for ps in groups])
    return out


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={'practice':controls(),'packets':{}}
    print('controls',len(report['practice']),flush=True)
    wires=M.prepare(True)
    with process() as proc:
        for name,packet,decks in M.packets(wires):
            target=name=='eyes'
            if target or name=='R0':
                begin=process_time()
                a=b=0
            rows=[]
            for cid in IDS[::2]:
                c=I.cell(cid,decks)
                stats,edges,rev,skip=reduce(c,packet)
                other=I.cell(cid+1,decks)
                assert (c.B,c.Q,c.C)==(other.B,other.Q,other.C)
                assert (stats,edges,rev,skip)==reduce(other,packet)
                limit=60 if target else 2
                status,sol=decide(proc,30,edges,rev,(limit,limit))
                if sol is not None:
                    verify(c,packet,sol,skip)
                rows.append(dict(cid=cid,**stats,**status))
                a+=status['a']
                b+=status['b']
                if target:
                    print(rows[-1],flush=True)
            print(name,Counter(r['F'] for r in rows),a,b,flush=True)
            report['packets'][name]=rows
            report['eyes' if target else 'nulls']=dict(search=a,replay=b,common=process_time()-begin)
            report.update(wall=monotonic()-w,python=process_time()-t)
            M.save('robust',report)
