"""Direct fork proof and the unconstrained quote survivors under unit steps."""
import json
from itertools import product
from time import monotonic
from main import OUT, eyes, ALPHABET, KEYS
from quotes import offsets, QUOTES, recount


def wheel(w):
    return [[ord(w[(i+d*t)%len(w)])-64 for t in range(20)]
            for d in (1,-1) for i in range(len(w))]


def check(rows):
    x=[ALPHABET.index(c) for c in QUOTES[0].upper() if c!=" "]
    assert len(x)==20
    results=[]
    for sw in (0,1):
        a,b=KEYS[0][::-1 if sw else 1]
        U,V=wheel(a),wheel(b)
        table=offsets(sw)
        survivor=exact=0
        for row in rows:
            for j in range(len(row)-len(x)+1):
                y=row[j:j+len(x)]
                if recount(x,y,table,False)[0]:
                    continue
                survivor+=1
                hits=sum(all((x[t]+u[t]*y[t-2]+v[t]*y[t-1])%83==y[t] for t in range(2,len(x)))
                         for u,v in product(U,V))
                # Build a set of allowed phase pairs by intersecting per-equation constraints.
                pool=set(product(range(len(U)),range(len(V))))
                for t in range(2,len(x)):
                    possible={(y[t]-x[t]-V[q][t]*y[t-1])%83:q for q in range(len(V))}
                    pool={(p,q) for p,q in pool if U[p][t]*y[t-2]%83 in possible and
                          U[p][t]*y[t-2]%83==(y[t]-x[t]-V[q][t]*y[t-1])%83}
                assert hits==len(pool)
                exact+=hits
        results.append([survivor,exact])
    return results


def main():
    start=monotonic()
    rows=eyes()[2]
    assert len(set(tuple(row[:4]) for row in rows[3:]))==1
    fork=sorted(set(r[4] for r in rows[3:]))
    arc=84-max(b-a for a,b in zip(fork,fork[1:]+[83+fork[0]]))
    assert arc==min(1+max((v-d)%83 for v in fork) for d in range(83))
    stats=dict(fork=fork,arc=arc,quotes=check(rows))
    # Synthetic arbitrary incoming wire and two free phases.
    w=[11,2]
    a,b=KEYS[0]
    for i,c in enumerate(QUOTES[0].upper().replace(" ","")[2:],2):
        w.append((ALPHABET.index(c)+(ord(a[(3-i)%len(a)])-64)*w[-2]
                  +(ord(b[(4+i)%len(b)])-64)*w[-1])%83)
    assert check([w])[0][1]>=1
    stats["seconds"]=monotonic()-start
    print(stats)
    (OUT/"local.json").write_text(json.dumps(stats)+"\n")


if __name__=="__main__":
    main()
