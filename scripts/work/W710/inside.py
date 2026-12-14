"""Unknown cursor positions at any interior book quotation."""
from common import C,GEN,P,S,I,H,bind,BOOKS,book,panels,random,time,write,indep,decks,digest
from collections import Counter

lib=C.CDLL(str(GEN/'inside.dylib'))
view=bind(lib,'prepare_view',[S,I,S,I],P)
close=bind(lib,'close_view',[P])
search=bind(lib,'search_views',[P,P,S,P])

def run(u,v,d):
    output=(H*195)()
    search(u,v,d,output)
    left,right=output[:65],output[65:130]
    k=max((j for j in range(65) if output[130+j]),default=0)
    return dict(max_joint=k,pairs=output[130+k],max_local=[max((i for i,n in enumerate(side) if n),default=0)
                for side in [left,right]],exact_local=[left[24:],right[24:]])

def controls():
    counts=Counter()
    rng=random.Random(710)
    for lang in BOOKS:
        text,_=book(lang)
        for deck in decks().values():
            for _ in range(24):
                i=rng.randrange(len(text)-190)
                src=text[i:i+190]
                steps=rng.choices(range(1,83),k=30)
                wire=[]
                for off,shift in ((0,6),(72,11)):
                    slots=rng.choices(range(83),k=30)
                    prev=deck[slots[src[off]]]
                    tapes=[[deck[(b+j*d)%83] for j in range(83)] for b,d in zip(slots,steps)]
                    part=indep.encode(tapes,src[off:off+64-shift],prev)
                    prefix=[prev]
                    while len(prefix)<shift:
                        prefix.insert(0,(prefix[0]+1)%83)
                    wire.append(bytes(prefix+part))
                x,y=[view(src,len(src),s,-1) for s in wire]
                r=run(x,y,deck)
                close(x)
                close(y)
                assert r['max_joint']>=53
                counts['plants']+=1
            # One repeated symbol, all consecutive observed steps forced;
            # a different step on the other panel cannot match anywhere.
            s=bytes(64)
            a,b=[view(s,len(s),bytes(deck[(5+i*d)%83] for i in range(64)),-1) for d in (1,82)]
            assert run(a,b,deck)['max_joint']==0 and run(a,a,deck)['max_joint']==64
            close(a)
            close(b)
            counts['conflicts']+=1
    return counts

def relabel():
    d=decks()
    common=sorted(set(range(83))-set(d['D'][74:])-{66,5})
    assert len(common)==72
    yield d
    rng=random.Random(710)
    for _ in range(199):
        labels=common.copy()
        rng.shuffle(labels)
        pi=dict(zip(common,labels))
        packet={k:bytes(pi.get(x,x) for x in v) for k,v in d.items()}
        for name,x in packet.items():
            assert sorted(x)==list(range(83)) and x[-9:]==d[name][-9:]
            assert all(x.index(c)==d[name].index(c) for c in (5,66))
        assert [packet['D9'].index(c) for c in packet['D']]==[d['D9'].index(c) for c in d['D']]
        yield packet

def main():
    start=time.monotonic()
    checks=controls()
    print(checks,flush=True)
    records={}
    ws,_=panels()
    ds=list(relabel())
    scores=[0]*200
    nulls={}
    for lang in BOOKS:
        text,_=book(lang)
        for f,both in ws.items():
            tic=time.monotonic()
            u,v=[view(text,len(text),w,-1 if f==1 else 5) for w in both]
            for name in ('D9','D'):
                tag=f'{lang}-{name}-c{f}'
                obs=records[tag]=run(u,v,ds[0][name])
                print(tag,obs['max_local'],obs['max_joint'],obs['pairs'],flush=True)
                scores[0]=max(scores[0],obs['max_joint'])
                nulls[tag]=[]
                for j in range(1,200):
                    r=run(u,v,ds[j][name])
                    scores[j]=max(scores[j],r['max_joint'])
                    nulls[tag].append(r['max_joint'])
                print(tag,Counter(nulls[tag]),time.monotonic()-tic,flush=True)
            close(u)
            close(v)
    upper=(1+sum(x>=scores[0] for x in scores[1:]))/200
    print(Counter(scores[1:]),upper)
    write('inside.json',dict(controls=checks,eye=records,nulls=nulls,scores=scores,upper=upper,
             deck_hash=digest(b''.join(d for p in ds for d in p.values())),seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
