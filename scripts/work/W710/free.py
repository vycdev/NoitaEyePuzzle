"""Full first-visit relaxation. Counts only. No full-letter assignments."""
from common import C,GEN,S,I,H,bind,BOOKS,book,panels,random,time,write,indep,decks
from itertools import product,permutations

lib=C.CDLL(str(GEN/'free.dylib'))
condition=bind(lib,'condition',[I]*4,I)
first=bind(lib,'first_only',[S,I,S,S,I,I,C.POINTER(H)])

def count(text,u,v,p,k):
    s=(H*2)()
    first(text,len(text),u,v,p,k,s)
    return list(s)

def controls():
    tested=0
    for x,y,p,q in product(range(5),range(5),range(-1,5),range(-1,5)):
        if x==p or y==q: continue
        direct=any((h if g==p else g)==x and (h if g==q else g)==y
                   for g,h in permutations(range(5),2))
        assert direct==bool(condition(x,y,p,q))
        tested+=1
    rng=random.Random(710)
    pairs=skips=0
    for trial in range(60):
        k=rng.choice([6,32,48,64])
        n=rng.choice([1,7,63,64,65,123])
        src=bytes(rng.choices(range(5),k=n+63))
        p=rng.choice([-1,1])
        def packet():
            choices=[]
            row=[]
            prev=p
            for _ in range(k):
                y=rng.choice([c for c in range(5) if c!=prev])
                row.append(y)
                choices.append({(g,h) for g,h in permutations(range(5),2)
                                if (h if g==prev else g)==y})
                prev=y
            by=[]
            for j in range(n):
                opt={}
                for i,c in enumerate(src[j:j+k]): opt.setdefault(c,choices[i])
                by.append(opt)
            return bytes(row),by
        u,a=packet()
        v,b=packet()
        target=sum(all(s[c]&t[c] for c in s.keys()&t.keys()) for s in a for t in b)
        assert count(src,u,v,p,k)[0]==target
        pairs+=n*n
    for lang in BOOKS:
        codes,_=book(lang)
        for deck in decks().values():
            for _ in range(8):
                begin=rng.randrange(len(codes)-130)
                text=codes[begin:begin+130]
                d=rng.choices(range(1,83),k=30)
                slots=rng.sample(range(83),30)
                p=deck[slots[text[0]]]
                tapes=[[deck[(b+step*i)%83] for i in range(83)] for b,step in zip(slots,d)]
                u,v=[bytes(indep.encode(tapes,s,p)) for s in (text[:64],text[-64:])]
                assert count(text,u,v,p,64)[0]>0
                skips+=1
    return dict(truth_table=tested,actual_pairs=pairs,plants=skips)

def main():
    start=time.monotonic()
    checks=controls()
    print(checks,flush=True)
    records={}
    ws,_=panels()
    for lang in BOOKS:
        text,_=book(lang)
        for f,(u,v) in ws.items():
            tic=time.monotonic()
            rows=[]
            for k in (32,48,64):
                if rows and rows[-1][1]==0:
                    break
                rows.append([k,*count(text,u,v,-1 if f==1 else 5,k)])
                print(lang,f,rows[-1],time.monotonic()-tic,flush=True)
            records[f'{lang}-c{f}']=dict(ordered_pairs=(len(text)-63)**2,rows=rows,seconds=time.monotonic()-tic)
    write('free.json',dict(controls=checks,eye=records,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
