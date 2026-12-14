"""A trie replay of the three-piece cover."""
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,time,write,decks,json
from edit_verify import bank
audit=bind(C.CDLL(str(GEN/'pieces_verify.dylib')),'audit_pieces',
           [S,S,I,S,I,P,I,I,I,I,I,P])

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'pieces.json').read_text())
    ws,_=panels()
    data={lang:book(lang)[0] for lang in BOOKS}
    rows={}
    for name,d in decks().items():
        for f,both in ws.items():
            prev=-1 if f==1 else 5
            for side,w in enumerate(both):
                v=bank(d,w,prev)
                for lang,text in data.items():
                    tag=f'{lang}-{name}-c{f}-'+('E4' if side else 'E1')
                    tic=time.monotonic()
                    r=prior['eye'][tag]
                    checked=0
                    for block,row in zip(prior['blocks'],r['cases']):
                        if row is None:
                            assert max(block[1],block[3])>r['bound']
                            continue
                        vals=(H*3)()
                        audit(d,w,prev,text,len(text),v,len(v),*block,vals)
                        assert vals[:]==row,(tag,block,vals[:],row)
                        checked+=1
                    rows[tag]=dict(checked=checked,seconds=time.monotonic()-tic)
                    print(tag,rows[tag],flush=True)
    write('pieces_verify.json',dict(eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
