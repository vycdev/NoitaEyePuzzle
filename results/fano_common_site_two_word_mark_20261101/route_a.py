"""New A: binary columns and chronological site-to-card decks."""
I=(1,2,4); S=(2,4,3); G=(S,(2,6,3))
def vec(m,x):
    z=0
    for k in range(3):
        if x>>k&1:z^=m[k]
    return z
def mul(m,n):return tuple(vec(m,x) for x in n)
def rank(m):
    basis={}
    for x in m:
        while x:
            k=x.bit_length()-1
            if k in basis:x^=basis[k]
            else:basis[k]=x;break
    return len(basis)
def code(m):return sum(x<<(3*k) for k,x in enumerate(m))
def matrix(n):return tuple(n>>(3*k)&7 for k in range(3))
def dual(m):
    pre=[next(x for x in range(1,8) if vec(m,x)==1<<k) for k in range(3)]
    return tuple(sum((pre[j]>>k&1)<<j for j in range(3)) for k in range(3))
def action(m,rep,rate):
    if rep=='plane':m=dual(m)
    return [vec(m,x)-1 for x in range(1,8)]+[7+(j+rate)%76 for j in range(76)]
def physical(word,A,rep,name,mode):
    d=[q if name=='id' else (q**3+7)%83 for q in range(83)]
    readers=[0]+[7+2*(a-1) for a in range(1,A)]
    actual=[action(g,'point' if mode=='M1' and rep=='plane' else rep,2 if mode=='M2' else 1) for g in G]
    original=[action(g,rep,1) for g in G]
    deck=d[:];expected=d[:];inverse=d[:];events=[];replay=[];decoded=[];failed=False
    for ch in word:
        a=int(ch);label=deck[readers[a]];coord=d.index(label)
        events.append([a,coord,label]);replay.append(expected[readers[a]])
        if not failed:
            bank=[inverse[q] for q in readers]
            if label not in bank:failed=True
            else:
                b=bank.index(label);decoded.append(b)
                inverse=[inverse[q] for q in original[b==1]]
        deck=[deck[q] for q in actual[a]]
        expected=[expected[q] for q in original[a]]
    return {'events':events,'final':deck,'inverse_final':[deck.index(q) for q in range(83)],
            'decoded':None if failed else decoded,'replay':replay,
            'source_bad':sum(e[2]!=z for e,z in zip(events,replay)),
            'source_ok':not failed and decoded==[int(c) for c in word], 'law_deck':deck==expected}
