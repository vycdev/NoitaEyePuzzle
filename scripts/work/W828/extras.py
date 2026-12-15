"""Minimum number of off-chart *occurrences* in the arbitrary-history model."""
from collections import defaultdict, Counter
from functools import lru_cache
import itertools as it
import time
import subprocess
import model as m


def cost(rows,n,cap,deadline):
    @lru_cache(None)
    def steps(group):
        while group and len({row[0] for row in group})==1:
            group=tuple(row[1:] for row in group if len(row)>1)
        if not group:
            return [(Counter(),())]
        options=[]
        for d in range(n):
            new=defaultdict(list)
            frequencies=Counter()
            for row in group:
                word,_,tail=row.partition(bytes([d]))
                frequencies.update((x-d)%n for x in word)
                if tail:
                    new[word].append(tail)
            children=tuple(tuple(v) for v in new.values() if len(v)>1)
            options.append((frequencies,children))
        return sorted(options,key=lambda pair:sum(pair[0].values()))

    best,branches=100000,0
    def visit(groups,counts):
        nonlocal branches,best
        for extra,children in steps(groups[0]):
            if branches>=m.LIMIT or (branches%256==0 and time.process_time()>=deadline):
                raise m.Cap
            branches+=1
            added=counts.copy()
            added.update(extra)
            value=sum(sorted(added.values(),reverse=True)[cap:])
            if value>=best:
                continue
            if len(groups)==1 and not children:
                best=value
            else:
                visit(groups[1:]+children,added)
    try:
        visit((tuple(rows),),Counter())
    except m.Cap:
        best=-1
    return best,branches


def oracle(rows,n,cap):
    # No trimming or dropping private tails. Enumerate the chosen ordinary set.
    def go(group,abc):
        best=100000
        for b in range(n):
            value=0
            tails=defaultdict(list)
            for row in group:
                word=[]
                for j,v in enumerate(row):
                    ch=(v-b)%n
                    if ch==0:
                        if j+1<len(row):
                            tails[tuple(word)].append(row[j+1:])
                        break
                    value+=ch not in abc
                    word.append(ch)
            value+=sum(go(sub,abc) for sub in tails.values())
            best=min(best,value)
        return best
    return min(go(rows,choices) for choices in it.combinations(range(1,n),cap))


def run(jobs,seconds,tiny=False):
    data="".join(" ".join(map(str,[n,len(rows),k,*(x for row in rows for x in [len(row),*row])]))+"\n"
                 for rows,n,k in jobs)
    other=subprocess.check_output([m.BULK/"extras",str(seconds)],input=data,text=True)
    records=[]
    t=time.process_time()
    for j,line in enumerate(other.splitlines()):
        rows,n,k=jobs[j]
        b,nb,cpu=line.split()
        a,na=cost(rows,n,k,t+seconds)
        b=int(b)
        if tiny:
            assert oracle(rows,n,k)==a==b
        if min(a,b)>=0:
            assert a==b
        records.append([a,b,na,int(nb)])
    assert len(records)==len(jobs)
    return records,[time.process_time()-t,float(cpu)]


def main():
    checks=[]
    for n in (3,4):
        for rows in it.product(map(bytes,it.product(range(n),repeat=2)),repeat=3):
            for k in range(1,n):
                checks.append((rows,n,k))
    cases,t=run(checks,35,True)
    c=dict(tiny=Counter(x[0] for x in cases),times=t)
    print(c,flush=True)
    pk=m.inputs()[1]
    menu=(26,29,36)
    res,t=run([(rows,82,k) for k in menu for f,rows in pk.values()],52)
    records={k:dict(zip(pk,res[j*36:(j+1)*36])) for j,k in enumerate(menu)}
    for k,data in records.items():
        print(k,min((v[0],name) for name,v in data.items()),max(q[0] for q in data.values()),
              sum(1 for q in data.values() if min(q[:2])<0),flush=True)
    print(t)
    m.save("extras.json",dict(controls=c,times=t,records=records))


if __name__=="__main__":
    main()
