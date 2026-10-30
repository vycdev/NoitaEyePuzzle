"""Independent inverse face-location machine; actions reconstructed from raw tapes."""
def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    return q
def action_check(k):
    n=len(k['deck']);assert sorted(k['deck'])==list(range(n))
    assert len(k['read'])==len(set(k['read']))<n
    tapes=k.get('tapes',k.get('core_pairs'))
    for a,u in enumerate(k['actions']):
        assert sorted(u)==list(range(n))
        assert all(u[s]!=k['read'][a] for s in k['read'])
        p=list(range(n));assert len(tapes[a])==8
        for x,y in tapes[a]:p[x],p[y]=p[y],p[x]
        assert [k.get('S',k.get('Q'))[x] for x in p]==u
def codec(k,seq,decode=False):
    n=len(k['deck']);pos=inverse(k['deck']);inv=[inverse(p) for p in k['actions']];out=[];last=None
    for v in seq:
        a=k['read'].index(pos[v]) if decode else v
        c=v if decode else pos.index(k['read'][a]);assert c!=last
        out.append(a if decode else c);pos=[inv[a][p] for p in pos];last=c
    return out
def verify(q):
    k=q['key'];action_check(k);chars=0
    for p,c in zip(q['pt'],q['S']):
        assert codec(k,p)==c and codec(k,c,True)==p
        chars+=len(p)
    return chars
