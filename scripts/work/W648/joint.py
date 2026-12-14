"""Combine the endpoint-preserving omissions and word gap relaxations."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import json,time
from gaps import WORDS
from screen import OUT,code,pair,encode
from replay import load,flag
from endpoints import word_options


@lru_cache(None)
def options(w):
    return sorted(set(flag(t) for t,_ in word_options(w)))


def spans(row,w):
    by_length=defaultdict(list)
    for x in options(w):
        by_length[len(x)].append(x)
    for k,variants in by_length.items():
        for a in range(len(row)-k+1):
            yield a,a+k-1,variants


def skeleton(row):
    # Repeated MN pairs isolate the intervening LT and LA. Join L and S
    # by rank and test the concatenated endpoint patterns directly.
    dom=[[(a,b) for a,b,_ in spans(row,w)] for w in WORDS]
    same=defaultdict(list)
    for a,b in dom[3]:
        same[row[a],row[b]].append((a,b))
    by_rank=[]
    for group in dom:
        d=defaultdict(list)
        for a,b in group:
            d[row[a]].append((a,b))
        by_rank.append(d)
    tails=defaultdict(set)
    for t in options(WORDS[4]):
        tails[len(t)].add(t[-1])
    out=[]
    for g in same.values():
        for m,z in combinations(sorted(g),2):
            if m[0]<6 or z[0]-m[1]<5:
                continue
            for t in dom[4]:
                if t[0]<=m[1] or t[1]>=z[0]:
                    continue
                l=row[t[0]]
                for a in by_rank[5][l]:
                    if not t[1]<a[0]<=a[1]<z[0]:
                        continue
                    for q in by_rank[0][l]:
                        if q[1]+4>=m[0]:
                            continue
                        for s in dom[1]:
                            if not q[1]<s[0]<=s[1]<m[0]:
                                continue
                            tail='T' if row[t[1]]==row[s[1]] else 't'
                            if tail not in tails[t[1]-t[0]+1]:
                                continue
                            for y in by_rank[2][row[s[0]]]:
                                if not s[1]<y[0]<=y[1]<m[0]:
                                    continue
                                path=(q,s,y,m,t,a,z)
                                x='LISTSÄMNL'+tail+'LAMN'
                                if code(x)==code([row[i] for p in path for i in p]):
                                    out.append((path,tail))
    return out


@lru_cache(None)
def local_options(w, pattern):
    return [t for t in options(w) if code(t)==pattern]


def refine(row,path,tail):
    y=[r for a,b in path for r in row[a:b+1]]
    opts=[local_options(w,code(row[a:b+1])) for w,(a,b) in zip(WORDS,path)]
    if not all(opts):
        return []
    def dfs(i,x,tokens):
        if i==7:
            yield tuple(tokens)
            return
        for t in opts[i]:
            if i==4 and t[-1]!=tail:
                continue
            if pair(x+t,y)[0]==len(x+t):
                yield from dfs(i+1,x+t,tokens+[t])
    return list(dfs(0,'',[]))


def word_join(row):
    # Index independently generated, locally compatible words by the
    # bindings needed in the visit order, including ones not at endpoints.
    order=[3,6,5,4,0,1,2]
    required=['','MN','','L','L','','S']
    groups=[]
    for i,needed in zip(order,required):
        w=WORDS[i]
        d=defaultdict(list)
        for k in range(2,len(w)+1):
            tokens=set(encode([[w[0]+''.join(w[j] for j in indices)+w[-1]]],False)[1]
                       for indices in combinations(range(1,len(w)-1),k-2))
            codes=defaultdict(list)
            for x in tokens:
                codes[code(x)].append(''.join(x))
            for a in range(2*i,len(row)-k+1-2*(6-i)):
                yy=row[a:a+k]
                for x in codes[code(yy)]:
                    item=dict(zip(x,yy))
                    d[tuple(item[c] for c in needed)].append((a,a+k-1,x,item))
        groups.append(d)
    hits=[]
    def extend(h,seen,p):
        if h==7:
            hits.append((tuple(p[i][:2] for i in range(7)),tuple(p[i][2] for i in range(7))))
            return
        i=order[h]
        lo=max([2*i]+[b+1+2*(i-j-1) for j,(a,b,_) in p.items() if j<i])
        hi=min([len(row)-1-2*(6-i)]+[a-1-2*(j-i-1) for j,(a,b,_) in p.items() if j>i])
        for a,b,t,item in groups[h][tuple(seen[c] for c in required[h])]:
            if a<lo or b>hi or any(c in seen and seen[c]!=r for c,r in item.items()):
                continue
            nxt={**seen,**item}
            if len(set(nxt.values()))==len(nxt):
                extend(h+1,nxt,{**p,i:(a,b,t)})
    extend(0,{}, {})
    return sorted(hits)


def solve(row):
    layouts=skeleton(row)
    hits=sorted((p,ts) for p,t in layouts for ts in refine(row,p,t))
    assert hits==word_join(row)
    return dict(layouts=len(layouts),hits=hits)


def main():
    start=time.perf_counter()
    for chosen in (WORDS,['LI','ST','SÄ','MN','LTT','LA','MN']):
        row=[]
        path=[]
        tape=list(code(flag(''.join(chosen))))
        for i,t in enumerate(chosen):
            row.append(70+i)
            path.append((len(row),len(row)+len(t)-1))
            row.extend(tape[:len(t)])
            del tape[:len(t)]
        assert any(p==tuple(path) for p,_ in solve(row)['hits'])
        row[-1]=82
        assert not any(p==tuple(path) for p,_ in solve(row)['hits'])
    out={}
    for name,row in load().items():
        result=solve(row)
        print(name,result['layouts'],len(result['hits']),flush=True)
        out[name]=result
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'joint.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
