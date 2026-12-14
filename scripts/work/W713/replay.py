"""Independent solver: column dependence in the full observation space.

No differencing. Each incidence vector is packed in base 8 (or 2).
The lowest m digits track T-column combinations. Work modulo the
span of all key and history columns, then collect T dependencies.
"""
from itertools import product


def kernel(q, m, nobs, nuisance, tags):
    bits = 1 if q==2 else 3
    shift = bits*m
    ones = ((1<<((nobs+m)*bits))-1)//((1<<bits)-1)
    high = ones<<2
    table = [None]*nobs
    vectors = []
    for num,x in enumerate(nuisance+tags):
        i = num-len(nuisance)
        x <<= shift
        if i >= 0:
            x |= 1<<(i*bits)
        if q==2:
            while x.bit_length()>shift:
                j = x.bit_length()-1-shift
                if table[j] is None:
                    table[j] = x
                    break
                x ^= table[j]
            else:
                if x:
                    vectors.append(x)
        else:
            while x.bit_length()>shift:
                j = (x.bit_length()-1)//3
                digit = (x>>(3*j))&7
                p = table[j-m]
                if p is None:
                    z = x+x
                    twice = z-3*(((z+ones)&high)>>2)
                    table[j-m] = (x,twice) if digit==2 else (twice,x)
                    break
                z = x+p[digit-1]
                x = z-3*(((z+ones)&high)>>2)
            else:
                if x:
                    vectors.append(x)
    return [tuple((x>>(bits*i))&((1<<bits)-1) for i in range(m)) for x in vectors]


def explicit(y,q,a,b,mode,n,m=82):
    # Panel-major stacking, explicit columns for k, coefficients -1 on T.
    # No leading history terms, including when a or b is zero.
    keys = [0]*(n if mode=='clock' else 1)
    h,tags = [0]*m,[0]*m
    j = 0
    for z in reversed(y):
        for t,c in enumerate(z[:n]):
            u = 1 << (j if q==2 else 3*j)
            keys[t if mode=='clock' else 0] += u
            tags[c] += (q-1)*u
            if t>=2 and z[t-2]==z[t-1]:
                h[z[t-1]] += ((a+b)%q)*u
            else:
                if t>=1:
                    h[z[t-1]] += a*u
                if t>=2:
                    h[z[t-2]] += b*u
            j += 1
    return kernel(q,m,j,keys+h,tags)


def compare(basis, rows, witness, q):
    """Basis is independent by construction, with distinct final nonzero positions."""
    m = len(rows)
    assert len(basis) == rows.count(None)
    p = {}
    equations = []
    for row in rows:
        if row:
            a,b = row
            equations.append([(i,1 if (a>>i)&1 else -1) for i in range(m) if ((a|b)>>i)&1])
    for v in basis:
        assert all(sum(v[i]*w for i,w in eq)%q == 0 for eq in equations)
        i = max(i for i,x in enumerate(v) if x)
        assert i not in p and v[i]==1
        p[i] = v
    if witness is not None:
        assert sorted(witness.count(i) for i in range(q)) == sorted((m+i)//q for i in range(q))
        v = list(witness)
        for i in sorted(p,reverse=True):
            if v[i]:
                v = [(x-v[i]*y)%q for x,y in zip(v,p[i])]
        assert not any(v)


def check(y, spec, evidence, m=82):
    for n,(rows,witness) in evidence.items():
        compare(explicit(y,*spec,n,m),rows,witness,spec[0])


def brute(y,q,a,b,mode,m):
    """Evaluate every T,H pair. Read off k from each event."""
    assignments = list(product(range(q),repeat=m))
    accepted = set()
    for h in assignments:
        for tmap in assignments:
            keys = {}
            good = True
            for z in y:
                last2 = last = 0
                for t,c in enumerate(z):
                    j = 0 if mode=='fixed' else t
                    k = (tmap[c]-a*last-b*last2)%q
                    if keys.setdefault(j,k)!=k:
                        good = False
                        break
                    last2,last = last,h[c]
                if not good:
                    break
            if good:
                accepted.add(tmap)
    return accepted
