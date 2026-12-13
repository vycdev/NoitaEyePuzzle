"""Pair orbits under exchange or exchange plus an involution."""
import hashlib
import itertools
import json
import math
import random
import time
import z3
from pysat.solvers import Solver
from circle import code, crt, eyes, names, out, partitions, sizes


def encode(x,d,j):
    return code(min((a,b),(j[b],j[a])) for a,b in zip(x,x[d:]+x[:d]))


def involutions(todo,mapping):
    if not todo:
        yield mapping
        return
    a = min(todo)
    yield from involutions(todo-{a},dict(mapping)|{a:-1-a})
    for b in sorted(todo):
        yield from involutions(todo-{a,b},dict(mapping)|{a:b,b:a})


def endpoints(t,signed,allowed=None):
    sort = z3.DeclareSort('Letter')
    mate = z3.Function('J',sort,sort) if signed else lambda x:x
    s = z3.SolverFor('QF_UF')
    s.set(timeout=30000 if allowed is None else 45000)
    pairs = {}
    for a in sorted(set(t)):
        l,r = z3.Consts(f'l{a} r{a}',sort)
        if signed:
            s.add(mate(mate(l))==l,mate(mate(r))==r)
        for b,(u,v) in pairs.items():
            direct = z3.Or(l!=u,r!=v)
            reverse = z3.Or(l!=mate(v),r!=mate(u))
            if allowed is not None and (b,a) in allowed:
                different = z3.Bool(f'flag{a}')!=z3.Bool(f'flag{b}')
                s.add(z3.Or(direct,different),z3.Or(reverse,different))
            else:
                s.add(direct,reverse)
        pairs[a] = (l,r)
    left,right,seen = [],[],set()
    for i,a in enumerate(t):
        l,r = pairs[a]
        if a in seen:
            b = z3.Bool(f'b{i}')
            l,r = z3.If(b,mate(r),l),z3.If(b,mate(l),r)
        seen.add(a)
        left.append(l)
        right.append(r)
    def decide(d):
        s.push()
        s.add([r==left[(i+d)%len(t)] for i,r in enumerate(right)])
        result = s.check()
        s.pop()
        if result==z3.unknown:
            raise TimeoutError
        return result==z3.sat
    return decide


def paths(t,d,signed,allowed=None):
    # Propagate each conditional equality to all possible path starts.
    # Equality of J(x),J(y) is represented by the same variable as x=y.
    n = len(t)
    h = n if signed else 0
    start = time.perf_counter()
    def eq(a,b):
        parity = (a//n)^(b//n)
        i,j = a%n,b%n
        return n+1+parity*n*n+min(i,j)*n+max(i,j)
    with Solver(name='cadical195') as s:
        for i in range(n):
            s.add_clause([eq(i,i)])
        initial = {}
        for j,a in enumerate(t):
            if a not in initial:
                initial[a] = j
                continue
            i = initial[a]
            k,l = (i+d)%n,(j+d)%n
            for u,v,lit in [(i,j,j+1),(k,l,j+1),(i,l+h,-j-1),(k,j+h,-j-1)]:
                s.add_clause([lit,eq(u,v)])
                for w in range(n+h):
                    p,q = eq(u,w),eq(v,w)
                    s.add_clause([lit,-p,q])
                    s.add_clause([lit,p,-q])
        for i,j in itertools.combinations(initial.values(),2):
            k,l = (i+d)%n,(j+d)%n
            for clause in ([-eq(i,j),-eq(k,l)],[-eq(i,l+h),-eq(k,j+h)]):
                if allowed is not None and tuple(sorted((t[i],t[j]))) in allowed:
                    # Each first occurrence has an unused orientation variable.
                    s.add_clause(clause+[i+1,j+1])
                    s.add_clause(clause+[-i-1,-j-1])
                else:
                    s.add_clause(clause)
        result = s.solve()
        if time.perf_counter()-start>(30 if allowed is None else 45):
            raise TimeoutError
        return result


def controls(signed):
    checked = 0
    for n in range(2,6):
        words = list(partitions(n))
        solvers = {t:endpoints(t,signed) for t in words}
        for d in range(1,n):
            possible = set()
            for x in words:
                letters = set(x)
                for j in involutions(letters,{}) if signed else [list(range(n))]:
                    possible.add(encode(x,d,j))
            for t in words:
                assert solvers[t](d)==paths(t,d,signed)==(t in possible)
                checked += 1
    for rep in range(1,25):
        seed = hashlib.sha256(f'W598|reverse{int(signed)}|{rep}'.encode()).digest()
        rng = random.Random(int.from_bytes(seed,'big'))
        n = sizes[(rep-1)%9]
        d = rng.choice([i for i in range(1,n) if math.gcd(i,n)==1])
        x = tuple(rng.randrange(9) for _ in range(n))
        j = list(range(9))
        if signed:
            j.reverse()
        t = encode(x,d,j)
        assert endpoints(t,signed)(d) and paths(t,d,signed)
    return checked


if __name__=='__main__':
    start = time.perf_counter()
    report = {}
    for signed in (False,True):
        tiny = controls(signed)
        print(signed,tiny,time.perf_counter()-start,flush=True)
        mode = report[str(signed)] = dict(tiny=tiny,plants=24,panels={})
        dom = []
        for name,t in zip(names,eyes()):
            n = len(t)
            primary = endpoints(t,signed)
            passed = []
            tested = 0
            for d in range(1,n//2+1):
                if math.gcd(n,d)!=1:
                    continue
                assert time.perf_counter()-start<1200
                a = primary(d)
                b = paths(t,d,signed)
                assert a==b
                if a:
                    passed.extend([d,n-d])
                tested += 2
            mode['panels'][name] = dict(tested=tested,passed=sorted(passed))
            dom.append((n,passed))
            print(name,tested,len(passed),time.perf_counter()-start,flush=True)
        mode['first_common'] = next(crt(dom),None)
        (out/'reverse.json').write_text(json.dumps(report)+'\n')
