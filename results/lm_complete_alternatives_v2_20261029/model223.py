"""Legal two-transposition action keys and global anonymous text classes."""
import collections,itertools
from common223 import *
import model142 as old

def legal(k):
    n=k['n'];sites=list(range(n));reads=k['read'];S=k['S']
    if sorted(S)!=sites or len(set(reads))!=k['a'] or k['m']!=2:return False
    if k.get('deck',sites)!=sites:return False
    for a,(U,pairs) in enumerate(zip(k['actions'],k['pairs'])):
        if len(pairs)!=2:return False
        T=sites.copy()
        for x,y in pairs:
            if x==y or not (0<=x<n and 0<=y<n):return False
            T[x],T[y]=T[y],T[x]
        if U!=[S[x] for x in T] or reads[a] in {U[x] for x in reads}:return False
    return True

def changed_key(k,pairs):
    actions=[]
    for row in pairs:
        U=k['S'].copy()
        for x,y in row:U[x],U[y]=U[y],U[x]
        actions.append(U)
    return {**k,'pairs':pairs,'actions':actions}

def canonical(rows):
    names={};return tuple(tuple(names.setdefault(x,len(names)) for x in row) for row in rows)
def class_hash(rows):return hashlib.sha256(json.dumps(canonical(rows),separators=(',',':')).encode()).hexdigest()
def accuracy(rows,truth,a):
    counts=[[0]*a for _ in range(a)]
    for row,actual in zip(rows,truth):
        for x,y in zip(row,actual):counts[x][y]+=1
    perm=max(itertools.permutations(range(a)),key=lambda p:sum(counts[x][p[x]] for x in range(a)))
    total=sum(map(len,truth));d=total-sum(counts[x][perm[x]] for x in range(a))
    return dict(hamming=d,characters=total,alignment=list(perm),hamming_bin=str(d) if d in (1,2,4,8) else ('16+' if d>=16 else ('3' if d==3 else ('5-7' if d<8 else '9-15'))))

def physical(k,rows):
    """Independent inverse card-position replay, no decode/encode reuse."""
    assert legal(k);out=[];n=k['n']
    for row in rows:
        positions=list(range(n));ct=[]
        for a in row:
            ct.append(positions.index(k['read'][a]));U=k['actions'][a]
            inverse=[U.index(x) for x in range(n)];positions=[inverse[x] for x in positions]
        out.append(ct)
    return out

def factor_multiplicity(k):
    # Exact ordered-pair representations of each fixed U relative to supplied S.
    out=1
    for pairs in k['pairs']:
        if set(pairs[0])==set(pairs[1]):out*=k['n']*(k['n']-1)//2
        elif set(pairs[0])&set(pairs[1]):out*=3
        else:out*=2
    return out
