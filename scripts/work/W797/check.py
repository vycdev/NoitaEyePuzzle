"""Reconcile both traversals, then extract only the possible one-break cases."""
from common import *
from qualify import old,geometry,math_checks
from collections import Counter

def plus(a,b):
    return [x+y for x,y in zip(a,b)]

def scan_receipts():
    info=read('paired')
    assert info['codes']==[0,0] and info['elapsed']<=3900
    assert old()==read('controls')['old']
    assert geometry()==read('controls')['spans']
    math_checks()
    forward,reverse=map(read,ROUTES)
    assert forward['inputs']==reverse['inputs']
    assert forward['order']==reverse['order']==ORDER
    assert forward['cells']==reverse['cells']==list(CELLS)
    assert [forward['block'],reverse['block']]==list(BLOCK)
    chunks=forward['chunks']
    assert chunks==reverse['chunks'][::-1] and len(chunks)==len(CHUNKS)
    assert [x['index'] for x in chunks]==list(range(len(chunks)))
    counts=[[0]*32 for _ in range(4)]
    union=[Counter() for _ in CELLS]
    manifest=[]
    start=L
    selected=[]
    for k,data in enumerate(chunks):
        lo,hi=data['left'],data['right']
        assert lo==start and hi==min(N,lo+WIDTH)
        start=hi
        raw=(TMP/'forward'/f'{k}.bin').read_bytes()
        assert raw==(TMP/'reverse'/f'{k}.bin').read_bytes()
        assert data['sha256']==signature(raw) and data['bytes']==len(raw)
        compare=[[0]*32 for _ in range(4)]
        last=-1
        for word in decode(raw):
            h,cell,flags=word>>5,(word>>3)&3,word&7
            assert lo<=h<hi and (word>>3)>last and flags in (1,2,3,5,6,7)
            last=word>>3
            union[cell][flags]+=1
            q=compare[cell]
            if flags>=3:
                selected.append(word)
            if flags&1:
                q[1]+=1
                q[17]+=h
                if flags&2:
                    q[2]+=1
                    q[18]+=h
                    if flags==7:
                        q[3]+=1
                        q[19]+=h
        for i,row in enumerate(data['counts']):
            assert row[0]==hi-lo and row[16]==sum_interval(lo,hi)
            assert row[1:4]==compare[i][1:4] and row[17:20]==compare[i][17:20]
            for j in range(1,16):
                assert row[j]<=row[j-1] and row[j+16]<=row[j+15]
                assert sum_interval(lo,lo+row[j])<=row[j+16]<=sum_interval(hi-row[j],hi)
            counts[i]=plus(counts[i],row)
        manifest.append((k,len(raw),signature(raw)))
    assert start==N
    merged=[]
    for q,r in zip(counts,old()['eyes']):
        assert q[0]==N-L and q[16]==sum_interval(L,N)
        m=plus(q[:16],r[:16])+[sum_interval(0,N)]+plus(q[17:],r[16:]+[0]*13)
        assert m[0]==N and not any(r[3:16])
        merged.append(m)
    blob=encode(selected)
    (TMP/'selected.bin').write_bytes(blob)
    return dict(cells=CELLS,order=ORDER,chunks=len(manifest),last_size=N-CHUNKS[-1][0],
                bytes_per_route=sum(x[1] for x in manifest),new=counts,complete=merged,
                union=union,selected=[len(blob),signature(blob)])

def boundary_checks():
    # Check endpoints from the chunk receipts with an independent Python
    # read of the wire and the full physical rule. No old-eye rescan.
    wires=f.inputs()
    yy=pair_ranks(wires,f.DECKS,1)
    records=[]
    for k in (0,len(CHUNKS)-1):
        a,b=CHUNKS[k]
        seen=decode((TMP/'forward'/f'{k}.bin').read_bytes())
        for h in (a,b-1):
            want=[]
            for cell in range(4):
                B=f.DECKS[9 if cell<2 else 82]
                slots,flags=local_maps(yy[cell//2],h,cell%2)
                if any(flags[:2]):
                    want.append(flags_word(h,cell,flags))
                replay=[]
                for stop,start,d in aliases(cell,h):
                    masks=list(f.mask_rows(stop,d,82,cell%2,max(map(len,wires))-start))
                    z=physical(B,start,wires,masks)
                    assert all(B[x]==z[p][j-start] for p,row in enumerate(slots)
                               for j,x in enumerate(row) if x is not None)
                    exact=full_maps(z,start)
                    assert all(not e or u for e,u in zip(exact,flags))
                    replay.append([stop,start,d,sum(exact)])
                records.append([h,cell,sum(flags),flags[:3],replay])
            assert want==[w for w in seen if w>>5==h]
    return records

if __name__=='__main__':
    tic=time.monotonic()
    report=scan_receipts()
    report['endpoints']=boundary_checks()
    report['seconds']=time.monotonic()-tic
    dump('coverage',report)
    for k in ('new','complete','union','selected','seconds'):
        print(k,report[k])
