"""Small certificates using only E3, E4, W4 and E5 late stretches."""
from breaks import *
import hashlib

def minimal(reject):
    return [[i+6 for i in range(9) if x>>i&1] for x in sorted(reject)
            if all(x^(1<<k) not in reject for k in range(9) if x>>k&1)]

@functools.lru_cache(None)
def late_spans(bits):
    edges=[]
    for j,(p,a,q,b,n) in enumerate(w.SPANS[5:14]):
        if bits>>j&1:edges.extend((160*p+a+i,160*q+b+i) for i in range(n))
    return geometry(edges)

def sets(route,rows,decks,legal,deadline,add_four=False):
    verdict={}
    num=0
    witnesses=0
    todo=list(range(512))
    todo.sort(key=lambda i:(-bin(i).count('1'),i if route=='events' else -i))
    # Traverse opposite orders among incomparable sets. A pass at any
    # parent gives its subsets the identical schedule and frame.
    for mask in todo:
        if mask in verdict:continue
        if time.process_time()>=deadline:break
        spans=late_spans(mask)+((w.SPANS[3],) if add_four else ())
        unknown=False
        for cell in (CELLS if route=='events' else CELLS[::-1]):
            st,fr,inv=cell
            g=body(rows,fr)
            b=bar(decks[st],fr) if legal else 83
            ranges=[(p,a-fr,q,c-fr,n) for p,a,q,c,n in spans]
            t=deadline-time.process_time()
            if t<.02:unknown=True;break
            num+=1
            r,path=solve(route,g,ranges,st,inv,b,budget=min(.6,t))
            if r['status']==-1:unknown=True
            if path:
                d=replay(rows,decks,cell,path,ranges=ranges)
                assert not d['failed'] and (not legal or not d['bars'])
                witnesses+=1
                sub=mask
                while True:
                    assert verdict.get(sub,1)
                    verdict[sub]=1
                    if not sub:break
                    sub=(sub-1)&mask
                break
        if mask not in verdict and not unknown:verdict[mask]=0
    reject={x for x,v in verdict.items() if not v}
    assert all(not (x&y==x and verdict[y]) for x in reject for y in verdict)
    return dict(checked=len(verdict),decisions=num,witnesses=witnesses,rejected=len(reject),
                minimal=minimal(reject) if len(verdict)==512 else None,
                states=''.join(str(verdict.get(i,'?')) for i in range(512)))

def main(route):
    data=packets()
    out=[]
    lib(route)
    for subset,cap in [(data[-1:],120),(data[:8],60)]:
        t=time.process_time()
        for tag,rows,decks in subset:
            a=time.process_time()
            rc=[sets(route,rows,decks,legal,t+cap) for legal in [False,True]]
            print(route,tag,[(r['checked'],r['rejected'],r['minimal']) for r in rc],round(time.process_time()-t,2),flush=True)
            out.append(dict(tag=tag,profiles=rc,cpu=time.process_time()-a))
    for tag,rows,decks in data[8:16]:
        assert rows==data[-1][1]
        for st,fr,inv in CELLS:
            first=masks(st,inv,max(map(len,rows))-fr)[0]
            vals={first.index(row[fr]) for row in rows}
            assert (bar(decks[st],fr) in vals)==(bar(w.DECKS[st],fr) in vals)
    dump('late_subsets_'+route+'.json',dict(packets=out,heads='identical to eyes'))

if __name__=='__main__':main(sys.argv[1])
