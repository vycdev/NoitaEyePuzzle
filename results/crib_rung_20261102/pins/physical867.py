"""Independent card-motion re-encryption. Does not use U or the solver's state."""
def legal(key):
    n=key['N'];a=key['A'];r=key['read']
    assert len(r)==len(set(r))==a
    assert all((p+1)%n not in r for p in r)
    assert sorted(key['D'])==list(range(n))
    assert key['X']==sorted(r)[:min(14,a)]
    assert key['Y']==[p for p in range(n) if p not in r][:min(13,n-a)]
    assert len(key['swaps'])==a
    for row in key['swaps']:
        assert len(row)==6 and len(set(sum(row,[])))==12
        for pool,pairs in ((key['X'],row[:3]),(key['Y'],row[3:])):
            assert all(x!=y and x in pool and y in pool for x,y in pairs)
    return True
def encrypt(key,body):
    legal(key)
    n=key['N'];positions=[0]*n
    for p,c in enumerate(key['D']):positions[c]=p
    memory=[];out=[]
    for letter in body:
        assert 0<=letter<key['A']
        index=(letter+sum(x+1 for x in memory))%key['A']
        face=positions.index(key['read'][index]);out.append(face)
        positions=[(p-1)%n for p in positions]
        if len(memory)==3:
            old=memory.pop(0)
            for x,y in key['swaps'][old]:
                positions=[y if p==x else x if p==y else p for p in positions]
        memory.append(letter)
    return out

def reachability_certificate(packet):
    """Necessary-condition refutation, independent of letters and solver maps.

    Relax every committed action to any same-side image on its support.
    This is a superset of all legal three-transposition action trajectories.
    An observed face with no reachable bank site certifies impossibility even
    under this relaxation. It is validation only, never used to steer search.
    """
    n=packet['N'];a=packet['A'];bank=set(packet['read'])
    x=set(sorted(bank)[:min(14,a)])
    y=set(p for p in range(n) if p not in bank)
    y=set(sorted(y)[:min(13,n-a)])
    possible=[set() for _ in range(n)]
    for p,c in enumerate(packet['D']):possible[c]={p}
    for t in range(max(map(len,packet['cipher']))):
        for b,body in enumerate(packet['cipher']):
            if t<len(body) and not possible[body[t]]&bank:
                return dict(body=b,position=t,face=body[t],
                            reachable_sites=sorted(possible[body[t]]),bank=sorted(bank),
                            relaxation='every support visit may choose any same-side image; letters and matching cardinality ignored')
        for c in range(n):
            moved={(p-1)%n for p in possible[c]}
            if t>=3:
                wild=set(moved-(x|y))
                if moved&x:wild|=x
                if moved&y:wild|=y
                moved=wild
            possible[c]=moved
    return None
