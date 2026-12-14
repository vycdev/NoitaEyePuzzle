"""Match physical visit masks and the ordered array of all loss bounds."""
from common import C,GEN,OUT,P,S,I,bind,BOOKS,book,panels,time,write,decks,digest,json

lib=C.CDLL(str(GEN/'masks_verify.dylib'))
physical=bind(lib,'physical',[S,S,I,I,I,P],I)
histogram=bind(lib,'histogram',[P,I,S,I,I,P])

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'masks.json').read_text())
    ws,_=panels()
    src={lang:book(lang)[0] for lang in BOOKS}
    count=0
    hashes=[]
    for name,d in decks().items():
        for f,wires in ws.items():
            for panel,w in zip(('E1','E4'),wires):
                key=f'{name}-c{f}-{panel}'
                t0=time.monotonic()
                for r in prior['eye'][key]:
                    k=r['k']
                    v=(C.c_uint64*100000)()
                    n=physical(d,w,k,-1 if f==1 else 5,len(v),v)
                    assert n<=len(v)
                    t=digest(b''.join(x.to_bytes(8,'little') for x in v[:n]))
                    assert t==r['mask_sha']
                    hashes.append(t)
                    for lang,text in src.items():
                        totals=(C.c_ubyte*(len(text)-63))()
                        histogram(v,n,text,len(totals),k,totals)
                        h=digest(bytes(totals))
                        assert h==r[lang]['sha']
                        hashes.append(h)
                        count+=len(totals)
                print(key,count,round(time.monotonic()-t0,3),flush=True)
    write('masks_verify.json',dict(decisions=count,hashes_checked=len(hashes),
        joint_sha=digest(''.join(hashes).encode()),seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
