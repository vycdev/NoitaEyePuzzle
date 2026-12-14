"""Brute-force reference, positives and independent check of skipped pairs."""
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
import subprocess
from controls import plants,encode
from core import packet,frame,save
from recheck import compile_local,feed


def direct(g,rows,prev,pairskip=False):
    ref = {}
    seen = set(g)
    for row in rows:
        t = 0
        for i,y in enumerate(row):
            if y not in seen:
                continue
            p = row[i-1] if i else prev
            if y==p:
                return False
            if pairskip and p in seen:
                assert len(seen)==2
                continue
            key = t,p if p in seen else None
            if ref.setdefault(key,y)!=y:
                return False
            t+=1
    return True


def pair_test(n,rows,prev):
    counts = []
    for skip in [False,True]:
        num=0
        for g in combinations(range(n),2):
            # Second check uses separated runs of each pair. A deletion
            # is forced, otherwise it contributes to the common tape.
            master = []
            for row in rows:
                last = prev
                digits=[]
                for x in row:
                    if x in g:
                        if x==last:
                            digits=None
                            break
                        if last not in g:
                            digits.append(x)
                        elif not skip:
                            digits.append(None)
                    last=x
                if digits is None:
                    good=False
                    break
                while len(master)<len(digits):
                    master.append(None)
                good=True
                for i,x in enumerate(digits):
                    if x is not None:
                        if master[i] not in (None,x):
                            good=False
                            break
                        master[i]=x
                if not good:
                    break
            assert good==direct(g,rows,prev,skip)
            num+=good
        counts.append(num)
    return counts


def query(n,rows,prev,limit=50_000_000):
    return f'{n} {len(rows)} {prev if prev is not None else -1} {limit}\n'+feed(rows)


def run(exe,tests):
    result = []
    lines=subprocess.check_output([exe],input=''.join(tests),text=True).splitlines()
    assert len(lines)==len(tests)
    for line in lines:
        limited,calls,prunes,mass,*cnt=map(int,line.split())
        result.append(dict(capped=bool(limited),nodes=calls,conflicts=prunes,
                           represented=str(mass),counts={j:v for j,v in enumerate(cnt) if v}))
    return result


def tiny(exe,rng):
    tests=[]
    truth=[]
    truth_count=0
    pair_count=0
    for _ in range(256):
        n = rng.randrange(2,12)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(16))]
              for _ in range(rng.randrange(1,10))]
        prev = rng.choice([None,rng.randrange(n)])
        tests.append(query(n,rows,prev))
        cnt=Counter()
        for k in range(n+1):
            for g in combinations(range(n),k):
                if direct(g,rows,prev):
                    cnt[k]+=1
        truth.append(dict(cnt))
        truth_count+=1<<n
        assert pair_test(n,rows,prev)[0]==cnt[2]
        pair_count+=n*(n-1)
    for ref,actual in zip(truth,run(exe,tests)):
        assert ref==actual['counts'] and not actual['capped']
    assert run(exe,[query(3,[[0],[1]],None,1)])[0]['capped']
    assert not direct((0,1),[[0],[1]],None)
    assert not direct((0,1,2),[[0,1],[0,2]],None)
    return dict(packets=len(tests),subsets=truth_count,pair_tests=pair_count)


def full(rng):
    stats=Counter()
    for b,state,c,offset,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows=encode(groups,b,state,offset,skip,sources,prev,Counter())
        for g in groups:
            assert direct(tuple(b[x] for x in g),rows,prev,skip and len(g)==2)
            stats[len(g)]+=1
    return stats


if __name__=='__main__':
    exe=compile_local('relax')
    t=perf_counter()
    rng=Random(704)
    result={'tiny':tiny(exe,rng),'planted':full(rng)}
    print(result,flush=True)
    for c in (1,3):
        rows,prev=frame(packet(),c)
        a=run(exe,[query(83,rows,prev)])[0]
        a['pairs_consume_skip']=pair_test(83,rows,prev)
        if not a['capped']:
            assert int(a['represented'])==1<<83
            assert a['pairs_consume_skip'][0]==a['counts'].get(2,0)
        result[c]=a
        print(c,a,flush=True)
    result['seconds']=perf_counter()-t
    save('relax.json',result)
