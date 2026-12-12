"""Existence of a word-preserving embedding, with intervening glyphs ignored."""
from itertools import combinations_with_replacement, product
from math import comb
from time import monotonic
import json
from bounds import physical, source, OUT
from framing import paths


def fast(words,y,limit=None,visit=None):
    """Word domain propagation. Enforce all pair constraints to a fixed point."""
    slack = len(y)-sum(map(len,words))
    if slack<0:
        return False,0
    n = len(words)
    offsets = range(slack+1)
    domains = [0]*n
    choices = []
    pos = 0
    for i,w in enumerate(words):
        row = []
        for j in offsets:
            block = y[pos+j:pos+j+len(w)]
            mapping = dict(zip(block,w))
            if all(mapping[g]==c for g,c in zip(block,w)):
                domains[i] |= 1<<j
            row.append(mapping)
        choices.append(row)
        pos+=len(w)
    # compat[i][j][a] is a bit mask of offsets on j supported by i=a.
    compat = [[None]*n for _ in words]
    for i in range(n):
        for j in range(i):
            f,b = [0]*(slack+1),[0]*(slack+1)
            for a,x in enumerate(choices[i]):
                for h,z in enumerate(choices[j][:a+1]):
                    if limit is not None and a-h>limit*(i-j):
                        continue
                    if all(z.get(g,c)==c for g,c in x.items()):
                        f[a] |= 1<<h
                        b[h] |= 1<<a
            compat[i][j],compat[j][i] = f,b

    nodes = 0
    def check(d,queue):
        nonlocal nodes
        nodes+=1
        while queue:
            i = queue.pop()
            if not d[i]:
                return False
            for j in range(n):
                if i==j:
                    continue
                mask = d[j]
                while mask:
                    bit = mask & -mask
                    if not compat[j][i][bit.bit_length()-1] & d[i]:
                        d[j] ^= bit
                        if not d[j]:
                            return False
                        queue.add(j)
                    mask ^= bit
        opts = [(bin(m).count('1'),-len(words[i]),i) for i,m in enumerate(d) if m&(m-1)]
        if not opts:
            if visit is not None:
                visit([bits.bit_length()-1 for bits in d])
                return False  # exhaust the remaining branches
            return True
        i = min(opts)[2]
        mask = d[i]
        while mask:
            bit = mask & -mask
            child = d[:]
            child[i] = bit
            if check(child,{i}):
                return True
            mask ^= bit
        return False
    return check(domains,set(range(n))),nodes


def direct(words,y,limit=None):
    """Anchor longest words first. Only inspect actual sites as placed."""
    n = len(words)
    order = sorted(range(n),key=lambda i:-len(words[i]))
    base = [sum(map(len,words[:i])) for i in range(n)]
    slack = len(y)-sum(map(len,words))
    nodes = 0
    def search(depth,places,bound):
        nonlocal nodes
        nodes+=1
        if depth==n:
            return True
        i = order[depth]
        lo,hi = 0,slack
        for j,p in places.items():
            if j<i:
                lo = max(lo,p)
                if limit is not None:
                    hi = min(hi,p+limit*(i-j))
            else:
                hi = min(hi,p)
                if limit is not None:
                    lo = max(lo,p-limit*(j-i))
        for t in range(lo,hi+1):
            m = bound.copy()
            for u,c in enumerate(words[i]):
                if m.setdefault(y[base[i]+t+u],c)!=c:
                    break
            else:
                places[i] = t
                if search(depth+1,places,m):
                    return True
                del places[i]
        return False
    return search(0,{},{}),nodes


def tiny():
    count = 0
    for s in product('AB',repeat=4):
        words = [s[:1],s[1:3],s[3:]]
        for y in product(range(2),repeat=6):
            expected = False
            for a,b,c in combinations_with_replacement(range(3),3):
                z = [y[a],y[1+b],y[2+b],y[3+c]]
                if all(z[i]!=z[j] or s[i]==s[j] for i in range(4) for j in range(i)):
                    expected = True
            assert expected==fast(words,y)[0]==direct(words,y)[0]
            count+=1
    return count


def main():
    start = monotonic()
    report = dict(tiny=tiny(),cases={})
    words,s = source()
    plant = []
    for i,w in enumerate(words):
        plant.extend([44]*(i%4))
        plant.extend(ord(c)-65 for c in w)
    bad = [0]*len(s)
    for f in (fast,direct):
        assert f(words,plant)[0] and not f(words,bad)[0]
    for k,p in physical()[0].items():
        for label,y in [('forward',p),('backward',p[::-1])]:
            key = k+' '+label
            assert fast(words,y,1)[0]==direct(words,y,1)[0]==any(paths(words,y))
            a,u = fast(words,y)
            b,v = direct(words,y)
            assert a==b
            report['cases'][key] = [comb(len(y)-len(s)+len(words),len(words)),a,u,v]
            print(key,a,u,v,flush=True)
    report['seconds'] = monotonic()-start
    print(report['seconds'],sum(z[0] for z in report['cases'].values()))
    (OUT/'embed.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
