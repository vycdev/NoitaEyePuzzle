"""One-tick exact guessing law and designed probes."""
from windows import *
from collections import Counter
from itertools import combinations
from functools import reduce
from operator import and_


def single(weights):
    n=len(weights)
    correct=0
    lengths=Counter()
    for t in range(1,42):
        forward=[Counter() for _ in range(82)]
        backward=[Counter() for _ in range(82)]
        for pair in KEYS:
            labels=audit.chart(*pair,t%41)
            for x in range(n):
                y=running.mix([0]*(t-1)+[x],pair)[-1]
                forward[y][x]+=weights[x]
            for z,x in enumerate(labels):
                if x<n:backward[z][x]+=weights[x]
        assert forward==backward
        for c in forward:
            correct+=max(c.values(),default=0)
            lengths[len(c)]+=1
    return dict(correct=correct,total=41*64*sum(weights),prior=max(weights)/sum(weights),
                accuracy=correct/(41*64*sum(weights)),width=dict(lengths))


def probe(n,d):
    same=[]
    for t in range(1,7):
        row=[]
        for x in range(n):
            col=[audit.chart(*pair,t%41).index(x) for pair in KEYS]
            row.append(sum(1<<j for j,(a,b) in enumerate(combinations(col,2)) if a==b))
        same.append(row)
    attempts=[]
    for size in range(d,7):
        nodes=0
        def search(word,counts):
            nonlocal nodes
            t=len(word)
            if t==size:return word
            for x,s in enumerate(same[t]):
                nodes+=1
                if nodes>10000000:raise TimeoutError
                nxt=[counts[0]]+[counts[i]|(counts[i-1]&s) for i in range(1,len(counts))]
                if nxt[-1]:continue
                answer=search(word+[x],nxt)
                if answer:return answer
        try:
            word=search([],[(1<<2016)-1]+[0]*(size-d+1))
        except TimeoutError:
            return dict(n=n,d=d,cap=size,nodes=nodes,attempts=attempts)
        attempts.append(nodes)
        if word:
            values=[running.mix(word,k) for k in KEYS]
            assert min(sum(x!=y for x,y in zip(a,b)) for a,b in combinations(values,2))>=d
            break
    if not word:return dict(n=n,d=d,attempts=attempts)
    # Check every one-position-shorter solution must fail by testing all
    # surviving subwords after deleting d-1 positions. Reverse tick order.
    need=size-d
    total=0
    def verify(cols):
        nonlocal total
        t=size-2-len(cols)
        if t<0:return False
        for s in reversed(same[t]):
            total+=1
            if total>10000000:raise TimeoutError
            if any(reduce(and_,part,s) for part in combinations(cols,need-1)):continue
            if t==0 or verify(cols+[s]):return True
        return False
    try:
        if need>0:assert not verify([])
        complete=True
    except TimeoutError:complete=False
    return dict(n=n,d=d,word=word,attempts=attempts,verified=complete,verify_nodes=total)


if __name__=='__main__':
    start=time.process_time()
    books=sources()[0]
    rows={str(n):single([1]*n) for n in (26,29,82)}
    for lang,n in running.PALETTES.items():
        cnt=Counter(x for i in range(1,17) for x in books[lang][i])
        rows[lang]=single([cnt[i] for i in range(n)])
    print([(k,v['prior'],v['accuracy']) for k,v in rows.items()],flush=True)
    tests=[]
    for n in (26,29,82):
        for d in (1,3):
            result=probe(n,d)
            print(result,flush=True)
            tests.append(result)
    write(OUT/'leakage.json',dict(cpu=time.process_time()-start,rows=rows,tests=tests))
