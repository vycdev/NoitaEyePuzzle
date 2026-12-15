"""W801. Run from repository root with python3 -B. No NumPy needed."""
import ast
import hashlib
import itertools as it
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from random import Random
import sys
import time
from types import SimpleNamespace

WORK = Path('scripts/work')
OUT = Path('results/work/W801')
GEN = Path('generated/work_W801')
sys.path[:0] = [str(WORK / d) for d in ('W709','W747','W713')]
import w709lib as b
import frames
import run as rings_base  # W747's two independent disjoint-cover decisions
c = rings_base.c
w = c.w  # W721 trace and encoder
n = 82
widths = (27,30,37)
lengths = frames.LENGTHS
stops = [('D9',b.STOP9),('D',b.STOP82),('D',b.SINGLE)]
READ = ('SD','U0','U1')
settings = list(it.product(range(3),(1,3),READ,range(2)))
def label(cell):
    s,f,r,d = cell
    return f'{"9 82 83".split()[s]}-c{f}-{r}-{"LI"[d]}'

def rng(arm):
    return Random(f'801/{arm}')

def save(key,record):
    (OUT/(key+'.json')).write_text(json.dumps(record,separators=(',',':'),ensure_ascii=False)+'\n')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def members(mask):
    while mask:
        u = mask & -mask
        yield u.bit_length()-1
        mask ^= u

def pop(u):
    return bin(u).count('1')

def mask(seq):
    return sum(1<<x for x in seq)

def function(lib, name, **scope):
    path = WORK/lib
    tree = ast.parse(path.read_text())
    tree.body = [f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name == name]
    assert len(tree.body)==1
    exec(compile(tree,str(path),'exec'),scope)
    return scope[name]

# Only use W735's list-shuffling loop. The output rows need no ndarray operations.
shuffles = function('W735/w735lib.py','shuffles',P=b.P,G=b.G,HALF=b.P//2,NL=82,
    np=SimpleNamespace(int64=int,empty=lambda shape,dtype: [None]*shape[0]))
invert = function('W720/w720lib.py','invert')

def jumps(stop,t):
    # Independent Fisher-Yates: the value ending at slot j is found by
    # undoing the transpositions. Use jump powers and rational remainders.
    positions = list(range(n))
    for i in range(1,n):
        s = pow(16807,(t+1)*81+1-i,2147483647)*stop % 2147483647
        j,r = divmod(i*s,2147483647)
        j += 2*r>2147483647
        positions[i],positions[j] = positions[j],positions[i]
    return tuple(positions)  # priority positions, not order

@lru_cache(None)
def tables(si):
    stop = stops[si][1]
    q = shuffles(stop,max(lengths))
    qi = [invert(row) for row in q]
    assert qi==[jumps(stop,t) for t in range(len(q))]
    return q,qi

def rule(f,r):
    return ('SD',f'c{f}') if r=='SD' else ('M',('F2' if f==3 else 'F3')+r)

def encode(B,f,r,z,head):
    return w.enc_sd(B,z,f,head) if r=='SD' else w.enc_machine(B,z,rule(f,r)[1],head)

def physical(B,f,r,row,head):
    if r=='SD':
        prev = head[-1] if f==3 else B[0]
        msg = list(head)
        for y in row:
            prev = B[y+(y>=B.index(prev))]
            msg.append(prev)
        return msg
    d = list(B)
    if f==3:
        j = d.index(head[-1])
        d[0],d[j] = d[j],d[0]
    return list(head)+frames.emit(d,row,int(r=='U1'))

def observe(B,f,r,msgs):
    # Includes c2 after a global renaming.
    if any(m[f]==(B[0] if f==1 else m[2]) for m in msgs):
        return None
    rows,err = w.y_streams(B,msgs,rule(f,r))
    assert not any(e is not None for e in err)
    for m,z in zip(msgs,rows):
        assert physical(B,f,r,z,m[:f])==m==encode(B,f,r,z,m[:f])
    return rows

