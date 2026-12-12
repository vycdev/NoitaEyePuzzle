"""Interval test in reset coordinates for all agreeing trajectories."""
from replay import evaluate, np, OUT, t, perf_counter, packet, combinations, Counter
from transfer import intervals

EXCHANGES=np.array(list(combinations(range(83),2)))


def powers(b):
    pos=np.broadcast_to(np.arange(83,dtype=np.uint8),b.shape)
    result=[pos]
    for _ in range(26):
        pos=np.take_along_axis(b,pos,axis=-1)
        result.append(pos)
    return np.array(result)


def grade(index):
    p,key=packet(index)
    st,src,rows,keep,ids=evaluate(p,key,True,True)
    base=np.array(p['menu'][key['index']],dtype=np.uint8)
    r=np.array([key['bank'][t.w.LETTERS.index(chr(x))] for x in src])
    ex=EXCHANGES[ids]
    bs=np.tile(base,(len(rows),1))
    seq=np.arange(len(rows))
    bs[seq,ex[:,0]]=base[ex[:,1]]
    bs[seq,ex[:,1]]=base[ex[:,0]]
    ref=powers(base)
    calc=powers(bs)
    same=np.all(calc[:,:,0]==ref[:,None,0],axis=0)
    sel=np.flatnonzero(same)
    spans=intervals(src)
    end_pairs=[(g[0],g[-1]) for g in spans]
    bad=np.array([rows[:,i]!=rows[:,j] for i,j in end_pairs])
    endpoints=bad.any(axis=0)
    same_clock=np.zeros(len(rows),bool)
    repeats=np.zeros(len(rows),bool)
    touched=np.zeros(len(sel),bool)
    counts=Counter()
    examples={}
    for i,j in combinations(range(225),2):
        if src[i]!=src[j]:
            continue
        if i%25>j%25:
            i,j=j,i
        a,b=i%25+2,j%25+2
        diff=rows[:,i]!=rows[:,j]
        if a==b:
            same_clock|=diff
        repeats|=diff
        z=ref[a,r[i]]
        expect=calc[b-a,sel,z]!=ref[b,r[i]]
        assert np.array_equal(expect,diff[sel])
        counts['compared']+=len(sel)
        if a==b:
            assert not expect.any()
            continue
        hit=np.isin(ex[sel],ref[a:b,r[i]]).any(axis=1)
        assert not (expect&~hit).any()
        counts['crossings']+=int(hit.sum())
        counts['returns']+=int((hit&~expect).sum())
        if (i,j) in end_pairs:
            touched|=hit
    assert not (repeats[sel]&~touched).any()
    assert not (keep&repeats).any()
    strata={}
    for name,mask in [('same',same),('other',~same)]:
        flags=dict(pair=mask,six=bad[:6].any(axis=0),nine=bad[:9].any(axis=0),
                   endpoints=endpoints,repeats=repeats,full=~keep,coindexed=same_clock,
                   missed_repeat=repeats&~endpoints,collision=~keep&~repeats)
        strata[name]={k:int((v&mask).sum()) for k,v in flags.items()}
        for reason in ('missed_repeat','collision'):
            q=np.flatnonzero(flags[reason]&mask)
            if not len(q):
                continue
            u=int(q[0])
            i,j=next((i,j) for i,j in combinations(range(225),2)
                     if (src[i]==src[j])==(reason=='missed_repeat') and
                     (src[i]==src[j])!=(rows[u,i]==rows[u,j]))
            examples[name+'_'+reason]=dict(exchange=ex[u].tolist(),cells=[i,j],
                letters=''.join(chr(src[k]) for k in (i,j)),sites=rows[u,[i,j]].tolist())
    return dict(rune=p['rune'],**strata,counts=counts,examples=examples)


if __name__=='__main__':
    start=perf_counter()
    records=[]
    for which in ['train','test']:
        for row in t.load(OUT/(which+'.json'))['records']:
            d=grade(row['index'])
            assert d['same']['full']+d['other']['full']==row['D']
            records.append(d)
            print(d['rune'],d['same']['full'],d['other']['full'],flush=True)
    t.save(OUT/'endpoint.json',dict(records=records,seconds=perf_counter()-start))
