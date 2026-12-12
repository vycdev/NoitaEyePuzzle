"""Insert a required interval into an Euler trail at prescribed clocks."""
from spancheck import *
from collections import Counter
from itertools import product


def complete(seq,offset,arcs):
    # offset counts edges before the first constrained edge
    after = len(seq)-1-offset-len(arcs)
    if after<offset:
        a = [[(y,x) for x,y in group] for group in reversed(arcs)]
        z,n = complete(seq[::-1],after,a)
        return (z[::-1] if z else None),n
    visits = 0
    def tick():
        nonlocal visits
        visits+=1
        if visits>2000000 or visits%4096==0 and time.process_time()>deadline:
            raise TimeoutError
    remaining = Counter(zip(seq,seq[1:]))
    out = defaultdict(list)
    for x,y in remaining:
        out[x].append(y)
    def finish(v):
        # degree balances already follow from deleting the two consecutive paths
        pool = defaultdict(list)
        for (x,y),m in remaining.items():
            pool[x].extend([y]*m)
        stack,reverse = [v],[]
        while stack:
            if pool[stack[-1]]:
                stack.append(pool[stack[-1]].pop())
            else:
                reverse.append(stack.pop())
        return reverse[::-1] if len(reverse)==after+1 and reverse[0]==seq[-1] else None
    def connect(segment):
        allowed = [{segment[0]}]
        for _ in range(offset):
            allowed.append({x for (x,y),m in remaining.items() if m and y in allowed[-1]})
        def rec(front,k):
            tick()
            x=front[-1]
            if x not in allowed[k]:
                return None
            if not k:
                z=finish(segment[-1])
                return front[:-1]+segment[:-1]+z if z else None
            for y in out[x]:
                if remaining[x,y] and y in allowed[k-1]:
                    remaining[x,y]-=1
                    z=rec(front+[y],k-1)
                    remaining[x,y]+=1
                    if z:
                        return z
        return rec([seq[0]],offset)
    def build(path,i):
        tick()
        if i==len(arcs):
            return connect(path)
        for x,y in arcs[i]:
            if (not path or x==path[-1]) and remaining[x,y]:
                remaining[x,y]-=1
                val=build(path+[y] if path else [x,y],i+1)
                remaining[x,y]+=1
                if val:
                    return val
    val=build([],0)
    if val:
        assert val[0]==seq[0] and val[-1]==seq[-1] and Counter(zip(val,val[1:]))==remaining
        assert all((val[offset+i],val[offset+i+1]) in edges for i,edges in enumerate(arcs))
    return val,visits


def tiny():
    groups=defaultdict(list)
    for row in product(range(3),repeat=6):
        groups[row[0],tuple(sorted(zip(row,row[1:])))].append(list(row))
    count=0
    for (_,edges),rows in groups.items():
        for offset in range(4):
            for x in range(3):
                for y in range(3):
                    arcs=[sorted({e for e in edges if e[0]==x}),sorted({e for e in edges if e[1]==y})]
                    actual,_=complete(rows[0],offset,arcs)
                    valid=[r for r in rows if r[offset]==x and r[offset+2]==y]
                    assert (actual in valid) if valid else actual is None
                    count+=1
    return count


def search(c,r):
    u,v=c['key'][0]
    graphs=[Graph(b,x) for b,x in zip(c['wire'],c['plain'])]
    levels=[]
    result=dict(lower=r['lower'],upper=r['upper'],levels=levels)
    for L in range(r['upper'],r['lower'],-1):
        possible=defaultdict(lambda:defaultdict(list))
        for i,g in enumerate(graphs):
            for t,s,d,lo,hi in g.routes(L,u-v):
                for j in range(lo,hi+1):
                    possible[j+d,j][i].append((i,t,s,d))
        if time.process_time()>deadline:
            result['cap']=True
            return result
        tests={}
        info=dict(length=L)
        levels.append(info)
        unresolved=False
        for p,opts in sorted(possible.items()):
            if len(opts)<3:
                continue
            hits={}
            unknown=0
            for i,choices in sorted(opts.items(),key=lambda kv:len(kv[1])):
                g=graphs[i]
                maybe=False
                for item in choices:
                    _,t,s,d=item
                    if item not in tests:
                        arcs=g.possible(t,s,d,L,True)
                        try:
                            tests[item]=complete(g.b[24:],t+min(0,d)-25,arcs)
                        except TimeoutError:
                            tests[item]=(None,-1)
                    path,n=tests[item]
                    if n<0:
                        maybe=True
                    if path:
                        hits[i]=(g.b[:24]+path,s,t-p[1])
                        break
                unknown+=maybe and i not in hits
                if len(hits)>=3:
                    break
            if len(hits)>=3:
                wire=[hits[j][0] if j in hits else b for j,b in enumerate(c['twins'][0]['wire'])]
                dist=hamming(wire,c['wire'])
                if dist<199:
                    unresolved=True
                    continue
                samples.check_null(c['wire'],wire)
                y=audit.invert(wire,(p,0))
                assert emit(y,(p,0))==wire==audit.forward(y,(p,0))
                for i,(_,s,a) in hits.items():
                    assert a>=25 and a+L<=len(y[i])-15
                    assert y[i][a:a+L]==c['plain'][i][s:s+L]
                result.update(lower=L,pair=p,wire=wire,distance=dist,
                              spans=[[i,s,a] for i,(_,s,a) in hits.items()])
                break
            if len(hits)+unknown>=3:
                unresolved=True
        info.update(tested=len(tests),caps=sum(n<0 for x,n in tests.values()),
                    nodes=sum(max(0,n) for x,n in tests.values()),unknown=unresolved)
        print(info,flush=True)
        if result['lower']==L:
            break
        if not unresolved and result['upper']==L:
            result['upper']=L-1
    return result


if __name__=='__main__':
    start=time.process_time()
    deadline=start+900
    checks=tiny()
    results=[]
    for c,r in zip(generate(samples.load_books(),'development',False),read(OUT/'spans.json')['cases']):
        result=search(c,r)
        print(result['lower'],result['upper'],flush=True)
        results.append(result)
    write(OUT/'bridge.json',dict(cpu=time.process_time()-start,tiny=checks,cases=results))
