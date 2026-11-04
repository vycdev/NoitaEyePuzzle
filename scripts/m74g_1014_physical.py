"""Separate physical-card implementation of A30 puzzle laws, extended from991.

Imports neither the adapter nor its tables. Naming maps glyphs to chart sites.
"""
def physical_key(model,word,naming,A=30):
    assert sorted(naming)==list(range(83))
    chart_sites=list(range(0,3*A,3)) if A<=27 else [83*a//A for a in range(A)]
    u,v=word[:2]
    readers=[2*((a+v)%A) for a in range(A)] if model.startswith('M61_') else chart_sites[:]
    physical=dict(zip(chart_sites,readers));remaining=iter(sorted(set(range(83))-set(readers)))
    for site in range(83):
        if site not in physical:physical[site]=next(remaining)
    initial=[physical[p] for p in naming];moves=[]
    bank=list(range(0,2*A,2)) if model.startswith('M61_') else chart_sites[:]
    other=[p for p in range(83) if p not in bank]
    for a in range(A):
        b=(a+v)%A
        if model=='CL':
            backward={};key=word[a%4]
            for group in [bank,other]:
                n=len(group)
                ordering=sorted(range(n),key=lambda r:((r+a+3*key)%5,(r+2*key+a//3)%n))
                ordered=[group[i] for i in ordering]
                for j,old in enumerate(ordered):backward[ordered[(j+1+a%3)%n]]=old
            move=[(backward[p]-1)%83 for p in range(83)]
        elif b==0:move=[(p-1)%83 for p in range(83)]
        elif model=='M61_A1':
            sign=1 if b%2==0 else -1
            shift=2*((b+u)%(42-A))+(1 if sign==1 else 2*A-1)
            move=[(sign*(p-shift))%83 for p in range(83)]
        elif model=='M61_A4':
            inverse_rotation={}
            for group,shift in [(bank,b+u),(other,3*b+u)]:
                for i,p in enumerate(group):inverse_rotation[p]=group[(i-shift)%len(group)]
            move=[(inverse_rotation[p]-1)%83 for p in range(83)]
        else:raise ValueError(model)
        assert sorted(move)==list(range(83));moves.append(move)
    return readers,initial,moves
def encrypt(model,word,naming,plaintext,A=30):
    readers,initial,moves=physical_key(model,word,naming,A);ciphertext=[]
    for text in plaintext:
        positions=initial[:];out=[]
        for a in text:
            out.append(positions.index(readers[a]));positions=[moves[a][p] for p in positions]
        ciphertext.append(out)
    return ciphertext
def decode(model,word,naming,ciphertext,A=30):
    readers,initial,moves=physical_key(model,word,naming,A);plaintext=[]
    for body in ciphertext:
        positions=initial[:];row=[]
        for y in body:
            if positions[y] not in readers:return None
            a=readers.index(positions[y]);row.append(a);positions=[moves[a][p] for p in positions]
        plaintext.append(row)
    return plaintext
def replay(model,word,naming,plaintext,ciphertext,A=30):
    assert encrypt(model,word,naming,plaintext,A)==ciphertext
    return sum(map(len,plaintext))
