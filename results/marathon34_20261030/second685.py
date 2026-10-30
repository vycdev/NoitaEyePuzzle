"""Independent inverse locations, including scalar states represented as a moving label chart."""
def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    assert sorted(p)==list(range(len(p)))
    return q
def codec(k,seq,decode=False,start=None):
    n=k['n'];A=k['A'];pos=inverse(k['deck'] if start is None else start['D']);out=[]
    if k['kind']=='EDGE':
        displacement=k['q0'] if start is None else start['q'];previous=k['h0'] if start is None else start['h']
        # Each static face's current coordinate is shifted by minus q.
        pos=[(x-displacement)%n for x in pos]
    else:back=[inverse(u) for u in k['actions']]
    for v in seq:
        a=pos[v] if decode else v
        assert 0<=a<A
        out.append(a if decode else pos.index(a))
        if k['kind']=='EDGE':
            memory=(2*previous)%(2*A-7) if k['id']=='EDGE_FOLD' and A>=4 else previous
            advance=a+memory+1;pos=[(x-advance)%n for x in pos];previous=a
        else:pos=[back[a][x] for x in pos]
    return out
def verify(p):
    if p['key'].get('kind') not in ('EDGE','DECK'):
        from second599 import verify as old
        return old(p)
    for a,b in zip(p['pt'],p['S']):
        assert codec(p['key'],a)==b,(p['id'],p['trial'],'encode')
        assert codec(p['key'],b,True)==a,(p['id'],p['trial'],'decode')
    return sum(map(len,p['pt']))
