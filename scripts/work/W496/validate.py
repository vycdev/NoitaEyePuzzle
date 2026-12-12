"""Fresh validation on I-XXIV. All three designs specified before drawing."""
from replay import BIN, subprocess
import transfer as tr
from transfer import OUT, t, Random, np, Counter, perf_counter, kills, intervals, ORDER, lru_cache


def designs(s,seed):
    sizes=Counter(i//25 for i in s)
    rng=Random(seed)
    menu=[sorted(s)]
    for _ in range(999):
        cells=[x for j in range(9) for x in rng.sample(range(25*j,25*j+25),sizes[j])]
        menu.append(sorted(cells))
    return b''.join(bytes([len(c)]+c) for c in menu)


def evaluate_fixed(src,rows,s,design):
    raw=subprocess.check_output([BIN.with_name('nulls')],input=design+src.tobytes()+rows.tobytes())
    scores=np.frombuffer(raw,np.int32)
    assert len(scores)==1000 and scores[0]==kills(src,rows,s)
    return scores


def main():
    start=perf_counter()
    tr.RUNES=t.w.book_runes('XXIV')
    assert len(tr.RUNES)==24
    subsets=[ORDER[:49],t.load(OUT/'minimal.json')['results']['train']['cells']]
    menus=[designs(s,4965+i) for i,s in enumerate(subsets)]
    fixed=np.zeros((2,1000),dtype=np.int64)
    r1,r2=Random(4967),Random(4968)
    random=np.zeros((2,999),dtype=np.int64)
    records=[]
    for i in range(24):
        for j in range(20):
            p=497000+i*20+j
            st,src,rows=tr.make(i,p,p,True)
            values=[]
            for a,s in enumerate(subsets):
                scores=evaluate_fixed(src,rows,s,menus[a])
                fixed[a]+=scores
                values.append(int(scores[0]))
            spans=intervals(src)
            k=min(9,len(spans))
            @lru_cache(None)
            def err(a,b):
                assert src[a]==src[b]
                return int.from_bytes(np.packbits(rows[:,a]!=rows[:,b]),'big')
            mismatches=np.zeros(len(rows),int)
            aggregate=0
            pairs=[]
            for g in spans[:k]:
                a,b=g[0],g[-1]
                pairs.append([a,b])
                mismatches+=rows[:,a]!=rows[:,b]
                aggregate|=err(a,b)
            assert int((mismatches>0).sum())==aggregate.bit_count()
            flips=[int(((mismatches==1)&(rows[:,a]!=rows[:,b])).sum()) for a,b in pairs]
            for z in range(999):
                u=v=0
                for g in r1.sample(spans,k):
                    u|=err(g[0],g[-1])
                for g in spans[:k]:
                    u1,u2=sorted(r2.sample(g,2))
                    v|=err(u1,u2)
                random[0,z]+=u.bit_count()
                random[1,z]+=v.bit_count()
            records.append(dict(p=p,D=len(rows),full=st['legal'],prefix=values[0],
                                minimum=values[1],nine=aggregate.bit_count(),wrong=flips,
                                baseline=kills(src,rows,ORDER[:12]),pairs=pairs))
        print(tr.RUNES[i][0],flush=True)
    t.save(OUT/'validate.json',dict(records=records,subsets=subsets,fixed=fixed.tolist(),
             random=random.tolist(),seconds=perf_counter()-start))


if __name__=='__main__':
    main()
