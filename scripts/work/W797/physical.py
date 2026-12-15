"""Complete literal inversion at every phase passing both long stretches."""
from common import *
from robust import selected,Literal
from collections import Counter

def replay():
    tic=time.monotonic()
    wire=f.inputs()
    words=[word for word in selected() if word&3==3]
    records=[]
    survivors=[]
    for cell,key in enumerate(CELLS):
        B=f.DECKS[9 if cell<2 else 82]
        mode=cell%2
        literal=Literal(B,wire)
        yy=f.physical_rank(B,wire)
        n=aliases_checked=letters=holes=0
        per=Counter()
        exact_pairs=[]
        local_passes=[]
        local_hist=Counter()
        exact_hist=Counter()
        for w in words:
            if w>>3&3!=cell:continue
            h=w>>5
            n+=1
            slots,flags=local_maps(yy,h,mode)
            slow=literal.read(h,mode)
            assert all((x if x is not None else 255)==slow[p*160+c]
                       for p,row in enumerate(slots) for c,x in enumerate(row) if c<=104)
            assert flags_word(h,cell,flags)==w
            assert all(flags[:2])
            mask=sum(int(x)<<i for i,x in enumerate(flags))
            local_passes.append([h,mask])
            local_hist[mask]+=1
            holes+=sum(slots[p][a+j] is None or slots[q][b+j] is None
                       for p,a,q,b,k in SEQ[:2] for j in range(k))
            true_masks=set()
            for stop,start,d in aliases(cell,h):
                masks=list(f.mask_rows(stop,d,82,mode,max(map(len,wire))-start))
                z=physical(B,start,wire,masks)
                assert z==f.undo(B,start,[row[start:] for row in wire],82,masks)
                assert all(B[x]==z[p][j-start] for p,row in enumerate(slots)
                           for j,x in enumerate(row) if x is not None)
                exact=full_maps(z,start)
                assert all(not e or g for e,g in zip(exact,flags))
                conflicts=f.conflicts(z,start,SEQ)
                assert exact==[x==y==0 for x,y in zip(conflicts[::2],conflicts[1::2])]
                exact_mask=sum(int(x)<<i for i,x in enumerate(exact))
                true_masks.add(exact_mask)
                per[f'{stop}/{start}']+=int(all(exact[:2]))
                if all(flags):
                    survivors.append(dict(h=h,cell=key,stop=stop,frame=start,
                                          delay=d,exact=exact,internal_sha=signature(f.flat(z))))
                aliases_checked+=1
                letters+=sum(map(len,z))
            for m in true_masks:
                exact_hist[m]+=1
            if any(m&3==3 for m in true_masks):
                exact_pairs.append([h,sorted(true_masks)])
        assert n==read('coverage')['new'][cell][2]
        r=dict(cell=key,phases=n,aliases=aliases_checked,letters=letters,
               skipped_in_pair=holes,exact_pairs=len(exact_pairs),per=per,
               distinct_masks_total=sum(exact_hist.values()),
               plus_third=[sum(any(m&3==3 and (m>>j)&1 for m in ms)
                               for h,ms in exact_pairs) for j in range(2,15)])
        records.append(r)
        dump('literal'+str(cell),dict(local=local_passes,exact=exact_pairs,
                                      local_hist=local_hist,exact_hist=exact_hist))
        print(r,flush=True)
    dump('physical',dict(records=records,survivors=survivors,seconds=time.monotonic()-tic))

if __name__=='__main__':
    replay()
