"""Single-letter projections and per-excerpt necessary Hamming radii."""
from collections import Counter
import itertools
from common import C,GEN,P,S,I,bind,BOOKS,book,panels,random,time,write,indep,decks,digest
Set=C.c_uint64
lib=C.CDLL(str(GEN/'masks.dylib'))
list_masks=bind(lib,'list_masks',[S,I,S,I,I,I,P],I)
lower=bind(lib,'lower',[P,I,S,I,I,P])

def patterns(d,w,p):
    buff=(Set*100000)()
    m=list_masks(d,len(d),w,len(w),p,len(buff),buff)
    if m>len(buff): raise RuntimeError('mask limit')
    return sorted(buff[:m])

def losses(v,src,k):
    vals=(Set*len(v))(*v)
    out=(C.c_ubyte*(len(src)-63))()
    lower(vals,len(vals),src,len(out),k,out)
    return bytes(out)

def check():
    rng=random.Random(710)
    tally=Counter()
    for n in (3,5,7):
        for _ in range(20):
            d=bytes(rng.sample(range(n),n))
            prev=rng.choice([-1,1])
            before=prev
            w=[]
            for _ in range(9):
                before=rng.choice([x for x in range(n) if x!=before])
                w.append(before)
            expected=set()
            for s in range(512):
                visits=[t for t in range(9) if s>>t&1]
                for b,step in itertools.product(range(n),range(1,n)):
                    tape=indep.deque(d[(b+i*step)%n] for i in range(n))
                    if all(indep.emit(tape,prev if t==0 else w[t-1])[0]==w[t] for t in visits):
                        expected.add(s)
                        break
                tally['tiny_subsets']+=1
            v=patterns(d,bytes(w),prev)
            assert v==sorted(expected)
            x=bytes(rng.choices(range(5),k=140))
            actual=losses(v,x,9)
            for i,cost in enumerate(actual):
                word=x[i:i+9]
                pos=[sum(1<<j for j,z in enumerate(word) if z==a) for a in range(5)]
                assert cost==sum(min(bin(s&~m).count('1') for m in v) for s in pos)
                tally['tiny_costs']+=1
    for lang in BOOKS:
        text,_=book(lang)
        for deck in decks().values():
            for _ in range(8):
                idx=rng.randrange(len(text)-63)
                source=text[idx:idx+64]
                start=rng.sample(range(83),30)
                steps=rng.choices(range(1,83),k=30)
                bank=[[deck[(b+i*d)%83] for i in range(83)] for b,d in zip(start,steps)]
                prev=bank[source[0]][0]
                wire=bytes(indep.encode(bank,source,prev))
                v=patterns(deck,wire,prev)
                assert losses(v,source,64)==bytes(1)
                tally['clean']+=1
                for m in (1,3,7,12):
                    variant=bytearray(source)
                    for j in rng.sample(range(64),m):
                        variant[j]=(variant[j]+1)%(len(BOOKS[lang][1])+1)
                    assert losses(v,bytes(variant),64)[0]<=m
                    tally['noisy']+=1
    return tally

def main():
    start=time.monotonic()
    checks=check()
    print(checks,flush=True)
    records={}
    ws,_=panels()
    src={lang:book(lang)[0] for lang in BOOKS}
    for name,d in decks().items():
        for f,wires in ws.items():
            for panel,w in zip(('E1','E4'),wires):
                key=f'{name}-c{f}-{panel}'
                t0=time.monotonic()
                records[key]=[]
                for k in (32,48,64):
                    v=patterns(d,w[:k],-1 if f==1 else 5)
                    r=dict(k=k,mask_sizes=Counter(bin(u).count('1') for u in v),
                           mask_sha=digest(b''.join(u.to_bytes(8,'little') for u in v)))
                    for lang,text in src.items():
                        vals=losses(v,text,k)
                        r[lang]=dict(hist=Counter(vals),minimum=min(vals),winners=vals.count(min(vals)),sha=digest(vals))
                    records[key].append(r)
                    print(key,k,len(v),[(r[l]['minimum'],r[l]['winners']) for l in src],round(time.monotonic()-t0,3),flush=True)
    write('masks.json',dict(controls=checks,eye=records,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
