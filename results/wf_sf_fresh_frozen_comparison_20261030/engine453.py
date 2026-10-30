"""Independent N83 WF/SF actions and two physical implementations."""
N = 83

def actions(family, A, B, choices):
    h = (13, 5)[A]
    g = (24, 32)[B]
    out = []
    for a, choice in enumerate(choices):
        hole = {(g + (a // 3 if family == 'WF' else 0) + k) % 41 for k in range(h)}
        active = [(g + h + t) % 41 for t in range(41) if (g + h + t) % 41 not in hole]
        halves = [active] if family == 'WF' else [active[:len(active)//2], active[len(active)//2:]]
        p = list(range(N))
        for rail in range(2):
            for idx, group in enumerate(halves):
                sign = 1 if (rail + idx) % 2 == 0 else -1
                for i, coord in enumerate(group):
                    p[2*coord+rail] = 2*group[(i+sign) % len(group)]+rail
        if a == 0:
            p = list(range(N))
        elif a == 2 or (a >= 3 and choice == 2):
            inv = [0]*N
            for x, y in enumerate(p): inv[y] = x
            p = inv
        out.append([(x+1) % N for x in p])
    return out

def check(actions):
    for a, p in enumerate(actions):
        assert sorted(p) == list(range(N))
        for b in range(len(actions)):
            assert p[2*b] != 2*a

def deck_encode(pt, acts, alpha, beta):
    out=[]
    for msg in pt:
        d=[(alpha*x+beta)%N for x in range(N)]
        row=[]
        for a in msg:
            row.append(d[2*a]); d=[d[x] for x in acts[a]]
        out.append(row)
    return out

def location_decode(ct, acts, alpha, beta):
    inverse=[]
    for p in acts:
        q=[0]*N
        for x,y in enumerate(p): q[y]=x
        inverse.append(q)
    out=[]
    for row in ct:
        loc=[0]*N
        for x in range(N): loc[(alpha*x+beta)%N]=x
        msg=[]
        for c in row:
            r=loc[c]
            assert r%2==0 and r//2<len(acts)
            a=r//2; msg.append(a)
            loc=[inverse[a][x] for x in loc]
        out.append(msg)
    return out

def lags(ct):
    hits = [0]*64
    for i, x in enumerate(ct):
        for y in ct[i+1:]:
            n = min(len(x),len(y))
            d = next((j for j in range(n) if x[j] != y[j]), n)
            if not 0 < d < n: continue
            for lag in range(1,min(65,n-d)):
                hits[lag-1] += x[d+lag] == y[d+lag]
    return hits
