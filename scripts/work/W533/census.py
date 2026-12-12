"""Development only. Factor 256 x 256 comparisons through 31 x 31 shifts."""
import math
import time
from itertools import product
from draws import *

def shifted(plain,a,b):
    return [[(row[1+(i+a)%(len(row)-1)]%2)+2*(row[1+(i+b)%(len(row)-1)]//2)
             for i in range(len(row)-1)] for row in plain]

def scores(tails,tables):
    best = -math.inf
    heads = []
    for lang,size in running.PALETTES.items():
        fixed = [running.term(q,size,tables[lang]) for b in tails
                 for q in zip(b,b[1:],b[2:],b[3:])]
        for h in range(29):
            head = [running.term((h,*b[:3]),size,tables[lang]) for b in tails]
            val = math.fsum(fixed+head)/1000
            if val>best:
                heads = []
                best = val
            if val==best and h not in heads:
                heads.append(h)
    return best,sorted(heads)

def study(case,tables,replay,dev):
    text = case['plain']
    h = text[0][0]
    D = range(-15,16)
    grid = {(a,b):scores(shifted(text,a,b),tables) for a,b in product(D,repeat=2)}
    rival = max((k for k in grid if k[0]!=k[1]),key=lambda k:grid[k][0])
    a,b = rival
    p = max(-a,0),max(-b,0)
    fake = [(p[0]+a,p[1]+b),grid[rival][1][0]]
    w = emit(text,[p,h])
    y = audit.invert(w,fake)
    assert y==[[fake[1]]+t for t in shifted(text,a,b)]
    assert audit.forward(y,fake)==w
    assert max(audit.score(y,t) for t in replay.values())==grid[rival][0]
    rows = []
    counts = dict(full=0,relative=0,absolute=0,exact=0,credit=0,abstain=0)
    for u,v in running.ORDERS:
        w = emit(text,[(u,v),h])
        support = samples.full(w)
        if not support:
            continue
        packet_shape(w)
        counts['full']+=1
        menu = {(i,j):grid[i-u,j-v] for i,j in running.ORDERS}
        top = max(x[0] for x in menu.values())
        keys = [[list(k),z] for k,(s,heads) in menu.items() if s==top for z in heads]
        if [u,v]==case['key'][0]:
            assert keys==dev['winners'] and top==dev['best']
            audit.verify(w,dev,replay)
        opts = {tuple(map(bytes,audit.invert(w,k))) for k in keys}
        if len(opts)>1:
            counts['abstain']+=1
            rows.append([u,v,None])
            continue
        (i,j),z = keys[0]
        out = list(map(list,opts.pop()))
        assert audit.forward(out,keys[0])==w
        err = hamming(text,out)
        counts['relative']+=i-j==u-v
        counts['absolute']+=(i,j)==(u,v)
        counts['exact']+=err==0
        counts['credit']+=err<=20
        rows.append([u,v,i,j,z,err])
    return dict(counts=counts,rows=rows,rival=rival,relative_gap=grid[0,0][0]-grid[rival][0],
                phase=[[i,*grid[i,i]] for i in D])

if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    result = []
    for case,prev in zip(generate(books,'development',False),read(OUT/'development.json')['cases']):
        result.append(study(case,tables,replay,prev['results'][0]))
        print(result[-1]['counts'],result[-1]['relative_gap'],flush=True)
    write(OUT/'census.json',dict(cases=result,cpu=time.process_time()-start))