@lru_cache(None)
def sources():
    both = list(rings_base.ctl.books())
    for i,(alphabet,txt) in enumerate(both):
        assert alphabet==b.ALPHA[i]
        path = (w.KAL_EN,w.KAL_FI)[i]
        assert b.normalize_text(Path(path).read_text(),alphabet)==txt
    return both

@lru_cache(None)
def books():
    pub = json.loads(Path('results/work/W672/homophones.json').read_text())['books']
    assert len(pub)==12
    ans = {}
    for lang,chart in it.product(range(2),b.CHARTS):
        for size in (74,83):
            assert b.allocation(lang,size,chart)==pub[str((lang,size,chart))]
        book = b.allocation(lang,82,chart)
        for key in ('',)+b.KEYWORDS:
            word = key or 'A'
            k = len(word)
            columns = sorted(range(k),key=lambda j:(word[j],j))
            seq = [i for j in columns for i in range(j,82,k)]
            perm = ''.join(book[j] for j in seq)
            assert perm==''.join(book[i] for i in sorted(range(82),key=lambda i:(word[i%k],i%k,i)))
            assert sorted(seq)==list(range(82))
            ans[(lang,chart,key)] = perm
    return ans

@lru_cache(None)
def pools(book):
    return {x:tuple(i for i,v in enumerate(book) if v==x) for x in set(book)}

def spell(txt,book,order,skip):
    last = {}
    out = []
    for row,x in zip(order,txt):
        prev = last.get(x,-1)
        y = next(i for i in row if book[i]==x and i!=prev)
        if x in skip and len(pools(book)[x])>1:
            last[x] = y
        out.append(y)
    assert len(out)==len(txt)
    return out

def literal(z,book,pos):
    last = {}
    groups = pools(book)
    txt = ''.join(book[y] for y in z)
    for t,(x,y) in enumerate(zip(txt,z)):
        prev = last.get(x)
        if len(groups[x])>1:
            if y==prev:
                return t,'repeat'
            if any(pos[t][i]<pos[t][y] and i!=prev for i in groups[x]):
                return t,'priority'
            last[x] = y
    return len(txt),'ok'

def check_literal(z,book,order):
    # Clock of most recent visit for each rank, scan all higher positions.
    times = [-1]*len(book)
    repeatable = {x for x,m in Counter(book).items() if m==1}
    groups = pools(book)
    for t,y in enumerate(z):
        x = book[y]
        if x not in repeatable:
            last = max(times[i] for i in groups[x])
            if times[y]==last>=0:
                return t,'repeat'
            for i in order[t]:
                if i==y:break
                if book[i]==x and (last<0 or times[i]!=last):
                    return t,'priority'
        times[y] = t
    return len(z),'ok'

def inputs():
    msgs = frames.inputs()
    assert msgs==w.load_messages()==w.load_trigrams()==b.load_wires()
    d = frames.decks()
    assert d==w.decks()=={k:list(v) for k,v in b.decks().items()}
    assert all(x!=y for m in msgs for x,y in zip(m[1:],m[2:]))
    return msgs,d

def packets():
    msgs,ds = inputs()
    yield 'eyes',msgs,ds
    for j in range(8):
        p = rng(f'relabel/{j}').sample(range(83),83)
        yield f'L{j}',[[m[0]]+[p[x] for x in m[1:]] for m in msgs],ds
    for j in range(8):
        p = rng(f'head/{j}').sample(range(74),74)+list(range(74,83))
        yield f'H{j}',msgs,{k:[v[x] for x in p] for k,v in ds.items()}

def cases():
    for name,msgs,ds in packets():
        for si,f,r in it.product(range(3),(1,3),READ):
            B = ds[stops[si][0]]
            rows = observe(B,f,r,msgs)
            if rows:
                frames.check_openings(rows,f-1)
            for d in range(2):
                yield name,(si,f,r,d),B,msgs,rows
