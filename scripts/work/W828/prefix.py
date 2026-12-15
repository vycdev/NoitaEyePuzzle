"""Price each shared history directly, allowing an independent chart per prefix."""
import itertools as it
import time
from functools import lru_cache
from collections import Counter, defaultdict
import subprocess
import history
import model as m
import practice

INF=10000


def front(rows,n,k,capacity):
    branches=0
    @lru_cache(None)
    def visit(group,p):
        nonlocal branches
        branches+=n
        assert branches<=m.LIMIT
        min_letters=min_length=INF
        first_dead=0
        for b in range(n):
            sep=bytes([b])
            parts=defaultdict(list)
            maxlen=0
            union=set()
            earliest=INF
            spans=[]
            for i in group:
                word,_,tail=rows[i][p:].partition(sep)
                if not word:
                    earliest=p+1
                    break
                spans.append(word)
                union.update(word)
                maxlen=max(maxlen,len(word))
                if tail:
                    parts[word].append(i)
            else:
                cost=len(union) if maxlen<=k else INF
                width=maxlen if len(union)<=capacity else INF
                if maxlen>k:
                    earliest=p+k+1
                if len(union)>capacity:
                    seen=set()
                    for r,vals in enumerate(it.zip_longest(*spans)):
                        seen.update(x for x in vals if x is not None)
                        if len(seen)>capacity:
                            earliest=min(earliest,p+r+1)
                            break
                for word,child in parts.items():
                    a,l,h=visit(tuple(child),p+len(word)+1)
                    cost=max(cost,a)
                    width=max(width,l)
                    earliest=min(earliest,h)
                min_letters=min(min_letters,cost)
                min_length=min(min_length,width)
            first_dead=max(first_dead,earliest)
        return min_letters,min_length,first_dead
    result=visit(tuple(range(len(rows))),0)
    return [(-1 if x==INF else x) for x in result]+[branches]


def whole(rows, deadline):
    # A direct replay with a global chart where the lower-bound DP passes.
    # Split the prefix group with fewest remaining candidates next.
    count=0
    @lru_cache(None)
    def options(group,p):
        all_edges=[]
        for b in range(82):
            parts=defaultdict(list)
            values=set()
            for i in group:
                word,_,tail=rows[i][p:].partition(bytes([b]))
                if not 1<=len(word)<=32:
                    break
                values.update((x-b)%82 for x in word)
                if tail:
                    parts[word].append(i)
            else:
                all_edges.append((values,[(tuple(child),p+len(word)+1)
                                           for word,child in parts.items()]))
        return all_edges

    def go(live,letters):
        nonlocal count
        if not live:
            return True
        if time.process_time()>deadline:
            raise m.Cap
        choices=[]
        for group,p in live:
            viable=[(q,kids) for q,kids in options(group,p) if len(q|letters)<=36]
            if not viable:
                return False
            choices.append(viable)
        j=min(range(len(live)),key=lambda i:len(choices[i]))
        for q,kids in choices[j]:
            if count>=m.LIMIT:
                raise m.Cap
            count+=1
            if go(live[:j]+live[j+1:]+kids,letters|q):
                return True
        return False

    try:
        ok=go([(tuple(range(len(rows))),0)],set())
    except m.Cap:
        ok=None
    return ok,count


def run(jobs):
    t0=time.process_time()
    input_text="".join(history.rows_to_text(n,k,c,rows) for n,k,c,rows in jobs)
    other=subprocess.check_output([m.BULK/"prefix"],text=True,input=input_text)
    assert len(other.splitlines())==len(jobs)
    result=[]
    for args,line in zip(jobs,other.splitlines()):
        n,k,c,rows=args
        if time.process_time()>t0+95:
            break
        *values,cpu=line.split()
        record=list(map(int,values))
        a=front(rows,n,k,c)
        assert a[:3]==record[:3],(args,a,record)
        assert (a[2]==-1)==(0<a[0]<=c)==(0<a[1]<=k)
        result.append(a+record[3:])
    return result,[time.process_time()-t0,float(cpu)]


def main():
    jobs=[]
    for n in (2,3):
        for cap in range(1,n):
            for row in it.product(map(bytes,it.product(range(n),repeat=3)),repeat=2):
                jobs.append((n,2,cap,row))
    tiny=len(jobs)
    for frame,texts,code,digits,factor,lang in practice.sample_packets():
        rows=[m.encode(t,code,digits,factor) for t in texts]
        jobs.append((82,32,len(code)-1,rows))
    res,times=run(jobs)
    assert len(res)==len(jobs) and all(t[2]==-1 for t in res[tiny:])
    c=dict(tiny=tiny,small_pass=sum(t[2]==-1 for t in res[:tiny]),prose=len(res)-tiny,cpu=times)
    print(c,flush=True)
    pk=m.inputs()[1]
    result,times=run([(82,32,36,rows) for _,rows in pk.values()])
    out=dict(zip(pk,result))
    t=time.process_time()
    checks={key:whole(pk[key][1],t+98-times[0]) for key,v in out.items() if v[2]==-1}
    print(len(out),times,Counter(v[0] for v in result),Counter(v[1] for v in result),
          Counter(v[2] for v in result),checks,flush=True)
    assert not any(v[0] for v in checks.values())
    m.save("prefix.json",dict(controls=c,times=times,details=out,whole=checks,
                              global_cpu=time.process_time()-t))


if __name__=="__main__":
    main()
