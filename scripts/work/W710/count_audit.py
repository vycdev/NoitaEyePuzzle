"""Check every surviving histogram pair against Hall's condition."""
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,time,write,decks,json,digest
from counts import physical

verify=bind(C.CDLL(str(GEN/'count_audit.dylib')),'count_replay',[S,I,I,S,S,I,P])

def main():
    start=time.monotonic()
    p=json.loads((OUT/'counts.json').read_text())
    j=json.loads((OUT/'counts_join.json').read_text())
    q=json.loads((OUT/'free_spaces.json').read_text())
    ws,_=panels()
    data={lang:book(lang)[0] for lang in BOOKS}
    rows={}
    for name,d in decks().items():
        for f,both in ws.items():
            tag=f'{name}-c{f}'
            x,y=[physical(d,w,5 if f==3 else -1) for w in both]
            assert digest(x+y)==p['eye'][tag]['capacity_sha']
            for lang,text in data.items():
                tic=time.monotonic()
                key=lang+'-'+tag
                sp=len(BOOKS[lang][1])
                a=(H*64)()
                b=(H*64)()
                verify(text,len(text),sp,x,y,0,a)
                for t,k in enumerate(['left','right']):
                    one=p['eye'][tag]['local'][lang][k]
                    assert [a[16*t],a[16*t+8]]==[one['under_max'],one['kept']]
                assert a[32:34]==[j['eye'][key][k] for k in ('nonempty','matched')]
                src=text.replace(bytes([sp]),b'')
                verify(src,len(src),sp,x,y,1,b)
                for t,row in enumerate(q['eye'][key]['local']):
                    off=16*t
                    n=len(row['max_only'])
                    assert b[off:off+n]==row['max_only']
                    assert b[off+8:off+8+n]==row['matching']
                assert b[32:34]==[q['eye'][key]['joint'][k] for k in ('nonempty','kept')]
                assert b[32]==sum(b[33:]) and b[32]<=2000000
                rows[key]=dict(nonempty=b[32],matched=b[33],first_hall_failure_by_size={
                    t:b[33+t] for t in range(1,30) if b[33+t]},seconds=time.monotonic()-tic)
                print(key,rows[key],flush=True)
    write('count_audit.json',dict(eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
