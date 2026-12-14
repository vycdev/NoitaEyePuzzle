"""Primary test, all packets and local first-failure distributions."""
import json
from collections import Counter
from common import OUT,book,panels,packets,Index,write,digest,BOOKS,time

def main():
    start=time.monotonic()
    checks=json.loads((OUT/'checks.json').read_text())
    assert checks['total']['injected']==checks['total']['stride_conflicts']==48
    wires,meta=panels()
    ds=list(packets())
    assert len(ds)==200
    all_decks=[d for packet in ds for d in packet.values()]
    assert len(set(all_decks))==len(all_decks)
    meta.update(decks_sha256=digest(b''.join(all_decks)),
                pins={tag:[d.index(66),d.index(5)] for tag,d in ds[0].items()},
                books={})
    scores=[0]*200
    caps=[0]*200
    eye={}
    nulls={}
    for lang in BOOKS:
        text,info=book(lang)
        meta['books'][lang]=info
        with Index(text) as index:
            for name in ('D9','D'):
                for frame,(w,z) in wires.items():
                    tag=f'{lang}-{name}-c{frame}'
                    tic=time.monotonic()
                    data=[]
                    for p in list(range(1,200))+[0]:
                        r=index.run(ds[p][name],-1 if frame==1 else 5,w,z)
                        scores[p]=max([scores[p]]+[t for t,k in zip([32,48,64],r['joint']) if k])
                        caps[p]+=int(r['cap'])
                        if p==0:
                            eye[tag]=r
                        else:
                            data.append(r)
                    nulls[tag]=dict(seconds=time.monotonic()-tic,
                        local_longest=[[a['longest'] for a in r['local']] for r in data],
                        local_kept=[[a['kept'] for a in r['local']] for r in data],
                        hist_sha256=digest(bytes(str([[a['domain']+a['matching'] for a in r['local']] for r in data]),'ascii')),
                        examined=sum(r['examined'] for r in data),
                        nodes=sum(a['nodes'] for r in data for a in r['local']),
                        tiers=[sum(r['joint'][i] for r in data) for i in range(3)])
                    print(tag, [a['longest'] for a in r['local']],r['joint'],
                          nulls[tag]['tiers'],round(nulls[tag]['seconds'],3),flush=True)
    pval=(1+sum(s>=scores[0] or c>0 for s,c in zip(scores[1:],caps[1:])))/200
    print('scores',scores[0],Counter(scores[1:]),pval,'caps',sum(caps))
    write('primary.json',dict(inputs=meta,eye=eye,nulls=nulls,scores=scores,caps=caps,
            p_upper=pval,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
