"""Small verifiable equality-only certificates for the literal commands."""
import itertools,time,json
from signs import base,A,placements,OUT
from replay import read,flag,panels


def verify(t,pairs):
    lags = {}
    keep = set()
    for p,x in zip(panels,read()):
        keep.update((p,k) for k in range(1,len(x)-len(t)+1))
        for i,j in pairs:
            lag = j-i
            for k in range(1,len(x)-lag):
                if (x[k]==x[k+lag])==(t[i]==t[j]):
                    lags.setdefault((i,j),set()).add((p,k-i))
    return sorted(keep.intersection(*(lags.get(z,set()) for z in pairs)))


def solve(xs,t):
    events = list(placements(xs,len(t)))
    same = [(i,j) for i in range(len(t)) for j in range(i+1,len(t)) if t[i]==t[j]]
    diff = [(i,j) for i in range(len(t)) for j in range(i+1,len(t)) if t[i]!=t[j]]
    data = {}
    for pair in same+diff:
        i,j = pair
        data[pair] = sum(1<<k for k,(_,_,y) in enumerate(events) if (t[i]==t[j])==(y[i]==y[j]))
    def survivors(rows):
        value = (1<<len(events))-1
        for z in rows:
            value &= data[z]
        return value
    universe = same if not survivors(same) else same+diff
    for m in range(1,len(universe)+1):
        dead = [z for z in itertools.combinations(universe,m) if not survivors(z)]
        if dead:
            break
    cert = dead[0]
    rows = []
    for k in range(m+1):
        for subset in itertools.combinations(cert,k):
            hits = verify(t,subset)
            bits = survivors(subset)
            assert bool(hits)==(k<m)
            assert hits==sorted((base.names[p],i) for j,(p,i,_) in enumerate(events) if bits>>j&1)
            rows.append([subset,len(hits),hits[:1]])
    return dict(text=t,comparisons=len(universe),minimum=m,alternatives=len(dead),subsets=rows)


if __name__=='__main__':
    start = time.monotonic()
    xs = base.inputs()
    out = [solve(xs,flag(a.replace(' ',''))) for a in A]
    print(out,time.monotonic()-start)
    (OUT/'local.json').write_text(json.dumps(out))
