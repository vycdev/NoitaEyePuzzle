"""Enumerate the interval of compressions by branching on original positions."""
from math import comb
from time import perf_counter
import json
from screen import OUT, PANELS, V, verse, physical, encode, code


def search(words, rows, all_inner=False):
    slots = [(c,0<i<len(w)-1 and (all_inner or c in V),line)
             for line,ws in enumerate(words) for w in ws for i,c in enumerate(w)]
    need = [sum(not opt for _,opt,_ in slots[k:]) for k in range(len(slots)+1)]
    m = len(slots)-need[0]
    # Number of in-bounds (mask, panel, start) triples before C.
    total = sum(comb(m,i)*max(0,len(row)-need[0]-i+1) for row in rows for i in range(m+1))
    hits, first, best = [], [], 0
    first_count = 0
    for name,row in zip(PANELS, rows):
        for a in range(len(row)-need[0]+1):
            def extend(k,x,mask,cut):
                nonlocal best, first_count
                j = len(x)
                if j+need[k]>len(row)-a:
                    return
                best = max(j,best)
                if k==len(slots):
                    f = sum(c in x[:cut] for c in x[cut:])
                    hits.append([name,a+1,x,mask,f])
                    return
                c,opt,line = slots[k]
                if line==1 and not cut:
                    first_count += 1
                    if not all_inner:
                        first.append([name,a+1,x,mask])
                    cut = j
                if opt:
                    extend(k+1,x,mask+'0',cut)
                if a+j==len(row):
                    return
                tok = c.lower() if x.endswith(c) else c
                if all((t==tok)==(row[a+i]==row[a+j]) for i,t in enumerate(x)):
                    extend(k+1,x+tok,mask+('1' if opt else ''),cut)
            extend(0,'','',0)
    return dict(optional=m,total=total,best=best,first=first_count if all_inner else sorted(first),hits=sorted(hits))


def main():
    start = perf_counter()
    rows = physical()[0]
    verse_dict = dict(verse())
    out = {}
    for n in (2984,2985):
        ws = [verse_dict[n+i] for i in range(3)]
        hybrid = [encode([w],bool(i%2))[0][0] for i,w in enumerate(ws)]
        x = encode([[w] for w in hybrid],False)[1]
        plant = code(x)
        broken = plant[:-1]+bytes([81])
        assert plant[-1] in plant[:-1]
        assert any(p[1]==1 and p[2]==''.join(x) and p[-1]>=4 for p in search(ws,[plant])['hits'])
        assert not any(p[2]==''.join(x) for p in search(ws,[broken])['hits'])
        out[n] = search(ws,rows)
        t = out[n]
        print(n,t['optional'],t['total'],t['best'],len(t['first']),len(t['hits']))
    out['elapsed'] = perf_counter()-start
    (OUT/'variants.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
