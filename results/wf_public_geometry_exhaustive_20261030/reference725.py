"""Independent physical site-deck implementation and geometry derivation."""
from common725 import *
def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    return q
def geometry(cell,a):
    f=cell[:-2];hi=int(cell[-2]);off=int(cell[-1]);holes=5 if hi else 13;g=24+8*off
    p=list(range(83))
    for rail in (0,1):
        at=g
        if f=='DG':at+=13*rail
        if f=='WF':at+=a//3
        if f=='CG':at+=(a*a+3*a)%7
        hole={(at+j)%41 for j in range(holes)}
        if f=='SP':hole={(g+2*j)%41 for j in range(holes)}
        active=[(g+holes+j)%41 for j in range(41) if (g+holes+j)%41 not in hole]
        if f=='SL':
            z=[]
            for j in range((len(active)+1)//2):
                z.append(active[j])
                if j!=len(active)-1-j:z.append(active[-1-j])
            active=z
        sites=[2*x+rail for x in active]
        def cycle(s,step):
            for j,x in enumerate(s):p[x]=s[(j+step)%len(s)]
        if f=='SF':
            k=len(sites)//2;cycle(sites[:k],-1 if rail else 1);cycle(sites[k:],1 if rail else -1)
        elif f=='RF':
            for j,x in enumerate(sites):p[x]=sites[-1-j]
        elif f=='NT':
            for j in range(0,len(sites)-2,3):cycle(sites[j:j+3],-1 if rail else 1)
        else:cycle(sites,1 if f=='AP' or not rail else -1)
    return p
def actions(cell,A,bits):
    result=[]
    for a in range(A):
        p=geometry(cell,a)
        bit=bits[a] if a>=3 else 0
        if a==0 or cell.startswith('RF') and (a==2 or a>=3 and bit==0):p=list(range(83))
        elif a==2 or a>=3 and bit==1 and not cell.startswith('RF'):p=inverse(p)
        result.append([(x+1)%83 for x in p])
    return result
def physical(key,seq,decode=False):
    deck=list(key['deck']);out=[]
    for v in seq:
        if decode:
            site=deck.index(v)
            if site not in key['read']:return None
            a=key['read'].index(site)
        else:a=v
        c=deck[key['read'][a]];out.append(a if decode else c)
        old=deck[:]
        for x in range(83):deck[x]=old[key['actions'][a][x]]
    return out
def returned_key(row):
    bits=[max(0,b) for b in row['choices']];A=row['A']
    return {'deck':[(row['alpha']*x+row['beta'])%83 for x in range(83)],'read':[2*a for a in range(A)],'actions':actions(row['geometry'],A,bits)}
def certify(result,S):
    for q in result['keys']:
        k=returned_key(q)
        assert all(sorted(u)==list(range(83)) for u in k['actions'])
        assert all(u[r]!=k['read'][a] for a,u in enumerate(k['actions']) for r in k['read'])
        assert [physical(k,s) for s in q['pt']]==S
        assert [physical(k,s,True) for s in S]==q['pt']
    return len(result['keys'])
def expanded(result,A):
    found=set()
    for q in result['keys']:
        if q['A']!=A:continue
        patterns=[0]
        for a in range(3,A):
            bs=(0,1) if q['choices'][a]<0 else (q['choices'][a],)
            patterns=[p|(b<<(a-3)) for p in patterns for b in bs]
        for p in patterns:found.add((q['alpha'],q['beta'],p))
    return found
