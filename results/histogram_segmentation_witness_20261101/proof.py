"""Finite arithmetic certificate for the stated sparse partitions, not a scanner."""
from itertools import combinations

def certificate(entry):
    P={0,1,2,30,60,61,62}; k=entry['swap'][1]; rows=[]
    union=[[0,1,-60,60,88],[0,1,0,0,88],[0,1,60,0,28]]
    edges=sorted([[[0,p],[1,p]] for p in range(88)]+[[[0,p],[1,p-60]] for p in range(60,88)]+[[[0,p],[1,p+60]] for p in range(28)])
    comps=sorted([[[0,p],[0,p+60],[1,p],[1,p+60]] for p in range(28)]+[[[0,p],[1,p]] for p in range(28,60)])
    G=dict(lengths=[88,88],cuts=[0,0],unions=union,edges=edges,components=comps)
    expected=[]
    for side,bs in enumerate(entry['sides']):
        a,b=bs
        repeats=lambda body:[[p,q] for p,q in combinations(range(88),2) if body[p]==body[q]]
        ar,br=repeats(a),repeats(b)
        assert ar==[[p,p+24] for p in sorted(P)]
        Q={p for p,q in br if q-p==24}
        assert Q==(P if side==0 else P-{30})
        assert sorted(q-p for p,q in br)==([24]*7 if side==0 else [24]*6+[k-30])
        offsets=[]
        for d in range(-87,88):
            matches=sorted(p for p in P if p+d in Q)
            row=dict(offset=d,matched_starts=matches,at_least3=len(matches)>=3,blocked_triples=[])
            if d in (-1,1):
                for triple in combinations(matches,3):
                    s,t=min(triple),max(triple)+25
                    u,v=(2,26) if d==1 else (3,27)
                    assert s<=u<v<t
                    assert (a[u]==a[v])!=(b[u+d]==b[v+d])
                    row['blocked_triples'].append(dict(triple=triple,minimal_span=[s,t],positions=[u,v],target_positions=[u+d,v+d],kind='forward' if d==1 else 'inverse'))
            offsets.append(row)
        assert [r['offset'] for r in offsets if r['at_least3']]==[-60,-1,0,1,60]
        zero_conflicts=[[p,q] for p,q in combinations(range(88),2) if (a[p]==a[q])!=(b[p]==b[q])]
        assert zero_conflicts==([] if side==0 else [[30,54],[30,k]])
        bounds=[[0,1,-60,60,88],[0,1,0,0,88],[0,1,60,0,28]] if side==0 else [[0,1,-60,60,88],[0,1,0,0,54],[0,1,0,31,88],[0,1,60,0,28]]
        windows=[]; stats=[]
        for w in bounds:
            i,j,d,s,t=w; rel=set(zip(a[s:t],b[s+d:t+d]))
            assert len(rel)==len({x for x,y in rel})==len({y for x,y in rel})
            literal=sum(a[p]==b[p+d] for p in range(s,t)); richness=t-s-len(rel)
            assert t-s>=24 and richness>=3 and literal==0
            windows.append(w+[[list(x) for x in sorted(rel)]])
            stats.append(dict(bounds=w,length=t-s,richness=richness,literals=literal))
        closures=[] if side==0 else [[bounds[1],bounds[2],[31,54]]]
        expected.append(dict(bodies=bs,windows=windows,G=G,raw_closures=closures,merged_closures=[],status='EXACT'))
        rows.append(dict(side=side,source_repeat_pairs=ar,target_repeat_pairs=br,Q24=sorted(Q),all_overlap_offsets=offsets,zero_discordant_pairs=zero_conflicts,window_statistics=stats))
    return dict(id=entry['id'],swap=entry['swap'],patterns=rows,expected_packets=expected,
                quantification='For each stated equality partition, all injective class namings independently per body, every integer offset and interval. Richness>=3/bijection implies d in{-60,0,60}; actual fixed labels additionally certify cuts/literals/maps/fullG.')
