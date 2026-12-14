"""I. Validate the entire collision search and every stored witness."""
from collections import Counter, defaultdict
from itertools import product
import json
import subprocess
import sys
import time

import primary as p
from audit665 import parse
from exchange import grams


def tiny():
    families = defaultdict(list)
    cases = [''.join(v) for v in product('AB',repeat=16)]
    for x in cases:
        families[(x[:3],x[-3:],tuple(sorted(grams(x,4))))].append(x)
    allowed = set()
    for words in families.values():
        sub = {x:set(grams(x,5)) for x in words}
        for x in words:
            if any(not sub[x].intersection(sub[y]) and sum(a!=b for a,b in zip(x,y))>=4
                   for y in words):
                allowed.add(x)
    data = ''.join(f'16 0 {x}\n' for x in cases)
    for mode in '01':
        res = subprocess.run([p.BULK/'paths',mode],input=data,stdout=subprocess.PIPE,
                             text=True,check=True)
        rows = res.stdout.splitlines()
        assert len(rows)==len(cases)
        for x,line in zip(cases,rows):
            code = line.split()[3]
            assert code in 'YBN' and (code=='Y')==(x in allowed)
    return dict(words=len(cases),positive=len(allowed))


def read_mode(book,mode):
    states = {}
    witness = {}
    nodes = Counter()
    seen = set()
    for line in (p.BULK/f'paths{mode}.txt').open():
        kind,size,r,*fields = line.split()
        n,r = int(size),int(r)
        if kind=='m':
            flags,visits = fields
            assert len(flags)==len(book[r])-n+1
            assert (n,r) not in states
            assert seen=={j for j,c in enumerate(flags) if c=='Y'}
            seen.clear()
            states[n,r] = flags
            nodes[n] += int(visits)
        else:
            start,y = fields
            j = int(start)
            assert j not in seen
            seen.add(j)
            x = book[r][j:j+n]
            assert len(y)==n and x[:3]==y[:3] and x[-3:]==y[-3:]
            assert 4*sum(u!=v for u,v in zip(x,y))>=n
            assert sorted(grams(x,4))==sorted(grams(y,4))
            assert set(grams(x,n//4+1)).isdisjoint(grams(y,n//4+1))
            witness.setdefault((n,r),[r,j,y])
    assert not seen
    out = {}
    for n in p.N:
        for r in range(17,51):
            states.setdefault((n,r),'?'*(len(book[r])-n+1))
        out[n] = dict(nodes=nodes[n],tally=Counter(''.join(states[n,r] for r in range(17,51))),
                      witness=[v for (k,_),v in witness.items() if k==n])
    return states,out


def main():
    before = time.process_time()
    book = parse()
    if sys.argv[1:] == ['input']:
        for n in p.N:
            for r in range(17,51):
                print(n,r,book[r])
        return
    small = tiny()
    print('tiny',small,flush=True)
    F,f = read_mode(book,0)
    print('forward',time.process_time()-before,flush=True)
    R,g = read_mode(book,1)
    results = {}
    hdata = json.loads((p.OUT/'blocks.json').read_text())
    H = {}
    for line in (p.BULK/'replayH.txt').open():
        if line.startswith('m'):
            _,r,n,_,flags = line.split()
            H[int(n),int(r)] = [ord(c)-65 for c in flags]
    for n in p.N:
        counts = Counter()
        hh = Counter()
        unresolved = []
        for r in range(17,51):
            hh.update(H[n,r])
            for i,(l,m,t) in enumerate(zip(F[n,r],R[n,r],H[n,r])):
                assert l in 'BCNY?' and m in 'BCNY?'
                if 'Y' in (l,m):
                    assert l not in 'BN' and m not in 'BN'
                    counts['Y'] += 1
                elif l in 'BN' or m in 'BN':
                    assert not (t&4)
                    counts['N'] += 1
                else:
                    unresolved.append([r,i])
                    counts['UNKNOWN'] += 1
        assert {str(k):v for k,v in hh.items()}==hdata[str(n)]['tally']
        assert sum(counts.values())==sum(len(book[r])-n+1 for r in range(17,51))
        results[n] = dict(forward=f[n],reverse=g[n],counts=counts,unknown=unresolved)
        print(n,f[n]['tally'],g[n]['tally'],counts)
    p.save(p.OUT/'paths.json',dict(tiny=small,results=results))
    print('Python CPU',time.process_time()-before)


if __name__ == '__main__':
    main()
