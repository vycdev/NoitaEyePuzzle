"""Verify an interval representation and extend all partial card names."""
from base import *

# Each tuple gives panel, first raw position, first aligned coordinate, length.
TRACKS=(((2,69,69,24),(0,57,69,17),(1,64,74,19),(1,36,76,17)),
        ((7,72,72,27),(8,70,72,27),(4,67,79,20)))

def coordinates(frame):
    tracks=[]
    occupied=set()
    pairs=set()
    for group in TRACKS:
        blocks=[]
        for p,start,axis,n in group:
            assert (start-axis)%2==0
            v=p*N+start-frame
            assert not occupied.intersection(range(v,v+n+1))
            occupied.update(range(v,v+n+1))
            blocks.append({axis+i:v+i for i in range(n)})
        for a,b in it.combinations(blocks,2):
            pairs.update(tuple(sorted((a[x],b[x]))) for x in a.keys()&b.keys())
        tracks.append(blocks)
    E,P,late=geometry(frame)
    even={(a,b) for a,b in P if (a-b)%2==0 and a%N+frame>=33}
    assert pairs==even
    assert all(max(a%N,b%N)+frame<32 or (a-b)%2!=0 or (a,b) in pairs for a,b in P)
    for a,b in pairs:
        assert (a%N+frame>=33 and b%N+frame>=33)
    return tracks

def extend(z,frame):
    V=flatten(z)
    check={}
    for group in coordinates(frame):
        master={}
        for track in group:
            local={}
            used=set()
            for u,i in track.items():
                if u not in master:continue
                g=V[i]
                if g in local and local[g]!=master[u]:return False
                local[g]=master[u]
                used.add(master[u])
            if len(used)!=len(local):return False
            remaining=iter(sorted(set(range(83))-used))
            for g in range(83):
                if g not in local:local[g]=next(remaining)
            assert len(set(local.values()))==83
            for u,i in track.items():
                x=local[V[i]]
                assert master.setdefault(u,x)==x
                check[i]=x
    return True

def basis(frame):
    # At insertion the earlier track with largest end contains the entire
    # overlap with the union. One map to that track therefore suffices.
    result=[]
    for group in coordinates(frame):
        earlier=[]
        for track in group:
            assert all(min(a)<=min(track) for a in earlier)
            if earlier:
                other=max(earlier,key=max)
                common=track.keys()&other.keys()
                assert common==track.keys()&set().union(*earlier)
                v=min(common)
                a,b=sorted((track[v],other[v]))
                result.append((a//N,a%N,b//N,b%N,len(common)))
            earlier.append(track)
    assert set(result)<=set(runs(frame,2))
    return result

def audit():
    from practice import packets
    t=time.process_time()
    counts=Counter()
    for rows,z,tr,rec in packets():
        stop,frame,inv=rec['cell']
        alt=undo(rows,(stop,frame,1-inv),tr)
        r=rng('track test',*rec['cell'],rec['lang'],rec['rep'])
        for u in (z,alt):
            for mutate in range(6):
                copy=[v[:] for v in u]
                if mutate:
                    group=r.choice(TRACKS)
                    p,a,_,m=r.choice(group)
                    copy[p][a-frame+r.randrange(m)]=r.randrange(83)
                ok=not any(w.conflicts(copy,0,basis(frame)))
                assert ok==extend(copy,frame)==(not any(w.conflicts(copy,0,runs(frame,2))))
                assert ok==(check_slots(copy,geometry(frame)[0]) is not None)
                counts['pass' if ok else 'reject']+=1
    save('tracks',dict(tracks=TRACKS,basis_raw=basis_raw(),tests=counts,cpu=time.process_time()-t))

def basis_raw():
    out=[(p,a+1,q,b+1,n) for p,a,q,b,n in basis(1)]
    assert out==[(p,a+3,q,b+3,n) for p,a,q,b,n in basis(3)]
    return out

if __name__=='__main__':
    print(basis_raw(),flush=True)
    audit()
