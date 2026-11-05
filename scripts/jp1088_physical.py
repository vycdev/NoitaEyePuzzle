"""Independent physical card replay for step1088 puzzle certificates."""
def legal(k):
    n=k.get('N',83);a=k.get('A',27);r=k['read']
    assert len(r)==a and len(set(r))==a
    assert all(0<=q<n and (q+1)%n not in r for q in r)
    assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
    assert sorted(k['D'])==list(range(n))
    X=set(sorted(r)[:min(14,a)]);Y=set(sorted(set(range(n))-set(r))[:min(13,n-a)])
    assert len(k['swaps'])==a
    for row in k['swaps']:
        assert len(row)==6 and len(set(sum(row,[])))==12
        assert all(x in X and y in X and x!=y for x,y in row[:3])
        assert all(x in Y and y in Y and x!=y for x,y in row[3:])
def physical(k,pt):
    legal(k);n=k.get('N',83);a=k.get('A',27);out=[]
    for body in pt:
        positions=[k['D'].index(c) for c in range(n)];tape=[]
        for t,v in enumerate(body):
            assert 0<=v<a
            site=k['read'][(v+sum(body[max(0,t-3):t])+min(t,3))%a]
            tape.append(positions.index(site))
            perm=list(range(n))
            if t>=3:
                for x,y in k['swaps'][body[t-3]]:perm[x]=y;perm[y]=x
            positions=[perm[(q+n-1)%n] for q in positions]
        out.append(tape)
    return out
def decode(k,ct):
    legal(k);out=[];n=k.get('N',83);a=k.get('A',27)
    for tape in ct:
        deck=k['D'][:];row=[]
        for t,c in enumerate(tape):
            if c not in deck:return None
            pos=deck.index(c)
            if pos not in k['read']:return None
            v=(k['read'].index(pos)-sum(x+1 for x in row[-3:]))%a;row.append(v)
            deck=deck[1:]+deck[:1]
            if t>=3:
                for x,y in k['swaps'][row[t-3]]:deck[x],deck[y]=deck[y],deck[x]
        out.append(row)
    return out
def maps(k):
    n=k.get('N',83);out=[]
    for row in k['swaps']:
        mm=list(range(n))
        for x,y in row:mm[x]=y;mm[y]=x
        out+=mm
    return out
