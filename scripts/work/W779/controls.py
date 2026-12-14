"""Finite membership checks, true-segmentation tests and fork simulations."""
from common import *


def tiny():
    counts=Counter()
    for m,h,n2 in [(3,4,2),(4,3,2),(5,3,1)]:
        rr=rng(f'tiny/{m}')
        maps=arr([rr.sample(range(m),m) for _ in range(h)])
        pair=maps,arr(maps.argsort(axis=1))
        keys=arr([[d*j%m for j in range(h)] for d in range(m)]+
                 [[rr.randrange(m) for j in range(h)] for _ in range(2)])
        universe=list(product(range(m),repeat=h+n2))
        # For each possible observed packet, gather the exact attainable
        # (key,space) pairs at each alphabet size by forward enumeration.
        base=np.stack([support([u[:h],u[h:]],pair,keys,2)[:,:,0] for u in universe])
        for a in range(2,min(m,4)+1):
            allowed=defaultdict(set)
            for x in permutations(range(m),a):
                for i,key in enumerate(keys.tolist()):
                    pieces=[]
                    for length in (h,n2):
                        words=[]
                        for text in product(range(a),repeat=length):
                            b=0
                            out=[]
                            for t,c in enumerate(text):
                                out.append(int(maps[b,(x[c]+key[t-b])%m]))
                                b=t+1 if c==a-1 else b
                            words.append(tuple(out))
                        pieces.append(words)
                    for left,right in product(*pieces):
                        allowed[left+right].add((i,x[-1]))
                        counts['forward']+=1
            for u,table in zip(universe,base):
                assert set(zip(*np.where(table<=a)))==allowed[u]
            counts['yes']+=int((base<=a).sum())
            counts['no']+=int((base>a).sum())
    return dict(counts)


def plants(wires,decks,mask,texts):
    counts=Counter()
    bank=keybank()
    for i in range(48):
        rr=rng(f'plant/{i}')
        lang=i%2
        alpha=K.ALPHA[lang]
        frame=list(RULES)[i%6]
        stop=list(STOPS)[(i//6)%3]
        orient='WI'[(i//18)%2]
        deck=decks['D9' if stop=='s9' else 'D']
        maps=mask[stop,orient]
        mode=(i//2)%4
        word=WORDS[(i//8+2*mode+lang)%8]
        if mode<3:
            key=stream(word)
        else:
            key=bank[8+rr.randrange(82)]
        if mode<2:
            x=chart(lang,word,mode)
        else:
            x=dict(zip(alpha,rr.sample(range(82),len(alpha))))
        book=texts[lang]
        plain=[]
        wire=[]
        for p,w in enumerate(wires):
            length=len(w)-start(frame)
            a=rr.randrange(len(book)-length+1)
            t=list(book[a:a+length])
            t[8:10]='  '
            t[71:78]=(' AAAAA ' if p%2 else 'AAA AA ')
            t[78:82]='TEST'
            t[-2:]='AB' if p%2 else 'A '
            t=''.join(t)
            assert len(t)==length
            plain.append(t)
            head=w[:start(frame)]
            wire.append(physical(deck,frame,head,ranks(t,x,key,maps[0])))
        rows=trace(deck,frame,wire)
        assert rows is not None
        truth=[[c==' ' for c in t] for t in plain]
        values=support(rows,maps,arr([key]),len(alpha),x[' '],truth)[0,:,0]
        real=1+len(set(''.join(plain))-{' '})
        assert real==values[x[' ']]
        counts['true']+=1
        counts['space_options']+=int((values<=len(alpha)).sum())
        counts['unique']+=int((values<=len(alpha)).sum()==1)
        counts['spaces']+=sum(t.count(' ') for t in plain)
        counts['chars']+=sum(map(len,plain))
        for row,t in zip(rows,plain):
            assert literal(row,*maps,x,key)==t
        assert rows[0][78:82]==rows[1][78:82]
        counts['full_decode']+=9
    return dict(counts)


def edits(book,alpha,k,lang,n=2000):
    rr=rng(f'edit/{lang}/{k}')
    code={c:i for i,c in enumerate(alpha)}
    code[' ']=30
    rows=[]
    for i in range(n):
        pos=rr.randrange(len(book)-79)
        a=book[pos:pos+80]
        while True:
            r=rr.randrange(len(book)-k+1)
            if book[r]!=a[20] and book[r+k-1]!=a[19+k]:
                break
        b=a[:20]+book[r:r+k]+a[20+k:]
        rows.append([[code[c] for c in t] for t in [a,b]])
    return arr(rows)


def fork_tables(alpha,lang,mode,n):
    rr=rng(f'fork/{lang}/{mode}')
    X=np.zeros((n,31),'u1')
    D=np.empty((n,80),'u1')
    bank=keybank()
    for i in range(n):
        table=chart(lang,WORDS[i%8],mode) if mode<2 else dict(zip(alpha,rr.sample(range(82),len(alpha))))
        X[i,:len(alpha)-1]=[table[c] for c in alpha[:-1]]
        X[i,30]=table[' ']
        D[i]=bank[i%8 if mode!=3 else 8+i%82,:80]
    return X,D


def forks(mask,decks,texts):
    n=2000
    data={}
    started=time.process_time()
    for lang,book in enumerate(texts):
        alpha=K.ALPHA[lang]
        passages=[edits(book,alpha,k,lang) for k in range(1,5)]
        for mode in range(4):
            X,D=fork_tables(alpha,lang,mode,n)
            for stop,orient in mask:
                F=mask[stop,orient][0]
                deck=decks['D9' if stop=='s9' else 'D']
                for frame in RULES:
                    c3=int(start(frame)==3)
                    reader=0 if frame[0]=='c' else 1+int(frame[-1])
                    label=f'{lang}/{mode}/{stop}/{frame}/{orient}'
                    data[label]=[]
                    for k,plain in enumerate(passages,1):
                        out=np.empty_like(plain)
                        LIB.forks(n,reader,c3,arr(deck),F,plain,X,D,out)
                        eq=out[:,0]==out[:,1]
                        assert eq[:,:20].all() and not eq[:,20].any()
                        assert (out[:,:,1:]!=out[:,:,:-1]).all()
                        hit=np.logical_and.reduce([eq[:,21+j:61+j] for j in range(4)])
                        lengths=np.where(hit.any(1),hit.argmax(1)+1,41)
                        for i in (0,79,1999):
                            for q in range(2):
                                head=[50,66,5] if c3 else [50]
                                ys=ranks([int(c) if c!=30 else ' ' for c in plain[i,q]],
                                         {**dict(enumerate(X[i].tolist())),' ':int(X[i,30])},D[i],F)
                                trial=(M.enc_sd(deck,ys,len(head),head) if reader==0 else
                                       M.enc_machine(deck,ys,frame,head))
                                assert trial[len(head):]==out[i,q].tolist()
                            assert lengths[i]==next((r for r in range(1,41)
                                if all(eq[i,20+r:24+r])),41)
                        data[label].append(np.bincount(lengths,minlength=42)[1:].tolist())
    save('forks.json',dict(cpu=time.process_time()-started,n=n,hist=data))


if __name__=='__main__':
    started=time.process_time()
    wires,decks=init()
    texts=books()
    mask=masks()
    tests=dict(tiny=tiny(),plants=plants(wires,decks,mask,texts),lengths=list(map(len,texts)))
    tests['cpu']=time.process_time()-started
    save('controls.json',tests)
    print(tests,flush=True)
    forks(mask,decks,texts)
    print('total CPU',time.process_time()-started)
