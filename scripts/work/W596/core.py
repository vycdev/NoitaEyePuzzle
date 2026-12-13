"""Anchor and held-out tail necessary conditions."""
import json,time
from collections import Counter
from screen import inputs,menu,OUT,plants,pairs_ok,code


def windows(xs,n):
    for p,x in enumerate(xs):
        for i in range(1,len(x)-n+1):
            yield p,i,x[i:i+n]


def relaxed(xs,a,b,h):
    m = 7+int('_' in a)
    t = b[:m]
    u = b[-7:]
    assert a[-m:]==t and len(set(t))==m
    counts = [0]*5
    ties = Counter()
    best = None
    for p,i,x in windows(xs,len(a)):
        v = x[-m:]
        if not pairs_ok(t,v):
            continue
        for q,j,y in windows(xs,len(b)):
            if (h and (q!=p or j!=i+len(a)-m)) or (not h and q==p):
                continue
            if v!=y[:m]:
                continue
            counts[0]+=1
            r = y[-7:]
            s = t+u
            z = v+r
            for k in range(m,len(z)):
                bad = next((l for l in range(k) if (s[l]==s[k])!=(z[l]==z[k])),None)
                if bad is not None:
                    if best is None or k-m>best[0]:
                        best = [k-m,[p,i,q,j],bad,s[bad]+s[k],z[bad],z[k]]
                    break
            if not pairs_ok(u,r):
                continue
            counts[1]+=1
            ties[sum(v[t.index(c)]==r[u.index(c)] for c in 'OS')]+=1
            if pairs_ok(s,z):
                counts[2]+=1
                if pairs_ok('U'+s,(x[2],)+z):
                    counts[3]+=1
                    counts[4]+=int(pairs_ok(a+b[h:],x+y[h:]))
    return dict(counts=counts,links=ties,miss=best)


def replay(xs,a,b,h):
    m = 7+int('_' in a)
    anchors = {}
    for p,i,x in windows(xs,len(a)):
        if len(set(x[-m:]))==m:
            anchors.setdefault(x[-m:],[]).append((p,i,x))
    counts = [0]*5
    for q,j,y in windows(xs,len(b)):
        r = y[-7:]
        for p,i,x in anchors.get(y[:m],()):
            if (h and (q!=p or i+len(a)-m!=j)) or (not h and q==p):
                continue
            counts[0]+=1
            if r[1]!=r[5] or len(set(r))!=6:
                continue
            counts[1]+=1
            if code(y[:m]+r)==code(b[:m]+b[-7:]):
                counts[2]+=1
                if r[1]==x[2]:
                    counts[3]+=1
                    counts[4]+=int(code(x+y[h:])==code(a+b[h:]))
    return counts


def free(xs,b):
    m = 7+int('_' in b)
    t = b[:m]+b[-7:]
    n,distinct,internal,full = 0,0,0,[]
    for p,i,x in windows(xs,m):
        for j in range(i+m,len(xs[p])-6):
            n+=1
            r = xs[p][j:j+7]
            if len(set(x))==m:
                distinct+=1
                if r[1]==r[5] and len(set(r))==6:
                    internal+=1
                    if code(x+r)==code(t):
                        full.append((p,i,j))
    # Work backwards from U pairs, with absolute offsets.
    again = []
    for p,j,r in windows(xs,7):
        if r[1]==r[5]:
            for i in range(1,j-m+1):
                if pairs_ok(t,xs[p][i:i+m]+r):
                    again.append((p,i,j))
    assert sorted(again)==full
    return dict(total=n,distinct=distinct,internal=internal,full=full)


def main():
    start = time.monotonic()
    xs = inputs()
    packets = []
    plants(xs,packets)
    for i,y in enumerate(packets):
        key,a,b,h = list(menu())[i%4]
        assert replay(y,a,b,h)[-1]>=1 and free(y,b)['full']
    out = {}
    for key,a,b,h in menu():
        row = relaxed(xs,a,b,h)
        assert replay(xs,a,b,h)==row['counts']
        out[key]=row
        if not h:
            row['free']=free(xs,b)
    out['elapsed']=time.monotonic()-start
    print(out)
    (OUT/'core.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
