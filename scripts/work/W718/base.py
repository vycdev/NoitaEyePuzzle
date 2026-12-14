"""W718 shared constants, exact historical helpers, and physical forward replay."""
import ast
import csv
import hashlib
import json
import time
from fractions import Fraction as F

from pathlib import Path

if not __debug__:
    raise RuntimeError("The certificates require assertions.")
P, A, S = 2147483647, 16807, 234899046
OUT = Path('results/work/W718')
PRIOR = Path('results/work/W681/equal_width.json')
LIMIT = 4096
MAX_NODES = 2000000
POLICIES = ('draw', 'force', 'held_draw', 'held_force', 'optional_draw', 'optional_force')


def policies(n):
    return POLICIES[:2] if n == 82 else POLICIES


def helpers(path, names, **env):
    # No historical drivers, imports, or output paths.
    nodes = [node for node in ast.parse(Path(path).read_text()).body
             if isinstance(node, ast.FunctionDef) and node.name in names]
    assert len(nodes) == len(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), path, 'exec'), env)
    return tuple(env[k] for k in names)


clip, center, area = helpers('scripts/work/W671/rounding.py', ('clip','center','area'), F=F)


class Budget:
    def __init__(self):
        self.start = time.process_time()
        self.wall = time.monotonic()
        self.nodes = 0

    def check(self, extra=0):
        self.nodes += extra
        if self.nodes > MAX_NODES or time.process_time()-self.start > 1800:
            raise TimeoutError('node or CPU limit')

    def report(self):
        self.check()
        return dict(cpu=time.process_time()-self.start, elapsed=time.monotonic()-self.wall,
                    nodes=self.nodes)


def save(name, result):
    (OUT/(name+'.json')).write_text(json.dumps(result, indent=1)+'\n')


def digest(items):
    return hashlib.sha256(','.join(map(str, sorted(items))).encode()).hexdigest()


def ranges(values):
    out = []
    for v in sorted(set(values)):
        if out and v == out[-1][-1]+1:
            out[-1][-1] = v
        else:
            out.append([v,v])
    return out


def deal(x):
    d = list(range(83))
    j, states = [], []
    for i in range(82, 0, -1):
        x = A*x % P
        k = (i*x+P//2)//P
        states.append(x)
        j.append(k)
        d[k], d[i] = d[i], d[k]
        if i == 74:
            d9 = d.copy()
    return states, j, d9, d


def check_deal():
    names = ('east1','west1','east2','west2','east3','west3','east4','west4','east5')
    msgs = json.loads(Path('data/derived/messages.json').read_text())['messages']
    assert [msgs[k]['engine_id'] for k in names] == list(range(9))
    c0 = [msgs[k]['values'][0] for k in names]
    with open('data/derived/trigrams.csv') as f:
        rows = [r for r in csv.DictReader(f) if r['index'] == '0']
    assert len(rows) == 9
    heads = {r['message']:sum(int(d)*5**i for i,d in enumerate(r['digits_base5'][::-1]))
             for r in rows}
    assert [heads[k] for k in names] == c0
    x, j, d9, d = deal(S)
    floor = [(83-i)*s//P for i,s in enumerate(x)]
    other = list(range(83))
    for i,k in zip(range(82,0,-1),floor):
        other[k], other[i] = other[i], other[k]
    receipt = dict(p=P, multiplier=A, initial_state=S, raw_draws=x, i='82 down to 1', j=j,
                   deck=d, state_after_shuffle=x[-1], c0_by_id=c0, match=d[74:]==c0,
                   random_inclusive_j=floor, inclusive_tail=other[74:],
                   differing_draw_numbers=[i for i,(l,r) in enumerate(zip(j,floor),1) if l!=r])
    assert receipt == json.loads(Path('results/work/W671/deck.json').read_text())
    assert c0 == d9[74:] == d[74:] and other[74:] != c0
    assert (x[8],x[-1]) == (1465118639,278659395)
    # Independent swap-pop indexing, direct powers, reverse removal order.
    remaining = list(range(83))
    gone = []
    for i in range(82,0,-1):
        s = S*pow(A,83-i,P)%P
        k = (2*s*i+P)//(2*P)
        gone.append(remaining[k])
        remaining[k] = remaining[-1]
        remaining.pop()
        assert s == x[82-i] and k == j[82-i]
        if i == 74:
            assert remaining+gone[::-1] == d9
    assert remaining+gone[::-1] == d
    return dict(c0=c0, D9=d9, D=d, after9=x[8], after82=x[-1], truncation=other[74:])


def sampler(n, point, p=P):
    a,b = map(F,point)
    assert a >= 0 and b >= 0 and a+b <= 1
    den = a.denominator*b.denominator
    mult, off = int((n-1+a)*den), int(b*den)*p
    return lambda x: (mult*x+off)//(den*p)


def forward(x, n, point, force, hold=None, p=P, mult=A, cap=LIMIT):
    read = sampler(n,point,p)
    unused = set(range(n))
    if hold is not None:
        unused.remove(hold)
    row = []
    for d in range(1,cap+1):
        x = x*mult%p
        j = read(x)
        if j in unused:
            row.append(j)
            unused.remove(j)
            if len(unused) == force:
                row.extend(unused)
                return x,d,row
    return None


def replay(end, rows, p=P, mult=A):
    """rows is latest first, with (length, n, point, force, skipped bin)."""
    pred = end*pow(mult,-sum(r[0] for r in rows),p)%p
    x = pred
    for d,n,pt,f,h in reversed(rows):
        x,length,order = forward(x,n,pt,f,h,p,mult,d)
        assert length == d and sorted(order) == [i for i in range(n) if i!=h]
    assert x == end
    if p == P:
        d9 = deal(x)[2]
        pool = list(range(83))
        for i in range(82,73,-1):
            t = pred*pow(A,sum(r[0] for r in rows)+83-i,P)%P
            k = (2*i*t+P)//(2*P)
            pool[i],pool[k] = pool[k],pool[i]
        assert pool == d9
    return pred
