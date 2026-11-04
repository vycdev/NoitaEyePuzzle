"""Role-aware independent physical A4 puzzle encrypter, with reset per body."""
from fs1020_common import *
from tol1001_physical import physical_key

def encrypt(role,w,q,text,c0,A,leading=None):
    readers,initial,moves=physical_key('M61_A4',w,q,A)
    out=[]
    for b,row in enumerate(text):
        positions=initial[:]
        if role=='OFF':positions=[(p+c0[b])%83 for p in positions]
        if role=='KEY':positions=[moves[c0[b]%A][p]for p in positions]
        if role=='CT':
            assert leading is not None
            assert positions.index(readers[leading[b]])==c0[b]
            positions=[moves[leading[b]][p]for p in positions]
        result=[]
        for a in row:
            result.append(positions.index(readers[a]));positions=[moves[a][p]for p in positions]
        out.append(result)
    return out

def decode(role,w,q,ct,c0,A):
    readers,initial,moves=physical_key('M61_A4',w,q,A);ri={p:a for a,p in enumerate(readers)}
    texts=[];leads=[];depth=[]
    for b,row in enumerate(ct):
        positions=initial[:]
        if role=='OFF':positions=[(p+c0[b])%83 for p in positions]
        if role=='KEY':positions=[moves[c0[b]%A][p]for p in positions]
        lead=None
        if role=='CT':
            lead=ri.get(positions[c0[b]])
            if lead is None:return None
            positions=[moves[lead][p]for p in positions]
        text=[]
        for y in row:
            a=ri.get(positions[y])
            if a is None:break
            text.append(a);positions=[moves[a][p]for p in positions]
        texts.append(text);leads.append(lead);depth.append(len(text))
    return dict(text=texts,leading=leads,depth=depth,full=depth==list(map(len,ct)))

def geometry_ok(ct):
    for i in range(9):
        for j in range(i+1,9):
            n=24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8]and j in [4,6,7,8]else 5
            if not(ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]):return False
    return all(x!=y for row in ct for x,y in zip(row,row[1:]))

def materialize(role,witness,seed):
    A=witness['A'];w=witness['w'];rng=random.Random(seed)
    r,chart,m=physical_key('M61_A4',w,list(range(83)),A)
    site_to_label={}
    if role=='CT':
        for y,a in zip(C0,witness['leading']):site_to_label[r[a]]=y
        assert len(site_to_label)==9
        assert witness['sites'][0][0]not in site_to_label
        site_to_label[witness['sites'][0][0]]=82
    else:site_to_label[witness['sites'][0][0]]=82
    available=list(set(range(83))-set(site_to_label.values()));rng.shuffle(available)
    for p in range(83):
        if p not in site_to_label:site_to_label[p]=available.pop()
    h=[next(p for p,y in site_to_label.items()if y==label)for label in range(83)]
    q=[chart.index(p)for p in h]
    ct=[[site_to_label[p]for p in row]for row in witness['sites']]
    assert geometry_ok(ct)
    d=decode(role,w,q,ct,C0,A);assert d and d['full']
    assert encrypt(role,w,q,d['text'],C0,A,d['leading'])==ct
    return dict(role=role,A=A,w=w,q=q,c0=C0,text=d['text'],leading=d['leading'],ciphertext=ct,seed=seed)
