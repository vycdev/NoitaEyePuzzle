"""Audit all-start witnesses by direct spelling and independent last-exit test."""
from collections import Counter, defaultdict
from itertools import product
import json
import sys
import time
import subprocess

import audit665 as audit
import primary as p


def nonunique(vertices):
    # Alternative order with same last exits, or change one last exit.
    root = vertices[-1]
    last, first = {}, {}
    for a,b in zip(vertices,vertices[1:]):
        if a in last:
            x = last[a]
            if a in first and first[a]!=x:
                return True
            if a==root and b!=x:
                return True
            first[a] = x
        last[a] = b
    for a,b in first.items():
        if a==root or last[a]==b:
            continue
        while b!=a and b!=root:
            b = last[b]
        if b==root:
            return True
    return False


def grams(x,d):
    return [x[j:j+d] for j in range(len(x)-d+1)]


def moves(x,d):
    v = grams(x,d)
    positions = defaultdict(list)
    for i,a in enumerate(v):
        positions[a].append(i)
    for i,a in enumerate(v):
        for k in positions[a]:
            if k<=i:
                continue
            for j in range(i+1,k+1):
                for l in positions[v[j]]:
                    if l>k:
                        yield i,j,k,l


def spell(x,d,cuts):
    i,j,k,l = cuts
    assert i<j<=k<l<=len(x)-d
    assert x[i:i+d]==x[k:k+d] and x[j:j+d]==x[l:l+d]
    # Spell each edge by its first letter, then append final vertex.
    return x[:i]+x[k:l]+x[j:k]+x[i:j]+x[l:]


def tiny():
    cases = 0
    for alphabet,hi in [('AB',12),('ABC',9)]:
        for d in (2,3):
            for n in range(d+1,hi+1):
                fibres = defaultdict(list)
                for w in product(alphabet,repeat=n):
                    x = ''.join(w)
                    fibres[x[:d],x[-d:],tuple(sorted(grams(x,d+1)))].append(x)
                for group in fibres.values():
                    for x in group:
                        actual = len(group)>1
                        assert any(spell(x,d,m)!=x for m in moves(x,d))==actual
                        assert nonunique(grams(x,d))==actual
                        cases += 1
    return cases


def classify(x,d,cuts,tables,source):
    y = spell(x,d,cuts)
    if x==y:
        return 0
    assert x[:d]==y[:d] and x[-d:]==y[-d:]
    assert Counter(grams(x,d+1))==Counter(grams(y,d+1))
    dist = sum(a!=b for a,b in zip(x,y))
    if d==3:
        assert audit.rational(y,tables)==source
        return 32
    if 4*dist<len(x):
        return 1
    q = audit.rational(y,tables)
    same = sorted(grams(x,4))==sorted(grams(y,4))
    return 3+4*same+8*(q==source)+16*(q>source)


def check_flags(n,book,tables,path):
    flags = {}
    witnesses = []
    for line in path.read_text().splitlines():
        if line.startswith('f'):
            _,r,data = line.split()
            flags[int(r)] = [ord(c)-33 for c in data]
        else:
            r,s,h,*cut = map(int,line.split()[1:])
            x = book[r][s:s+n]
            assert classify(x,3 if h==5 else 2,cut,tables,audit.rational(x,tables))&(1<<h)
            witnesses.append([r,s,h,*cut])
    assert sorted(flags)==list(range(17,51))
    for r,v in flags.items():
        assert len(v)==len(book[r])-n+1
        for d,bit in [(2,1),(3,32)]:
            symbols = grams(book[r],d)
            for s,z in enumerate(v):
                assert bool(z&bit)==nonunique(symbols[s:s+n-d+1])
    checked = 0
    for r,s,*_ in json.loads((p.BULK/f'pairs{n}.json').read_text())[:16]:
        x = book[r][s:s+n]
        source = audit.rational(x,tables)
        bits = 0
        for d in (2,3):
            for cut in moves(x,d):
                bits |= classify(x,d,cut,tables,source)
                checked += 1
        assert bits==flags[r][s]
    pool = Counter(z for row in flags.values() for z in row)
    cells = [sum(k for z,k in pool.items() if z&(1<<bit)) for bit in range(6)]
    per_run = {r:[sum(bool(z&(1<<b)) for z in v) for b in range(6)]
               for r,v in flags.items()}
    return dict(cells=cells,all=sum(pool.values()),flags=pool,per_run=per_run,
                witnesses=witnesses,exhausted_moves=checked,sha256=p.digest(path),
                size=path.stat().st_size)


def main():
    before = time.process_time()
    book = audit.parse()
    tables = audit.model(book)
    cases = tiny()
    print('tiny',cases,flush=True)
    for n in map(int,sys.argv[1:]):
        path = p.BULK/f'exchange{n}.txt'
        with path.open('w') as f:
            subprocess.run([p.BULK/'exchange',str(n)],input='\n'.join(book.values())+'\n',
                           text=True,stdout=f,check=True)
        res = check_flags(n,book,tables,path)
        p.save(p.OUT/f'exchange{n}.json',dict(**res,tiny=cases))
        print(n,res['cells'],res['exhausted_moves'],'cumulative audit CPU',
              time.process_time()-before,flush=True)


if __name__ == '__main__':
    main()
