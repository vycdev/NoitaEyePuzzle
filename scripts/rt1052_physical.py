"""Independent physical card emitter and separate chart legality replay."""
def keyspace(n,a,x,k):
    bank=list(range(0,2*a,2));other=[p for p in range(n)if p not in bank]
    chart=[3*j for j in range(a)]if 3*(a-1)<n and a<=27 else[n*j//a for j in range(a)]
    basis=dict(zip(chart,[2*((j+k)%a)for j in range(a)]))
    rest=iter(p for p in range(n)if p not in basis.values())
    for j in range(n):
        if j not in basis:basis[j]=next(rest)
    moves=[]
    for letter in range(a):
        b=(letter+k)%a;rotation=list(range(n))
        if b:
            for group,shift in [(bank,b+x),(other,3*b+x)]:
                for i,p in enumerate(group):rotation[p]=group[(i-shift)%len(group)]
        moves.append([(rotation[p]-1)%n for p in range(n)])
    return chart,basis,moves
def encrypt(w,q,text,a,n=83,fault=False):
    assert len(w)==4 and w[2:]==[0,0]and all(0<=v<a for v in w[:2])
    assert sorted(q)==list(range(n))
    chart,H,moves=keyspace(n,a,*w[:2]);out=[]
    for row in text:
        cards=[H[j]for j in q];c=[]
        for letter in row:
            c.append(cards.index(H[chart[letter]]))
            cards=[moves[letter][p]for p in cards]
            if fault:cards=[(p+1)%n for p in cards]
        out.append(c)
    return out
def decode_legal(w,q,ct,cr,a,n=83):
    # A different replay: keep origin IDs on chart sites and invert physical moves.
    if len(w)!=4 or w[2:]!=[0,0]or not all(type(v)is int and 0<=v<a for v in w[:2]):return None
    if sorted(q)!=list(range(n)):return None
    chart,H,moves=keyspace(n,a,*w[:2]);invH={v:k for k,v in H.items()}
    pull=[]
    for move in moves:
        invmove={v:k for k,v in enumerate(move)}
        pull.append([invH[invmove[H[p]]]for p in range(n)])
    result=[]
    for c,r in zip(ct,cr):
        origins=list(range(n));text=[]
        for pos,lab in enumerate(c):
            names={origins[p]:j for j,p in enumerate(chart)}
            letter=names.get(q[lab])
            if letter is None or(pos<len(r)and letter!=r[pos]):return None
            text.append(letter);origins=[origins[p]for p in pull[letter]]
        result.append(text)
    return result
def accept(w,q,text,p):
    legal=decode_legal(w,q,p['ct'],p['cr'],p['a'],p['n'])
    return legal is not None and legal==text and encrypt(w,q,text,p['a'],p['n'])==p['ct']
