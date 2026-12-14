"""Regenerate packets and check every local failure with explicit moving tapes."""
from common import C,GEN,OUT,S,I,H,bind,panels,BOOKS,book,decks,random,digest,time,json,write

def regen():
    base=decks()
    ans=[base]
    rng=random.Random(710)
    for rep in range(199):
        seq=list(range(74))
        # Fisher-Yates with the same random bits as shuffle, then assign numeric ranks.
        for j in range(73,0,-1):
            k=rng.randrange(j+1)
            seq[j],seq[k]=seq[k],seq[j]
        rank={v:i for i,v in enumerate(seq)}
        new={}
        for tag,d in base.items():
            free=sorted(set(range(74))-{d.index(5),d.index(66)})
            m=dict(zip(free,sorted(free,key=rank.get)))
            new[tag]=bytes(d[m.get(i,i)] for i in range(83))
        ans.append(new)
    return ans

def main():
    start=time.monotonic()
    audit=bind(C.CDLL(str(GEN/'replay.dylib')),'audit',[S,S,I,S,I,C.POINTER(H)])
    primary=json.loads((OUT/'primary.json').read_text())
    ds=regen()
    assert digest(b''.join(d for p in ds for d in p.values()))==primary['inputs']['decks_sha256']
    ws,_=panels()
    checked=0
    cases={}
    for lang in BOOKS:
        text,_=book(lang)
        for tag in ('D9','D'):
            for frame,both in ws.items():
                label=f'{lang}-{tag}-c{frame}'
                start_case=time.monotonic()
                hist=[]
                for p,d in enumerate(ds):
                    row=[]
                    for side,w in enumerate(both):
                        h=(H*65)()
                        audit(d[tag],w,-1 if frame==1 else 5,text,len(text)-63,h)
                        assert sum(h)==len(text)-63
                        kept=0 if p==0 else primary['nulls'][label]['local_kept'][p-1][side]
                        assert h[64]==kept
                        checked+=sum(h)
                        if not p:
                            r=primary['eye'][label]['local'][side]
                            assert r['domain']+r['matching']==h[:64]
                        row.append(h[:64])
                    if p: hist.append(row)
                sha=digest(str(hist).encode('ascii'))
                assert sha==primary['nulls'][label]['hist_sha256']
                cases[label]=dict(sha256=sha,seconds=time.monotonic()-start_case)
                print(label,checked,cases[label]['seconds'],flush=True)
    write('replay.json',dict(checked=checked,per_cell=cases,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
