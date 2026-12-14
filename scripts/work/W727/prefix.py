"""First impossible equal-length prefix at delay zero. Decision only."""
from collections import Counter
import itertools
import signal
from model import *
from controls import partitions, legal, tiny


def second(g,k,limit):
    # Independent class-wise search. A greedy clique in reverse label order
    # supplies the initial singleton classes. Never return classes.
    order=sorted(range(len(g)),key=lambda i:(pop(g[i]),i),reverse=True)
    seed=[]
    for x in order:
        if all(g[y]&BITS[x] for y in seed):
            seed.append(x)
    if len(seed)>k:
        verify(g,k,sum(BITS[x] for x in seed),b'')
        return 'no',0
    classes=[BITS[x] for x in seed]
    calls=0
    def branch(left):
        nonlocal calls
        if not left:
            assert len(classes)<=k and sum(classes)==(1<<len(g))-1
            for m in classes:
                assert all(not(g[x]&m) for x in vertices(m))
            return True
        if calls>=limit:
            raise OverflowError
        calls+=1
        best=None
        for v in left:
            possible=[i for i,c in enumerate(classes) if not g[v]&c]
            if not possible and len(classes)==k:
                return False
            if best is None or len(possible)<len(best):
                best,x=possible,v
        sub=left.copy()
        sub.remove(x)
        for i in best:
            classes[i]+=BITS[x]
            if branch(sub):
                return True
            classes[i]-=BITS[x]
        if len(classes)<k:
            classes.append(BITS[x])
            if branch(sub):
                return True
            classes.pop()
        return False
    try:
        ok=branch([x for x in order if x not in seed])
    except OverflowError:
        return 'unknown',calls
    return ('yes' if ok else 'no'),calls


def test():
    count=0
    keys=list(partitions(4))
    for tape in itertools.permutations(range(4)):
        v=list(tape)*6
        idx=Indexed(v)
        for x,y in itertools.permutations(range(4),2):
            words=[[x,y,x,y],[y,(y+1)%4,(y+2)%4,(y+3)%4]]
            last=0
            for h in range(1,5):
                g=graph(idx.event,0,-1,[w[:h] for w in words],4)
                m=min(max(key)+1 for key in keys if legal(g,key))
                assert m>=last
                last=m
                for k in range(1,5):
                    a,b=second(g,k,2000000)
                    assert (a=='yes')==(m<=k)
                    assert proof(g,k,clique(g))[0]==a
                    count+=1
    return dict(prefix_decisions=count,tiny=tiny())


def decision(g,alt,k,limit):
    assert g==alt
    q=clique(g)
    verdict,log=proof(g,k,q,limit)
    if verdict=='no':
        verify(alt,k,q,log)
    if verdict=='yes':
        check,nodes=second(alt,k,limit-len(log))
        if check=='unknown':
            verdict=check
        else:
            assert check==verdict
    else:
        nodes=0
    return dict(outcome=verdict,nodes=len(log)+nodes,
                cover_nodes=len(log) if verdict=='no' else 0,
                edges=sum(map(pop,g))//2,seed_size=pop(q))


def main():
    before=time.process_time()
    signal.setitimer(signal.ITIMER_PROF,1200)
    controls=test()
    baseline=json.loads((OUT/'primary.json').read_bytes())
    rows,copy=panels(),scalar.rows()
    counts=Counter()
    summaries=[]
    for case in baseline['rows']:
        n,pack,start=case['stop'],case['pack'],case['frame']
        idx=Indexed(proposals(n,pack,50000))
        tape=independent(n,pack,50000)
        prev=-1 if start==1 else 5
        detail={}
        for k in WIDTH:
            high=case['exact']['early'][str(k)]['horizon']
            tested={}
            for h in range(high,0,-1):
                g=graph(idx.event,0,prev,[w[start:start+h] for w in rows])
                alt=graph(lambda *a: sequential(tape,*a),0,prev,[w[start:start+h] for w in copy])
                answer=decision(g,alt,k,2000000-counts[g])
                counts[g]+=answer['nodes']
                tested[h]=answer
                if answer['outcome']!='no':
                    break
            assert tested[high]['outcome']=='no'
            detail[k]=tested
        print(n,pack,start,[(min(t),t[min(t)]['outcome'],sum(e['nodes'] for e in t.values())) for t in detail.values()],flush=True)
        summaries.append(dict(stop=n,pack=pack,start=start,detail=detail))
    save('prefix',dict(rows=summaries,controls=controls,cpu=time.process_time()-before,
                       graphs=len(counts),nodes=sum(counts.values()),max_nodes=max(counts.values())))


if __name__=='__main__':
    main()
