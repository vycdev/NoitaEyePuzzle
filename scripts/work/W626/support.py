from capacity import *

def prune(words,idx,y,active,check):
    hist=Counter(x for j,x in zip(idx,y) if j in active)
    domains={}
    cells=defaultdict(list)
    for j,x in zip(idx,y):
        if j in active and hist[x]>1:
            cells[j].append(x)
            ts=options(words[j])
            domains[x]=domains.get(x,ts)&ts
            if not domains[x]:return False,[]
    trace=[]
    while True:
        before=len(trace)
        for j,g in cells.items():
            for x in sorted(set(g)):
                drop=set()
                for t in sorted(domains[x]):
                    d=sorted([{t} if u==x else domains[u] for u in g],key=len)
                    if not check(words[j],d):drop.add(t)
                if drop:
                    trace.append([j,x,len(domains[x]),len(drop)])
                    domains[x]-=drop
                    if not domains[x]:return False,trace
        if before==len(trace):return True,trace

def main():
    start=perf_counter()
    _,yy,_=eyes()
    ref=json.loads((OUT/'capacity.json').read_text())
    rows=[]
    for key,b in ref['rows'].items():
        vv=verse(key[:2])
        for k,r in enumerate(b):
            for h,i,bad in r:
                if bad:continue
                words=vv[h-1]
                y=yy[k][::-1] if key[2]=='1' else yy[k]
                idx=positions(words)[i:i+len(y)]
                z=stream(words,0,0)[0][i:i+len(y)]
                assert prune(words,idx,z,set(idx),pack)[0]
                def test(active):
                    a=prune(words,idx,y,active,pack)
                    assert a==prune(words,idx,y,active,independent)
                    return a
                active=set(idx)
                passed,trace=test(active)
                if not passed:
                    for j in sorted(active):
                        if not test(active-{j})[0]:active.remove(j)
                    assert all(test(active-{j})[0] for j in active)
                rows.append(dict(key=key,panel=PANELS[k],h=h,i=i,passed=passed,trace=trace,
                                 core=sorted(active),reduced=test(active)[1]))
                print(passed,len(trace),sorted(active),test(active)[1])
    save('support',dict(rows=rows,elapsed=perf_counter()-start))
if __name__=='__main__':
    main()
