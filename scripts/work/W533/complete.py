"""Grow a prefix and a suffix, testing residual connectivity on branching."""
from trails import *
import math


def complete(row,alt,start=24):
    suffix = row[start:]
    edges = Counter(zip(suffix,suffix[1:]))
    fwd,bwd = defaultdict(list),defaultdict(list)
    masks = {}
    for a,b in edges:
        fwd[a].append(b)
        bwd[b].append(a)
        r = audit.CHART[a].index(b) if alt else b-(b>a)
        masks[a,b] = sum(1<<i for i in range(start+1,len(row)) if (r-17*i)%82<30)
    path = list(row)
    visits = 0
    hits = set()

    def connected(src,need):
        seen = {src}
        work = [src]
        found = 0
        while work:
            a = work.pop()
            for b in fwd[a]:
                if edges[a,b]:
                    found += edges[a,b]
                    if b not in seen:
                        seen.add(b)
                        work.append(b)
        return found==need

    def rec(l,r):
        nonlocal visits
        visits += 1
        if visits>5000000 or visits%4096==0 and time.process_time()>deadline:
            raise TimeoutError
        if l==r:
            hits.add(tuple(path[start:]))
            return
        a,b = path[l],path[r]
        front = [x for x in fwd[a] if edges[a,x] and masks[a,x]>>(l+1)&1]
        if not front:
            return
        back = [x for x in bwd[b] if edges[x,b] and masks[x,b]>>r&1]
        if not back:
            return
        if r==l+1:
            if b in front:
                hits.add(tuple(path[start:]))
            return
        if len(front)>1 and len(back)>1 and not connected(a,r-l):
            return
        if len(front)<len(back) or len(front)==len(back) and not alt:
            for x in front:
                edges[a,x]-=1
                path[l+1]=x
                rec(l+1,r)
                edges[a,x]+=1
        else:
            for x in reversed(back):
                edges[x,b]-=1
                path[r-1]=x
                rec(l,r-1)
                edges[x,b]+=1
    rec(start,len(row)-1)
    return hits,visits


def checked():
    groups = defaultdict(list)
    for row in product([0,13,35,70],repeat=6):
        if all(a!=b for a,b in zip(row,row[1:])):
            groups[row[0],tuple(sorted(zip(row,row[1:])))].append(row)
    for rows in groups.values():
        wanted = {r for r in rows if max(running.ranks([r])[0])<30}
        for alt in [False,True]:
            assert complete(rows[0],alt,0)[0]==wanted
    return len(groups)


def analyze(w):
    visits = []
    groups = []
    for b in w:
        f,n = complete(b,False)
        g,m = complete(b,True)
        assert f==g
        visits.append([n,m])
        groups.append([b[:24]+list(x) for x in sorted(f)])
        print(len(f),n,m,flush=True)
    data = {}
    candidates = []
    for size in (26,29):
        for d in range(-15,16):
            if time.process_time()>deadline:
                raise TimeoutError
            res = data[f'{size}/{d}'] = count(w,groups,size,d)
            if res['qualified']:
                candidates.append((-res['maximum'],size,d))
    out = dict(visits=visits,sizes=list(map(len,groups)),data=data)
    if candidates:
        neg,size,d = min(candidates)
        best = [max((x for x in opts if admitted(x,size,d)),
                    key=lambda x:(hamming([x],[b]),x)) for b,opts in zip(w,groups)]
        assert samples.check_null(w,best)==-neg
        res = running.solve(best,tables)
        audit.verify(best,res,replay)
        out.update(wire=best,result=res,size=size,d=d)
    return out


if __name__=='__main__':
    start = time.process_time()
    deadline = start+600
    checks = checked()
    report = []
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    for c in generate(books,'development',False):
        try:
            report.append(analyze(c['wire']))
        except TimeoutError:
            print('cap',flush=True)
            report.append(dict(cap=True))
    write(OUT/'complete.json',dict(tiny=checks,cases=report,cpu=time.process_time()-start))
