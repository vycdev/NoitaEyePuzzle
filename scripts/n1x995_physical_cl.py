"""Pinned992 physical card implementation copied for owned IO; no old runtime imports."""
def physical_actions(n,a,keyword):
    """Physical-card destination maps; independently constructed from ranks."""
    readers=list(range(0,3*a,3))
    groups=[readers,[s for s in range(n) if s not in readers]]
    result=[]
    for letter in range(a):
        w=keyword[letter%4]; permutation=list(range(n))
        for group in groups:
            size=len(group)
            if not size: continue
            ranked=sorted(range(size),key=lambda r:((r+letter+3*w)%5,(r+2*w+letter//3)%size))
            for j,rank in enumerate(ranked):
                permutation[group[rank]]=group[ranked[(j+1+letter%3)%size]]
        # Each OLD physical site moves to the inverse of the pull map.
        destination=[None]*n
        for new in range(n):
            destination[permutation[(new+1)%n]]=new
        assert sorted(destination)==list(range(n))
        result.append(destination)
    return result

def encrypt(plaintext,keyword,q,n=83,a=27):
    assert sorted(q)==list(range(n))
    moves=physical_actions(n,a,keyword);out=[]
    for text in plaintext:
        positions=list(q);body=[]
        for letter in text:
            body.append(positions.index(3*letter))
            positions=[moves[letter][site] for site in positions]
        out.append(body)
    return out

def decode(cipher,keyword,q,n=83,a=27):
    assert sorted(q)==list(range(n))
    moves=physical_actions(n,a,keyword);out=[]
    for body in cipher:
        positions=list(q);text=[]
        for label in body:
            site=positions[label]
            assert site%3==0 and site//3<a,'NOT_A_READER'
            letter=site//3;text.append(letter)
            positions=[moves[letter][site] for site in positions]
        out.append(text)
    assert encrypt(out,keyword,q,n,a)==cipher
    return out

def keyset(rows):
    return {(tuple(x['keyword']),tuple(x['q'])) for x in rows}
