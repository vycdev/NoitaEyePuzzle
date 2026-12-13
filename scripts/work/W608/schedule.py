"""Minimum number of changed tail letters among same-residue alternatives.
Adapted from W574's subset scheduling, with cost as an additional dimension.
"""
from draws import *
import bisect,math,time
from collections import defaultdict, Counter

def pools(book,band,w):
    by=defaultdict(lambda:[defaultdict(list) for _ in LENGTHS])
    maxcost=0
    for j,n in enumerate(LENGTHS):
        r=(n-1)%w
        if r and w%r: maxcost+=r
        for k in band:
            row=book[k]
            for i in range(len(row)-n+1):
                tail=row[i+n-r:i+n]
                shifted=tail[w%r:]+tail[:w%r] if r else b''
                cost=sum(x!=y for x,y in zip(tail,shifted))
                assert (cost==0)==(tail==tail[:math.gcd(w,r)]*(r//math.gcd(w,r)))
                assert cost==sum(tail[t]!=tail[(t-w)%r] for t in range(r))
                by[row[i]][j][cost].append((k,i))
    return by,maxcost

def earliest(pool):
    dp=[{} for _ in range(512)]
    dp[0][0]=((0,0),[])
    for mask in range(511):
        bound=(100,0)
        for cost,(end,path) in sorted(dp[mask].items()):
            if end>=bound: continue
            bound=end
            for j,n in enumerate(LENGTHS):
                if mask>>j&1: continue
                dest=dp[mask|1<<j]
                for extra,starts in pool[j].items():
                    at=bisect.bisect_left(starts,end)
                    if at==len(starts): continue
                    k,i=starts[at]
                    if cost+extra not in dest or (k,i+n)<dest[cost+extra][0]:
                        dest[cost+extra]=(k,i+n),path+[(j,[k,i,i+n])]
    if not dp[-1]: return None,None
    d=min(dp[-1])
    return d,[v for j,v in sorted(dp[-1][d][1])]

def latest(pool):
    stride=10**6
    edges=[[(cost,[k*stride+i+n for k,i in starts]) for cost,starts in group.items()]
           for group,n in zip(pool,LENGTHS)]
    dp=[{0:100*stride}]
    for mask in range(1,512):
        d={}
        for j,n in enumerate(LENGTHS):
            if mask>>j&1:
                for extra,ends in edges[j]:
                    for c,limit in dp[mask^(1<<j)].items():
                        pos=bisect.bisect_right(ends,limit)
                        if pos:
                            d[c+extra]=max(d.get(c+extra,-1),ends[pos-1]-n)
        best=-1
        dp.append({})
        for c,v in sorted(d.items()):
            if v>best:
                dp[-1][c]=v
                best=v
    return min(dp[-1],default=None)

def inspect(lang,book,band,w):
    by,cap=pools(book,band,w)
    report=[]
    for h,pool in sorted(by.items()):
        if not pool[4]: continue
        d,windows=earliest(pool)
        assert d==latest(pool)
        rec=dict(h=h,minimum=d,windows=windows,eligible=[len(p.get(0,())) for p in pool])
        report.append(rec)
        if windows is None: continue
        plain=[list(book[k][i:j]) for k,i,j in windows]
        samples.check_source(dict(plain=plain,windows=windows,key=[w,1,h],band=band),book,lang)
        valid=[]
        for a in range(1,9-w):
            for x,y in [(a,a+w),(a+w,a)]:
                k=[w,x,h]
                q=[w,y,h]
                wire=emit(plain,k)
                rival=audit.invert(wire,q)
                assert audit.forward(plain,k)==wire==emit(rival,q)
                assert hamming(plain,rival)==d
                if samples.full(wire): valid.append(x)
        rec.update(valid=valid)
    best=min(r['minimum'] for r in report if r['minimum']!=None)
    example=None
    for r in report:
        if r['minimum']==best and r['valid']:
            h=r['h']
            k=[w,r['valid'][0],h]
            plain=[list(book[t][i:j]) for t,i,j in r['windows']]
            wire=emit(plain,k)
            out=running.solve(wire,tables)
            audit.verify(wire,out,replay)
            example=dict(key=k,winners=out['winners'],distinct=out['distinct'],
                         wrong=out['offer'] and hamming(plain,out['offer']['text']))
            break
    print(lang,band.start,w,cap,Counter(r['minimum'] for r in report),example,flush=True)
    return dict(lang=lang,start=band.start,width=w,upper=cap,heads=report,example=example)

if __name__=='__main__':
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    report=[inspect(lang,books[lang],b,w) for lang in books for b in DEVELOPMENT for w in (5,6,7)]
    write(OUT/'schedule.json',dict(records=report,cpu=time.process_time()-start))
