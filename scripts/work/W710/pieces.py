"""A necessary 85-case cover for arbitrary three-piece sources."""
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,random,time,write,indep,decks,digest,json
from masks import patterns,Set

join=bind(C.CDLL(str(GEN/'pieces.dylib')),'blocks',[S,I,P,I,I,I,I,I,P],H)
CASES=[(off,h,off+h,43-h) for off in (0,21) for h in range(1,43)]+[(0,22,42,22)]

def compute(src,masks,case):
    stats=(H*2)()
    m=join(src,len(src),masks,len(masks),*case,stats)
    return [*stats,m]

def checks():
    cases=set()
    n=0
    for a in range(1,63):
        for b in range(1,64-a):
            c=64-a-b
            choices=[]
            if c<=21:
                h=min(42,a)
                choices.append((0,h,h,43-h))
            if a<=21:
                h=max(1,43-c)
                choices.append((21,h,21+h,43-h))
            if not choices: choices.append((0,22,42,22))
            for case in choices:
                assert case in CASES
                x,h,y,k=case
                for cut in (a,64-c):
                    assert not (x<cut<x+h or y<cut<y+k)
                cases.add(case)
            n+=1
    assert len(cases)==85
    rng=random.Random(710)
    plants=0
    for lang in BOOKS:
        codes,_=book(lang)
        for d in decks().values():
            for case in CASES:
                off=rng.randrange(len(codes)-130)
                src=codes[off:off+130]
                t=bytearray(src[20:84])
                a,h,b,k=case
                t[a:a+h]=src[88:88+h]
                t[b:b+k]=src[2:2+k]
                starts=rng.sample(range(83),30)
                steps=rng.choices(range(1,83),k=30)
                bank=[[d[(q+i*v)%83] for i in range(83)] for q,v in zip(starts,steps)]
                p=bank[t[0]][0]
                wire=bytes(indep.encode(bank,t,p))
                v=patterns(d,wire,p)
                assert compute(src,(Set*len(v))(*v),case)[2]>=1
                plants+=1
    return dict(splits=n,cases=len(cases),plants=plants)

def main():
    start=time.monotonic()
    c=checks()
    print(c,flush=True)
    prior=json.loads((OUT/'inside.json').read_text())
    ws,_=panels()
    data={lang:book(lang)[0] for lang in BOOKS}
    rows={}
    for name,d in decks().items():
        for f,both in ws.items():
            for side,w in enumerate(both):
                v=patterns(d,w,-1 if f==1 else 5)
                masks=(Set*len(v))(*v)
                for lang,text in data.items():
                    tag=f'{lang}-{name}-c{f}'
                    bound=prior['eye'][tag]['max_local'][side]
                    tic=time.monotonic()
                    r=[]
                    for case in CASES:
                        if max(case[1],case[3])>bound: r.append(None)
                        else: r.append(compute(text,masks,case))
                    key=tag+('-E4' if side else '-E1')
                    rows[key]=dict(bound=bound,cases=r,seconds=time.monotonic()-tic)
                    print(key,sum(q is not None for q in r),sum(q[2] for q in r if q),r[-1],time.monotonic()-tic,flush=True)
    write('pieces.json',dict(controls=c,blocks=CASES,eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
