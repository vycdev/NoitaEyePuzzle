"""Strict physical witness checker using card-to-site scattering."""
from itertools import permutations

def integers(xs, n):
    return all(type(x) is int and 0 <= x < n for x in xs)

def valid(k):
    try:
        n,a,m=k['n'],k['a'],k['m']
        if (n,a,m)!=(7,3,1): return False
        s,deck,r,f=k['S'],k['deck'],k['read'],k['F']
        if any(not integers(x,n) for x in (s,deck,r,f)):return False
        if sorted(s)!=list(range(n)) or sorted(deck)!=list(range(n)):return False
        if len(r)!=a or len(set(r))!=a or len(f)!=n//2 or len(set(f))!=len(f) or not set(r)<=set(f):return False
        if len(k['actions'])!=a or len(k['pairs'])!=a:return False
        for j in range(a):
            pairs=k['pairs'][j];u=k['actions'][j]
            if len(pairs)!=m or len(u)!=n or not integers(u,n):return False
            v=s.copy()
            for pair in pairs:
                if len(pair)!=2 or not integers(pair,n) or pair[0]==pair[1]:return False
                x,y=pair;v[x],v[y]=v[y],v[x]
            if v!=u or r[j] in [u[x] for x in r]:return False
        return True
    except (KeyError,TypeError,ValueError):return False

def encrypt(k,rows):
    if not valid(k):raise ValueError('illegal key')
    n,a=k['n'],k['a']; out=[]
    for row in rows:
        if not integers(row,a):raise ValueError('illegal text')
        locations=[0]*n
        for site,card in enumerate(k['deck']):locations[card]=site
        result=[]
        for label in row:
            result.append(next(card for card in range(n) if locations[card]==k['read'][label]))
            u=k['actions'][label]; inverse=[0]*n
            for site,source in enumerate(u):inverse[source]=site
            locations=[inverse[x] for x in locations]
        out.append(result)
    return out

def align(truth,candidate,a=3):
    if len(truth)!=len(candidate) or any(len(x)!=len(y) for x,y in zip(truth,candidate)):
        raise ValueError('shape mismatch')
    if any(not integers(row,a) for row in truth+candidate):raise ValueError('label')
    possible=[]
    for perm in permutations(range(a)):
        residual=[[i,j] for i,(x,y) in enumerate(zip(truth,candidate)) for j,(v,w) in enumerate(zip(x,y)) if v!=perm[w]]
        possible.append((len(residual),perm,residual))
    distance,perm,residual=min(possible)
    return {'distance':distance,'permutation':list(perm),'residual':residual}

def certificate(ct,truth_key,truth,selected_key,selected):
    if encrypt(truth_key,truth)!=ct or encrypt(selected_key,selected)!=ct:raise ValueError('witness mismatch')
    return align(truth,selected)

def decrypt(k,ct):
    if not valid(k):raise ValueError('illegal key')
    n=k['n'];out=[]
    for row in ct:
        if not integers(row,n):raise ValueError('ciphertext label')
        places=[0]*n
        for site,card in enumerate(k['deck']):places[card]=site
        text=[]
        for card in row:
            site=places[card]
            if site not in k['read']:return None
            label=k['read'].index(site);text.append(label)
            inverse=[0]*n
            for dst,src in enumerate(k['actions'][label]):inverse[src]=dst
            places=[inverse[place] for place in places]
        out.append(text)
    return out
