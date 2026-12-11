"""Clarify the relaxed embeddings without scoring them."""
from collections import Counter
from itertools import combinations
from time import perf_counter
import json
from screen import OUT, formats,load
from omissions import remove


def locate(x,y,m,j):
    demand,available = Counter(x),Counter(y)
    order = sorted(range(len(x)),key=lambda i:-demand[x[i]])
    assigned = {}
    def visit(k):
        if k==len(order):
            return [assigned[i] for i in range(len(x))]
        i = order[k]
        lo = max([i]+[t+i-h for h,t in assigned.items() if h<i])
        hi = min([len(y)-len(x)+i]+[t+i-h for h,t in assigned.items() if h>i])
        if j is not None:
            if i<m:
                hi = min(hi,j-m+i)
            else:
                lo = max(lo,j+i-m)
        for t in range(lo,hi+1):
            if available[y[t]]<demand[x[i]]:
                continue
            if all((x[h]==x[i])==(y[t]==y[u]) for h,u in assigned.items()):
                assigned[i]=t
                result = visit(k+1)
                if result:
                    return result
                del assigned[i]
        return None
    return visit(0)


def independent(x,y,m,j):
    groups = sorted(([i for i,b in enumerate(x) if b==a] for a in sorted(set(x))),
                    key=lambda g:(len(g),g[-1]),reverse=True)
    locs = [[i for i,b in enumerate(y) if b==v] for v in sorted(set(y))]
    def visit(k,pairs,used):
        if k==len(groups):
            return True
        src = groups[k]
        for tag,pos in enumerate(locs):
            if tag in used:
                continue
            for ids in combinations(pos,len(src)):
                extra = list(zip(src,ids))
                joint = sorted(pairs+extra)
                shifts = [0]+[v-i for i,v in joint]+[len(y)-len(x)]
                if shifts!=sorted(shifts):
                    continue
                if j is not None and any((i<m)!=(v<j) for i,v in extra):
                    continue
                if visit(k+1,joint,used|{tag}):
                    return True
        return False
    return visit(0,[],set())


def main():
    t = perf_counter()
    for x,y,m,j,ok in [('ABCAB','ABCAB',3,3,True),('ABCAB','ABAAB',3,None,False),
                       ('ABCAB','A!B!C!A!B',3,5,True),('ABCAB','ABCAB',3,2,False)]:
        assert bool(locate(x,y,m,j))==independent(x,y,m,j)==ok
    panels = load()
    rows = []
    for r in json.loads((OUT/'omissions.json').read_text()):
        p,ss = formats()[r['mode']]
        for mask,name,step,n,joins in r['survivors']:
            x,m = remove(p+ss[r['v']],len(p),mask)
            c,d,_,_ = panels[name]
            y = c[::step]
            for cut in [None]+joins:
                j = len(y)-cut if step==-1 and cut is not None else cut
                pos = locate(x,y,m,j)
                assert bool(pos)==independent(x,d[::step],m,j)
                if pos:
                    assert sorted(set(pos))==pos
                    assert all((x[i]==x[h])==(y[pos[i]]==y[pos[h]])
                               for i,h in combinations(range(len(x)),2))
                    pos = [a if step==1 else len(y)-a-1 for a in pos]
                print(r['mode'],r['v'],mask,name,step,cut,bool(pos))
                rows.append(dict(mode=r['mode'],v=r['v'],mask=mask,body=name,step=step,cut=cut,pos=pos))
    (OUT/'survivors.json').write_text(json.dumps(rows,indent=1)+'\n')
    print('seconds',perf_counter()-t)


if __name__=='__main__':
    main()
