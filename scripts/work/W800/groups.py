"""When must separate late copies share the same boundaries?"""
from subsets import *

def isolate(route,rows,decks,cell,raw,keep,legal,deadline,slice_seconds=.3):
    stop,frame,inv=cell
    g=body(rows,frame)
    # Retain the original horizon despite dropping panels by clipping a
    # legal final step at the group's own final clock, then extending freely.
    # In fact the available legal paths are prefixes of exactly those
    # allowed at the packet horizon. Check by extending the witness.
    h=max(map(len,g))
    spans=[(keep.index(p),a-frame,keep.index(q),b-frame,n) for p,a,q,b,n in raw]
    b=bar(decks[stop],frame) if legal else 83
    left=deadline-time.process_time()
    if left<.01:return -1
    d,tr=solve(route,[g[p] for p in keep],spans,stop,inv,b,budget=min(left,slice_seconds))
    if tr:
        if len(tr)<h and len(tr)-tr[-1]==1:tr.append(tr[-1])
        while len(tr)<h:tr.extend([len(tr)]*min(2,h-len(tr)))
        check_path(tr,h)
        sub=[rows[p] for p in keep]
        check=replay(sub,decks,cell,tr[:max(len(g[p]) for p in keep)],ranges=spans)
        assert not check['failed'] and (not legal or not check['bars'])
    return d['status']

def main(route):
    setup=packets()
    G=[x for x in EXPANDED if min(x[1],x[3])>=61]
    A=[x for x in EXPANDED if x[0]<3]
    B=[x for x in EXPANDED if x[0]>=4]
    late=[x for x in B if x in G]
    assert set(late)==set(late_spans(511))
    assert len(G)==11 and all(x in A for x in G[:2])
    all9=list(range(9))
    tests=[(subset,all9,l) for subset in [late,late+G[:1],late+G[1:2],G] for l in [False,True]]
    for runs,panels in [(A,[0,1,2]),(B,[4,6,7,8])]:
        tests.extend([(runs,panels,True),(runs,all9,True)])
    tests.append(([],[3,5],True))
    out=[]
    lib(route)
    for subset,cap in [(setup[-1:],60),(setup[:-1],30)]:
        start=time.process_time()
        for tag,rows,decks in subset:
            if tag.startswith('heads'):
                assert rows==setup[-1][1]
                for st,fr,inv in CELLS:
                    x=masks(st,inv,max(map(len,rows))-fr)[0]
                    vals={x.index(r[fr]) for r in rows}
                    assert not vals&{bar(D[st],fr) for D in (decks,w.DECKS)}
                continue
            t0=time.process_time()
            cases=[[isolate(route,rows,decks,c,spans,keep,legal,start+cap) for c in CELLS]
                   for spans,keep,legal in tests]
            print(route,tag,[''.join('?' if v<0 else str(v) for v in x) for x in cases],
                  round(time.process_time()-start,3),flush=True)
            out.append(dict(tag=tag,cases=cases,cpu=time.process_time()-t0))
    dump('groups_'+route+'.json',dict(cells=CELLS,tests=tests,packets=out,heads='identical to eyes'))

if __name__=='__main__':main(sys.argv[1])
