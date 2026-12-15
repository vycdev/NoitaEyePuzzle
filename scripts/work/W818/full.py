"""Physical verification of every positive projection in the two-list case."""
from timing import *

def verify_all():
    t=time.process_time()
    wire=inputs()
    g=c.body(wire,1)
    check_prefix(wire,1)
    # Verify all common histories at and before the first difference.
    for p,q,n in w.TIES['opening_pairs']:
        assert wire[p][1:n+1]==wire[q][1:n+1] and wire[p][n+1]!=wire[q][n+1]
    d=project(wire,w.DECKS,(83,1,1))
    n=d['projections']
    marks=(C.c_uint64*(2*n))()
    lib().export_marks(marks)
    assert len({(marks[2*i],marks[2*i+1]) for i in range(n)})==n
    active=defaultdict(set)
    for (p,a),(q,b) in w.TIES['trim_edges']:
        i=p*N+a
        k=q*N+b
        group=active[i]|active[k]|{i,k}
        for v in group:active[v]=group
    same={v:{u for u in group if (u-v)%2==0} for v,group in active.items()}
    keys={v:min(g) for v,g in same.items() if len(g)>1}
    coords=sorted(set(keys)|{v+1 for v in keys})
    ix={v:i for i,v in enumerate(coords)}
    m=len(coords)
    actions=[ix[keys[v]] if v in keys else -1 for v in coords]
    assert all(v not in keys or coords[j+1]==v+1 for j,v in enumerate(coords))
    assert {tuple(sorted((v,u))) for v in keys for u in same[v] if v!=u}=={
        (p*N+a+j,q*N+b+j) for p,a,q,b,k in runs(1,2) for j in range(k)}
    native=C.CDLL(str(TMP/'replay.dylib')).reprint
    i=C.c_int
    p=C.c_char_p
    ptr=C.c_void_p
    native.argtypes=[i,p,p,i,i,i,ptr,p,i,ptr,C.c_double,ptr]
    out=(C.c_uint64*7)()
    complete=native(w.DECKS[83][0],bytes(map(len,g)),w.flat(g),d['first'],d['last'],m,
                    (i*m)(*actions),w.flat([divmod(v,N) for v in coords]),n,marks,500,out)
    summary=dict(complete=bool(complete),boundaries=m,actions=len(keys),ways=out[0]+(out[1]<<64),
                 projections=out[2],emissions=out[3],additional_violations_in_extensions=out[4],
                 bars=out[5]+(out[6]<<64),cpu=time.process_time()-t)
    print(summary,flush=True)
    save('full',summary)
    assert complete and summary['ways']==d['ways'] and out[2]==n and out[3]==n*1027
    assert summary['bars']==json.loads((OUT/'count_split.json').read_text())['packets'][-1]['cases'][9]['legal']

if __name__=='__main__':verify_all()
