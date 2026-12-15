"""Equivalent local card names in slot implications after a break."""
from after_break import *

def pieces(labels):
    out=[]
    for _,g in it.groupby(enumerate(sorted(labels)),lambda v:v[1]-v[0]):
        v=[x for _,x in g]
        # Include the previous read at the first boundary, and any read
        # at the terminal boundary. Neither outer move is constrained.
        out.append(range(v[0]-1,v[-1]+2))
    return out

def signature(z,parts):
    keys=[]
    for part in parts:
        code={}
        keys.append(bytes(code.setdefault(z[t],len(code)) for t in part if t in z))
    return tuple(keys)

def symmetry_check():
    r=rng('symmetry')
    tests=0
    for _ in range(100):
        z={160*p+t:r.randrange(7) for p in range(3) for t in range(9)}
        edges=[(1,161),(2,162),(3,163),(161,321),(162,322),(6,326),(7,327)]
        labs=components(edges)
        pairs=set(close(labs))
        runs=implied(edges)
        # Compare on boundary vertices independently. Use disjoint card
        # intervals here so their collars do not share an emitted card.
        e=outcome(z,edges,labs,pairs,runs)
        z2={}
        for p in range(3):
            perm=r.sample(range(7),7)
            alt=r.sample(range(7),7)
            # Preserve the double test in the gap between collars.
            old=alt.index(perm[z[p*160+4]])
            a=z[p*160+4]
            alt[old],alt[a]=alt[a],alt[old]
            z2.update({p*160+t:(perm if t<5 else alt)[z[p*160+t]] for t in range(9)})
        assert signature(z,pieces(labs))==signature(z2,pieces(labs))
        assert e==outcome(z2,edges,labs,pairs,runs)
        tests+=1
    return tests

def calc(profile,ref,data,aliases,classify=outcome):
    tag,k,idx,spans,edges=profile
    rows,decks=data[tag]
    cell=CELLS[idx]
    groups=components(edges)
    pairs=set(close(groups))
    implied_spans=implied(edges)
    for label,i in aliases[k]:
        alt=EDGES[:i]+EDGES[i+1:] if label=='pair' else [e for e in EDGES if i not in e]
        assert pairs==set(close(components(alt)))
    parts=pieces(groups)
    stop,frame,inv=cell
    g=body(rows,frame)
    ranges=[(p,a-frame,q,b-frame,n) for p,a,q,b,n in spans]
    full=masks(stop,inv,max(map(len,g)))
    table=[[row.index(i) for i in range(83)] for row in full]
    # Only begin/end vertices touched by an equation need card names.
    active={v for part in parts for v in part if 33<=v%160<=104 and v%160<len(rows[v//160])}
    encode=[(v,v%160-33,rows[v//160][v%160]) for v in active]
    seen=set()
    counts=Counter()
    weights=Counter()
    cache={}
    for tr,weight in projections(rows,decks,cell,spans=ranges):
        assert tr not in seen and len(tr)==72
        seen.add(tr)
        z={v:table[tr[t]][glyph] for v,t,glyph in encode}
        key=signature(z,parts)
        if key not in cache:
            cache[key]=classify(internal_region(rows,cell,tr),edges,groups,pairs,implied_spans)
        s=cache[key]
        assert s!='run conflict'
        counts[s]+=1
        weights[s]+=weight
    assert sum(weights.values())==ref['ways']
    if 'states' in ref:assert counts==ref['states'] and weights==ref['multiplicities']
    return dict(tag=tag,group=k,cell=idx,states=counts,multiplicities=weights,classes=len(cache))

if __name__=='__main__':
    data={name:(r,d) for name,r,d in packets()}
    work=profiles()
    checks=symmetry_check()
    signal.signal(signal.SIGPROF,halt)
    runs=[]
    old=json.loads((OUT/'after_break.json').read_text())
    aliases=json.loads((OUT/'breaks_events.json').read_text())['index']
    for orig in old:
        eye=orig['eye']
        tic=time.process_time()
        todo=[p for p in work if (p[0]=='eyes')==eye]
        rec=[]
        assert len(orig['records'])==len(todo)
        for profile,ref in zip(todo,orig['records']):
            assert profile[:3]==(ref['tag'],ref['group'],ref['cell'])
            left=300-(time.process_time()-tic)
            if left<.5:break
            signal.setitimer(signal.ITIMER_PROF,left)
            try:obj=calc(profile,ref,data,aliases)
            except Expired:break
            finally:signal.setitimer(signal.ITIMER_PROF,0)
            rec.append(obj)
            print(obj['tag'],obj['group'],obj['cell'],obj['classes'],obj['states'],round(time.process_time()-tic,2),flush=True)
        runs.append(dict(eye=eye,cpu=time.process_time()-tic,records=rec))
    dump('orbits.json',dict(runs=runs,checks=checks))
