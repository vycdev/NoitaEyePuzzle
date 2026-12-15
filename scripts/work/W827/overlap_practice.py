"""A permitted landing really occurs in these full packets, without actual doubles."""
from collections import Counter
from common827 import W,it,rng,time,save
from overlap import test

def case(lang,i):
    rand=rng(f'overlap/{lang}/{i}')
    f=1 if (i//6)%2==0 else 3
    a=len(W.K.ALPHA[lang])
    b,s,q=W.deals()[i%6]
    book=W.A.books()[a][0]
    start=rand.randrange(len(book)-20)
    text=[]
    for L in W.C.LENS:
        j=rand.randrange(len(book)-L)
        text.append(book[start:start+7]+book[j:j+L+1-f-7])
    freq=Counter(b''.join(text))
    adjacent={pair for row in text for pair in zip(row,row[1:])}
    for _ in range(500):
        bank=W.A.banks(s,a).draw(rand)
        pairs=[(bank[c],bank[v]) for c,v in it.permutations(range(a),2)
               if freq[c]>=2 and freq[v]>=2 and (c,v) not in adjacent
               and q[bank[c]]==bank[v]]
        if not pairs:continue
        r,z=rand.choice(pairs)
        active=rand.sample([t for c,t in enumerate(bank) if t!=r and freq[c]>=2],4)
        y=list(q)
        y[r]=s.index(r) # sends this print to Q[r], an actual reader
        y[active[0]]=y[active[1]]=q[active[2]]
        for x in active[2:]:y[x]=rand.choice([j for j in range(83) if j!=q[x]])
        land={}
        for x in bank:
            d=list(s)
            d[q[x]],d[y[x]]=d[y[x]],d[q[x]]
            land[x]=d.index(x)
        if all(land[x] not in bank for x in active):break
    else: raise AssertionError('no eligible single overlap')
    assert set(land.values())&set(bank)=={z} and land[r]==z
    assert sum(aa!=bb for aa,bb in zip(y,q))==5
    inv=list(map(s.index,range(83)))
    body=[]
    used=set()
    for w in text:
        d=b
        row=bytearray()
        for c in w:
            x=bank[c]
            row.append(d[x]);used.add(x)
            d=[d[j] for j in s]
            d[q[x]],d[y[x]]=d[y[x]],d[q[x]]
            assert d.index(row[-1])==land[x]
        assert all(g!=h for g,h in zip(row,row[1:]))
        pos=list(map(b.index,range(83)))
        for g,c in zip(row,w):
            x=pos[g]
            assert x==bank[c]
            pos=[inv[j] for j in pos]
            j,k=pos.index(q[x]),pos.index(y[x])
            pos[j],pos[k]=pos[k],pos[j]
            assert pos[g]==land[x]
        body.append(bytes(row))
    assert {land[x] for x in used}&used=={z}
    full=test(b,s,q,body,5,guide=bytes(y))
    short=test(b,s,q,[w[:12] for w in body],5)
    assert full['code']==short['code']==1
    return dict(lang=lang,i=i,m=i%6,f=f,length=sum(map(len,text)),fault_uses=freq[bank.index(r)],
                reader_uses=freq[bank.index(z)],full=full['splits'],short=short['splits'])

def longer():
    # Use independent supplied output words and evaluate all n^n tables
    # (including many labels never actually used).
    n=5
    b=bytes(range(n))
    rand=rng('overlap/small')
    hist=Counter()
    for i in range(256):
        s,q=(bytes(rand.sample(b,n)) for _ in range(2))
        words=[bytes(rand.choices(b,k=rand.randrange(3,8))) for _ in range(2+i%2)]
        optimum=n+1
        for y in it.product(b,repeat=n):
            active=sum(x!=v for x,v in zip(q,y))
            if active>=optimum:continue
            bank=set();land=set()
            for word in words:
                deck=b
                for g in word:
                    r=deck.index(g)
                    bank.add(r)
                    deck=[deck[j] for j in s]
                    deck[q[r]],deck[y[r]]=deck[y[r]],deck[q[r]]
                    land.add(deck.index(g))
                    if len(bank&land)>1:break
                if len(bank&land)>1:break
            else:optimum=active
        for k in range(n+1):
            z=test(b,s,q,words,k)
            assert z['code']==int(optimum<=k)
        hist[optimum]+=1
    return hist
if __name__=='__main__':
    st=time.process_time()
    cases=[case(lang,i) for lang in range(2) for i in range(24)]
    counts=longer()
    print(len(cases),counts,time.process_time()-st)
    save('overlap_practice',dict(cases=cases,five_slots=counts,cpu=time.process_time()-st))
