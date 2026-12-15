"""Finite two-letter SD and mixed larger controls for both independent decisions."""
from itertools import permutations, product
from types import SimpleNamespace
from core import ROUTES, RULES, CLEAR, rng, fmt, digits, historic, invoke, save, clock


def body(ys, B):
    z = []
    for y in ys:
        a = list(B)
        a.remove(z[-1] if z else B[0])
        z.append(a[y])
    return z


def count(a, D, ys, ks, pre, reset):
    n = 0
    for pi in permutations(range(a)):
        if any(pi[i] != u for i,u in pre):
            continue
        for first in range(a+1) if reset < 0 else [reset]:
            for y, k in zip(ys, ks):
                b = first
                for t, v in enumerate(y):
                    if t:
                        b = (pi[j]+k[t]) % a
                    j = D[b][v]
                    if j < 0:
                        break
                else:
                    continue
                break
            else:
                n += 1
    return n


def cases():
    B = list(range(4))
    # Every table of distinct columns, every possible 4-glyph rank sequence.
    for rows in product(list(permutations(range(3), 2)), repeat=3):
        D = [[r.index(i) if i in r else -1 for i in range(3)] for r in rows]
        c = SimpleNamespace(A=2, B=B, D=D, tape=[0,1,1,0])
        for y in product(range(3), repeat=4):
            for rule in RULES:
                yield 'tables', c, [y], rule, [], -1
    # Every two-panel observation for a longer toy. Cycle the rule.
    c = SimpleNamespace(A=2, B=B, D=[[0,1,-1],[-1,0,1],[1,-1,0]], tape=[1,1,0,1,1])
    for i, y in enumerate(product(range(3), repeat=10)):
        yield 'joint', c, [y[:5], y[5:]], RULES[i % 6], [], -1
    # Include partial assignments, prefix-of-another, same packets, singletons,
    # nontrivial sign and long repeated histories.
    r = rng('toy')
    for i in range(3000):
        a = 3+i%4
        n = r.randrange(a+1, 2*a+2)
        D = [r.sample(list(range(a))+[-1]*(n-a),n) for j in range(a+1)]
        c = SimpleNamespace(A=a, D=D, B=r.sample(range(n+1), n+1),
                            tape=r.choices(range(a), k=16))
        y = r.choices(range(n), k=r.randint(1,16))
        ys = [y]
        for j in range(r.randrange(6)):
            m = r.randint(0,len(y))
            ys.append(y[:m]+r.choices(range(n), k=r.randint(int(m==0),16-m)))
        m = r.randrange(a+1) if i%3 else 0
        pre = list(zip(r.sample(range(a),m),r.sample(range(a),m)))
        yield 'mixed', c, ys, (RULES+CLEAR)[i%8], pre, r.randrange(a+1) if i%5==1 else -1


def main():
    out = {'cpu': dict.fromkeys(ROUTES, 0), 'start': clock()}
    batch = []
    truth = []
    def check():
        for route in ROUTES:
            for (record,wit),n in zip(invoke(route, batch), truth):
                assert record['status'] == ('YES' if n else 'NO'), (record,n)
                out['cpu'][route] += record['sec']
        batch.clear()
        truth.clear()

    for i,(name,c,ys,rule,pre,reset) in enumerate(cases()):
        zz = [body(y, c.B) for y in ys]
        ks = [digits(c,z,rule) for z in zz]
        assert ks == [historic(c,z,rule) for z in zz]
        n = count(c.A,c.D,ys,ks,pre,reset)
        h = out.setdefault(name, dict(total=0,yes=0,unique=0,different=0))
        h['total'] += 1
        h['yes'] += int(n>0)
        h['unique'] += int(n==1)
        h['different'] += int(any(len(set(s))>1 for s in zip(*ks)))
        packet = fmt('t'+str(i),c,ys,ks,pre)
        batch.append((packet, .25, reset))
        truth.append(n)
        if len(batch) == 2500:
            check()
    if batch:
        check()
    for route in ROUTES:
        assert invoke(route,[(packet,0,-1)])[0][0]['status'] == 'CAP'
    out.update(zero_cap=True, end=clock())
    save('tiny', out)
    print(out)


if __name__ == '__main__':
    main()
