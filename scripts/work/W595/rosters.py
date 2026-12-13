from reduce import *
from itertools import combinations
from target import accept

def names(m):
    return [i for i in range(83) if m>>i&1]

def enumerate_groups():
    rows,costs,slack,budget=reduce(*table(),'groups',3)
    strict={}
    broad={}
    for row,c,s in zip(rows,costs,slack):
        m=sum(1<<(int(x)-1) for x in row if x)
        if c and m.bit_count()!=5:continue
        (broad if c else strict)[m]=int(s)
    groups=sorted(broad)
    triples={}
    for i,a in enumerate(groups):
        for j,b in enumerate(groups[:i]):
            if a&b:continue
            for c in groups[:j]:
                if (a|b)&c:continue
                m=a|b|c
                rem=budget-broad[a]-broad[b]-broad[c]
                if rem<0:continue
                if m not in triples:triples[m]=(rem,[])
                assert triples[m][0]==rem
                triples[m][1].append((a,b,c))
    print(len(broad),len(triples),sum(len(t) for _,t in triples.values()),flush=True)
    return strict,broad,triples

def complete(strict,m,budget,reverse=False,cap=100000):
    # A strict complement has exactly 24 columns. Its total slack is fixed.
    by=[[] for i in range(83)]
    for key,c in strict.items():
        if key&m or c>budget:continue
        for x in names(key):by[x].append(key)
    for lst in by:lst.sort(key=lambda i:(strict[i],-i.bit_count(),i))
    nodes=0
    @lru_cache(maxsize=50000)
    def dfs(left,slots,rem):
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise TimeoutError
        if not slots:return () if not left and not rem else None
        if left.bit_count()>5*slots or left.bit_count()<slots:return
        best=None
        for x in sorted(names(left),key=lambda x:len(by[x]),reverse=reverse):
            support=[]
            for key in by[x]:
                if strict[key]>rem:break
                if key&left==key:
                    support.append(key)
                    if best and len(support)>=len(best):break
            if not support:return
            if best is None or len(support)<len(best):best=support
            if len(best)==1:break
        for key in best:
            rest=dfs(left^key,slots-1,rem-strict[key])
            if rest is not None:return (key,)+rest
    try:
        sol=dfs(((1<<83)-1)^m,24,budget)
        return sol,nodes
    except TimeoutError:return 'UNKNOWN',nodes

def main():
    start=time.monotonic()
    strict,broad,triples=enumerate_groups()
    bases=[]
    records={}
    totals=Counter()
    for i,(m,(rem,choices)) in enumerate(sorted(triples.items(),key=lambda z:z[1][0])):
        if time.monotonic()-start>200:break
        for j,base in enumerate(bases):
            if not m&base[0] and all(1<<x in strict for x in names(((1<<83)-1)^m^base[0])):
                sol=base[1]+tuple(1<<x for x in names(((1<<83)-1)^m^base[0]))
                if len(sol)==24:break
        else:
            sol,nodes=complete(strict,m,rem,cap=3000)
            totals['nodes']+=nodes
            if sol and sol!='UNKNOWN':
                core=tuple(k for k in sol if k.bit_count()>1)
                j=len(bases)
                bases.append((sum(core),core))
        verdict='NO' if sol is None else 'UNKNOWN' if sol=='UNKNOWN' else 'YES'
        if verdict=='YES':
            assert len(sol)==24 and sum(strict[k] for k in sol)==rem
            assert sum(sol)+m==(1<<83)-1
            totals['splits']+=len(choices)
        records[str(m)]=[verdict,len(choices),j if verdict=='YES' else -1]
        totals[verdict]+=1
        if i%100==0:print(i,totals,len(bases),flush=True)
    print(totals,len(bases),flush=True)
    data=dict(totals=totals,rows=len(triples),splits=sum(len(t) for _,t in triples.values()),
              bases=[[names(k) for k in base] for _,base in bases],records=records,seconds=time.monotonic()-start)
    save('rosters',data)

if __name__=='__main__':main()
