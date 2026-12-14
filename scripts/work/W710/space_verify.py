"""Compare the ordered surviving (offset, space mask) lists. Never store their contents."""
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,time,write,decks,digest,json
from masks_verify import physical

verify=bind(C.CDLL(str(GEN/'space_verify.dylib')),'audit_spaces',[S,I,S,S,I,I,P,I,I,P,P],I)
def main():
    start=time.monotonic()
    ws,_=panels()
    report={}
    for lang in BOOKS:
        text,_=book(lang)
        sp=len(BOOKS[lang][1])
        src=text.replace(bytes([sp]),b'')
        for name,d in decks().items():
            for f,wires in ws.items():
                prev=-1 if f==1 else 5
                key=f'{lang}-{name}-c{f}'
                tic=time.monotonic()
                cases=report[key]=[]
                for w in wires:
                    buf=(C.c_uint64*1000000)()
                    masks=(C.c_uint64*100000)()
                    m=physical(d,w,32,prev,len(masks),masks)
                    assert 0<m<=len(masks)
                    stats=(H*2)()
                    n=verify(d,prev,w,src,len(src),sp,masks,m,len(buf),buf,stats)
                    assert n>=0
                    cases.append(dict(total=stats[0],exact_trials=stats[1],hits=n,sha=digest(bytes(buf)[:8*n])))
                print(key,[r['hits'] for r in cases],time.monotonic()-tic,flush=True)
    write('space_verify.json',dict(eye=report,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
