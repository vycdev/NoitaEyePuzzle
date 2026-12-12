"""Arbitrary orbit order. Fixed phase per slot -> integral assignment."""
import itertools
import json
import math
import time
from test import ABC,A,B,OUT,walk,scatter,verse
from replay import inputs
from bounds import SETS

def hungarian(cost):
    n = len(cost)
    u,v,p,way = [[0]*(n+1) for _ in range(4)]
    for i in range(1,n+1):
        p[0] = i
        j = 0
        dist = [10**6]*(n+1)
        used = set()
        while p[j]:
            used.add(j)
            r = p[j]
            for k in range(1,n+1):
                if k in used:
                    continue
                alt = cost[r-1][k-1]-u[r]-v[k]
                if alt<dist[k]:
                    dist[k] = alt
                    way[k] = j
            h = min((k for k in range(1,n+1) if k not in used),key=dist.__getitem__)
            delta = dist[h]
            for k in range(n+1):
                if k in used:
                    u[p[k]] += delta
                    v[k] -= delta
                else:
                    dist[k] -= delta
            j = h
        while j:
            p[j] = p[way[j]]
            j = way[j]
    assert sorted(p[1:])==list(range(1,n+1))
    value = sum(cost[r-1][j] for j,r in enumerate(p[1:]))
    assert value==sum(u[1:])+sum(v[1:])
    assert all(u[i+1]+v[j+1]<=x for i,row in enumerate(cost) for j,x in enumerate(row))
    return value

def features(bits):
    # 1 is clean.
    head = len(bits)-len(bits.lstrip('1'))
    tail = len(bits)-len(bits.rstrip('1'))
    return (bits.count('0'),head,tail,max(map(len,bits.split('0'))))

def solve(row,d,word,check=False):
    n,m = len(row),len(word)
    g = math.gcd(n,d)
    size = n//g
    best = trans = n
    losses = [size]*g
    prefix,suffix = [0]*g,[0]*g
    internal = 0
    for step,sign,direction in itertools.product([1,-1],repeat=3):
        cycles = [[row[(r+t*d*step)%n] for t in range(size)] for r in range(g)]
        key = [sign*ABC.index(c) for c in word[::direction]]
        shifts = [(key*(1+size//m+1))[p:p+size] for p in range(m)]
        costs = []
        for r,cycle in enumerate(cycles):
            opts = []
            for k in shifts:
                vals = []
                for b in range(size):
                    s = ''.join('1' if (x-y)%83 in SETS[54] else '0'
                                for x,y in zip(cycle[b:]+cycle[:b],k))
                    a,h,t,w = features(s)
                    vals.append(a)
                    prefix[r] = max(prefix[r],h)
                    suffix[r] = max(suffix[r],t)
                    internal = max(internal,w)
                opts.append(min(vals))
            costs.append(opts)
            losses[r] = min(losses[r],min(opts))
        for p in range(m):
            mat = [[v[(p+j*size)%m] for j in range(g)] for v in costs]
            total = hungarian(mat)
            if check:
                assert total==min(sum(mat[i][j] for j,i in enumerate(perm))
                                  for perm in itertools.permutations(range(g)))
            best = min(best,total)
        # Compare with actual translated family, evaluated directly on offsets.
        if not check:
            route = walk(n,step*d)
            for phase in range(m):
                k = (key*(2+n//m))[phase:phase+n]
                for b in range(n):
                    errors = 0
                    for x,y in zip(route,k):
                        errors += (row[(x+b)%n]-y)%83 not in SETS[54]
                        if errors>=trans:
                            break
                    trans = min(trans,errors)
    clean = losses.count(0)*size
    bad = [i for i in range(g) if losses[i]]
    head = max([suffix[i]+prefix[j] for i in bad for j in bad if i!=j]
               +[max(prefix[i],suffix[i]) for i in bad]+[0])
    longest = max(internal,clean+head)
    assert sum(losses)<=best<=trans and longest<=n-sum(losses)
    return dict(cycles=g,relaxed=sum(losses),continuous=best,span=longest,
                translated=None if check else trans)

def brute(row,d,word):
    n = len(row)
    g = math.gcd(n,d)
    size = n//g
    choices = list(itertools.product([1,-1],[1,-1],[1,-1],range(len(word))))
    def blocks(r,choice,offset):
        step,sign,direction,phase = choice
        for b in range(r,n,g):
            yield ''.join('1' if (row[(b+step*d*t)%n]-
                        sign*ABC.index(word[(phase+direction*(offset+t))%len(word)]))%83 in SETS[54]
                        else '0' for t in range(size))
    common = relaxed = n
    span = 0
    for order in itertools.permutations(range(g)):
        for choice in choices:
            options = [blocks(r,choice,j*size) for j,r in enumerate(order)]
            for text in itertools.product(*options):
                common = min(common,''.join(text).count('0'))
        all_options = [{v for c in choices for v in blocks(r,c,0)} for r in order]
        for text in itertools.product(*all_options):
            loss,_,_,w = features(''.join(text))
            relaxed = min(relaxed,loss)
            span = max(span,w)
    return common,relaxed,span

def main():
    start = time.perf_counter()
    for n,d in [(6,2),(6,3),(8,2),(9,3),(7,3)]:
        for i in range(8):
            row = [(j*37+i*7)%83 for j in range(n)]
            test = solve(row,d,'ATÖ',True)
            assert brute(row,d,'ATÖ')==(test['continuous'],test['relaxed'],test['span'])
    for lang in ['EN','FI']:
        for d,k in [(20,B),(22,A)]:
            s = verse(lang)[:12]
            result = solve(scatter(s,d,k),d,k,True)
            assert result['span']==12 and result['continuous']==0
    rows,_ = inputs()
    results = {}
    for d,k in [(20,B),(22,A)]:
        cases = []
        for row in rows:
            case = solve(row,d,k)
            cases.append(case)
            print(d,len(row),case,flush=True)
        results[d] = cases
    results['seconds'] = time.perf_counter()-start
    print(results['seconds'])
    (OUT/'restart.json').write_text(json.dumps(results,indent=1)+'\n')

if __name__=='__main__':
    main()
