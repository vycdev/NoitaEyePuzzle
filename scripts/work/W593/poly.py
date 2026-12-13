"""Dense F_p[x], low degree first, zero = (). No extension library required."""
from itertools import combinations

X = (0, 1)
ONE = (1,)


def trim(a):
    n = len(a)
    while n and not a[n - 1]:
        n -= 1
    return tuple(a[:n])


def shift(a, n):
    return (0,) * n + a if a else ()


class Field:
    def __init__(self, p):
        self.p = p
        self.inv = [0] + [pow(i, -1, p) for i in range(1, p)]

    def add(self, a, b, k=1):
        p = self.p
        c = list(a) + [0] * max(0, len(b) - len(a))
        for i, t in enumerate(b):
            c[i] = (c[i] + k*t) % p
        return trim(c)

    def sub(self, a, b):
        return self.add(a, b, -1)

    def scale(self, a, k):
        return tuple(v*k % self.p for v in a) if k % self.p else ()

    def monic(self, a):
        return self.scale(a, self.inv[a[-1]]) if a else ()

    def mul(self, a, b):
        if not a or not b:
            return ()
        if len(a)-a.count(0) > len(b)-b.count(0):
            a, b = b, a
        c = [0] * (len(a)+len(b)-1)
        for i, v in enumerate(a):
            if v:
                for j, t in enumerate(b):
                    c[i+j] += v*t
        return tuple(v % self.p for v in c)

    def div(self, a, b):
        assert b
        if len(a) < len(b):
            return (), a
        t = list(a)
        p, u, n = self.p, self.inv[b[-1]], len(b)
        q = [0]*(len(a)-n+1)
        for i in range(len(q)-1, -1, -1):
            k = t[i+n-1]*u % p
            if k:
                q[i] = k
                for j in range(n-1):
                    t[i+j] -= k*b[j]
        return tuple(q), trim([w % p for w in t[:n-1]])

    def mod(self, a, b):
        return self.div(a, b)[1]

    def exact(self, a, b):
        q, r = self.div(a, b)
        assert not r
        return q

    def gcd(self, a, b):
        while b:
            a, b = b, self.mod(a, b)
        return self.monic(a)

    def xgcd(self, a, b):
        r, s, t, u = ONE, (), (), ONE
        while b:
            q, w = self.div(a, b)
            a, b = b, w
            r, s = s, self.sub(r, self.mul(q, s))
            t, u = u, self.sub(t, self.mul(q, u))
        k = self.inv[a[-1]] if a else 1
        return self.scale(a, k), self.scale(r, k), self.scale(t, k)

    def ideal(self, rows, cert):
        d, w = (), {}
        for j, a in enumerate(rows):
            if not a:
                continue
            if cert:
                d, r, s = self.xgcd(d, a)
                w = {i:self.mul(r, v) for i, v in w.items() if r}
                if s:
                    w[j] = s
            else:
                d = self.gcd(d, a)
            if d == ONE:
                break
        return d, w

    def power(self, a, k, f):
        v = ONE
        while k:
            if k & 1:
                v = self.mod(self.mul(v, a), f)
            a = self.mod(self.mul(a, a), f)
            k //= 2
        return v

    def factors(self, h):
        """Distinct irreducibles by Frobenius gcd, then Berlekamp splitting."""
        out = []
        h = self.monic(h)
        assert h
        d, z = 0, X
        while len(h) > 1:
            if len(h) == 2 or 2*(d+1) > len(h)-1:
                out.append(h)
                break
            d += 1
            z = self.power(z, self.p, h)
            part = self.gcd(h, self.sub(z, X))
            if part == ONE:
                continue
            for f in self.equal_degree(part, d):
                out.append(f)
                while not self.mod(h, f):
                    h = self.exact(h, f)
        return sorted(out)

    def equal_degree(self, h, d):
        if len(h) == d+1:
            yield h
            return
        n = len(h)-1
        # Dependence among nonconstant columns of Frobenius minus I.
        basis = {}
        xp = self.power(X, self.p, h)
        z = ONE
        for i in range(1, n):
            z = self.mod(self.mul(z, xp), h)
            v = shift(ONE, i)
            a = self.sub(z, v)
            while a and len(a) in basis:
                b, w = basis[len(a)]
                k = -a[-1]*self.inv[b[-1]]
                a, v = self.add(a, b, k), self.add(v, w, k)
            if a:
                basis[len(a)] = a, v
                continue
            for k in range(self.p):
                part = self.gcd(h, self.add(v, ONE, k))
                if 1 < len(part) < len(h):
                    yield from self.equal_degree(part, d)
                    yield from self.equal_degree(self.exact(h, part), d)
                    return
        raise AssertionError('no split')

    def check(self, records, free, cert=False):
        a = [self.sub(trim(row[::-1]), trim(records[0][::-1])) for row in records[1:]]
        b = [self.sub(shift(ONE, len(row)), shift(ONE, len(records[0]))) for row in records[1:]]
        if free and any(b):
            rows = [self.sub(self.mul(a[i], b[j]), self.mul(a[j], b[i]))
                    for i, j in combinations(range(len(a)), 2)]
        else:
            rows = a
        h, weights = self.ideal(rows, cert)
        if not h:
            return dict(infinite=True, count=None)
        reduced = h[next(i for i, v in enumerate(h) if v):]
        decisions = []
        for f in self.factors(reduced):
            s = ()
            if free:
                for ai, bi in zip(a, b):
                    if self.mod(bi, f):
                        g, u, _ = self.xgcd(bi, f)
                        assert g == ONE
                        s = self.mod(self.mul(u, self.scale(ai, -1)), f)
                        break
            vals = [self.mod(self.add(trim(row[::-1]), shift(s, len(row))), f)
                    for row in records]
            ok = len(set(vals)) == 1
            decisions.append(dict(f=f, s=s, r=vals[0], ok=ok, residues=vals))
        answer = dict(count=sum(x['ok'] for x in decisions), factors=decisions)
        if cert:
            answer.update(gcd=h, weights=weights)
        return answer
