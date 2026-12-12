"""Second score implementation. Packet-by-packet histograms of first failures."""
from design import *
from plants import trie

def endpoints(src):
    groups=[]
    for c in set(src):
        cells=[i for i in range(225) if src[i]==c]
        left=min(cells,key=lambda x:(x%25,x))
        right=min(cells,key=lambda x:(-(x%25),x))
        if left%25<right%25:
            groups.append((left,right))
    return sorted(groups,key=lambda g:(g[0]%25-g[1]%25,tuple(sorted(g))))[:9]

def audit(split):
    start=perf_counter()
    fixed=t.load(OUT/'freeze.json')
    report=t.load(OUT/f'{split}_report.json')
    rec=t.load(OUT/f'{split}_packet.json')
    xs,ys=load(split)
    reps=[25*trie[i%25][i//25]+i%25 for i in range(225)]
    forced={tuple(sorted((reps[25*i+d],reps[25*j+d]))) for (i,j),d in depths.items()}
    checks=sorted(set(combinations(sorted(set(reps)),2))-forced)
    assert checks==pairs
    left,right=np.array(checks).T
    same=xs[:,left]==xs[:,right]
    majority=np.array(fixed['same_counts'])>120
    if split=='train':
        assert np.array_equal(same.sum(0),fixed['same_counts'])
    assert majority.tolist()==fixed['majority']
    eligible_sign=same.sum(0)>120
    eligible=np.abs(same.sum(0)-120)>=108
    total=np.zeros(len(checks),int)
    restricted=total.copy()
    scores={name:np.zeros((3,len(menu)),int) for name,menu in fixed['designs'].items()}
    objectives={name:np.zeros((9,len(checks)),int) for name in scores}
    oracle=0
    for i,(src,rows) in enumerate(zip(xs,ys)):
        assert np.array_equal(src,src[reps]) and np.array_equal(rows,rows[:,reps])
        ep=endpoints(src)
        assert [list(x) for x in ep]==rec[i]['ends']
        hits=sum(any(row[x]!=row[y] for x,y in ep) for row in rows)
        assert hits==rec[i]['oracle']
        oracle+=hits
        # Discrepancy on every edge as XOR of the two partition graphs.
        err=np.logical_xor(rows[:,left]==rows[:,right],same[i])
        counts=err.sum(0)
        total+=counts
        restricted+=counts*eligible*(eligible_sign==same[i])
        for name,menu in fixed['designs'].items():
            m=np.array(menu)
            errors=same[i]!=majority
            good=errors[m].sum(1)==0
            # Integer candidate sets combined by scalar OR.
            ids=set(m.ravel())
            bits={k:int.from_bytes(np.packbits(err[:,k]),'big') for k in ids}
            killed=[]
            for design in menu:
                hit=0
                for k in design:hit|=bits[k]
                killed.append(hit.bit_count())
            scores[name]+=np.array([good,good*killed,killed],int)
            choice=m[0]
            failed=np.flatnonzero(errors[choice]).tolist()
            assert failed==rec[i][name]['wrong']
            rank=np.argmax(np.column_stack((err[:,choice],np.ones(len(rows),bool))),axis=1)
            assert np.bincount(rank,minlength=10).cumsum()[:9].tolist()==rec[i][name]['prefix']
            if split=='train':
                limit=failed[0]+1 if name=='penalized' and failed else 9
                # Gain for any new question after j fixed answers equals
                # discrepancies among rows whose first failure is at j or later.
                remaining=counts.copy()
                for j in range(limit):
                    values=remaining+(rank<j).sum()
                    if name=='penalized':values[errors]=0
                    objectives[name][j]+=values
                    remaining-=err[rank==j].sum(0)
    assert oracle==report['oracle']
    for name,value in scores.items():
        saved=t.load(OUT/f'{split}_{name}.json')
        assert [saved[k] for k in ('truths','predicted','truthful')]==value.tolist()
        if split=='train':
            for j,trace in enumerate(fixed['traces'][name]):
                z=objectives[name][j]
                z[fixed['designs'][name][0][:j]]=-1
                assert z.argmax()==trace['k'] and z.max()==trace['objective']
                assert (z==z.max()).sum()==trace['ties']
    bound=report['bound'] if split=='test' else t.load(OUT/'train_bound.json')['summary']
    for name,vec in [('truth',total),('pred',restricted)]:
        assert sum(sorted(vec)[-9:])==bound[name]['bound']
        assert all(vec[k]==v for k,v in bound[name]['top9'])
    np.savez(TMP/f'{split}_counts.npz',total=total,restricted=restricted)
    receipt=dict(oracle=oracle,packet_edges=len(ys)*len(checks),designs=sum(len(m) for m in fixed['designs'].values()),
                 greedy_rounds=18 if split=='train' else 0,seconds=perf_counter()-start)
    t.save(OUT/f'{split}_check.json',receipt)
    print(receipt)
if __name__=='__main__':audit(sys.argv[1])
