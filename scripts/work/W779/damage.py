"""Private per-panel minima, including one rank substitution."""
from common import *

dll=ct.CDLL(str(GEN/'damage.dylib'))
dll.damage.argtypes=[I,I,I,B8,B8,B8,I,B8,I32]


def minima(rows,maps,bank):
    y=arr(rows)
    h,m=maps[0].shape
    result=np.empty((len(bank),m,2),'i4')
    assert dll.damage(m,h,len(y),*maps,y,len(bank),bank,result)==0
    return result


def tiny():
    counts=Counter()
    for m,h in [(3,5),(4,4),(5,4)]:
        rr=rng(f'tiny-damage/{m}')
        f=arr([rr.sample(range(m),m) for _ in range(h)])
        pair=f,arr(f.argsort(axis=1))
        keys=arr([[rr.randrange(m) for _ in range(h)] for _ in range(5)])
        packets=list(product(range(m),repeat=h))
        got={y:minima(y,pair,keys) for y in packets}
        for y in packets:
            zero=support([y],pair,keys,2)[:,:,0]
            assert np.array_equal(got[y][:,:,0],zero)
            altered=[got[y[:i]+(v,)+y[i+1:]][:,:,0] for i,v in product(range(h),range(m))]
            expected=np.min(altered,axis=0)
            assert np.array_equal(got[y][:,:,1],expected)
            counts['checks']+=zero.size
            counts['improved']+=int((zero>expected).sum())
    return dict(counts)


def plants(mask):
    rr=rng('private')
    n=0
    for lang,book in enumerate(books()):
        for maps in mask.values():
            for i,key in enumerate(keybank()[::8]):
                L=rr.randrange(96,H+1)
                a=rr.randrange(len(book)-L+1)
                text=book[a:a+L]
                x=dict(zip(K.ALPHA[lang],rr.sample(range(82),len(K.ALPHA[lang]))))
                seq=ranks(text,x,key,maps[0])
                t=rr.choice([j for j,c in enumerate(text) if (c==' ')==(i%2==0)])
                seq[t]=ranks(text[:t]+('A' if text[t]==' ' else ' '),x,key,maps[0])[-1]
                data=minima(seq,maps,arr([key]))
                assert data[0,x[' '],1]<=len(x)
                n+=1
    return n


def packet(wires,decks,mask):
    bank=keybank()
    low=np.full((2,9,2),83)
    by_packet={}
    for label,deck,frame,rows,maps in packets(wires,decks,mask):
        if rows is None:
            continue
        by_packet[label]=[]
        for p,row in enumerate(rows):
            x=minima(row,maps,bank)
            a=np.stack([a.min(axis=(0,1)) for a in [x[:8],x[8:]]])
            by_packet[label].append(a.tolist())
            low[:,p]=np.minimum(low[:,p],a)
    return dict(minima=low.tolist(),joint_min=low.min(axis=0).tolist()),by_packet


if __name__=='__main__':
    t0=time.process_time()
    wires,decks=init()
    mask=masks()
    if sys.argv[1]=='controls':
        controls=dict(tiny=tiny(),plants=plants(mask))
        controls['cpu']=time.process_time()-t0
        print(controls,flush=True)
        t0=time.process_time()
        cases={}
        for name,w,d in nulls(wires,decks):
            if name[0]=='N':
                break
            cases[name],_=packet(w,d,mask)
            print(name,time.process_time()-t0,flush=True)
        controls['nulls']=cases
        controls['null_cpu']=time.process_time()-t0
        save('private_controls.json',controls)
        sys.exit()
    assert sys.argv[1]=='eyes' and (OUT/'private_controls.json').exists()
    assert (OUT/'eyes.json').exists()
    t0=time.process_time()
    result,detail=packet(wires,decks,mask)
    print(result)
    save('private.json',dict(cpu=time.process_time()-t0,detail=detail,**result))
