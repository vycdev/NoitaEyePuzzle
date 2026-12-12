"""Count full-union label injections with shared initial segments."""
from itertools import permutations, product
from math import comb, perm
from fractions import Fraction
import json
import time
from test_screen import D, OUT, eye


def inclusion(m,sizes,copies):
    total = 0
    for k in range(max(sizes),m+1):
        ways = (-1)**(m-k)*comb(m,k)
        for d,r in zip(sizes,copies):
            ways *= perm(k-r,d-r)
        total += ways
    return total


def sequential(m,sizes,copies):
    ways = {0:1}
    for d,r in zip(sizes,copies):
        following = {}
        for u,w in ways.items():
            for new in range(min(m-u,d-r)+1):
                old = d-r-new
                n = comb(d-r,new)*perm(m-u,new)*perm(u-r,old)
                if n:
                    following[u+new] = following.get(u+new,0)+w*n
        ways = following
    return ways.get(m,0)


def brute():
    cases = 0
    for m in range(1,6):
        for a,b,h in product(range(1,min(3,m)+1),repeat=3):
            totals = [[0]*(min(b,h)+1) for _ in range(min(a,b)+1)]
            for x,y,z in product(*(permutations(range(m),d) for d in (a,b,h))):
                if len(set(x+y+z))!=m:
                    continue
                for i,row in enumerate(totals):
                    if x[:i]==y[:i]:
                        for j in range(len(row)):
                            row[j] += y[:j]==z[:j]
            for i,row in enumerate(totals):
                for j,v in enumerate(row):
                    args = m,[a,b,h],[0,i,j]
                    assert inclusion(*args)==v==sequential(*args)
                    cases += 1
    return cases


def main():
    start = time.perf_counter()
    out = dict(tiny=brute())
    w = eye()
    sizes = [len(set(x))-1 for x in w]
    copies = [0]
    for j in range(1,9):
        parent = max(range(j),key=lambda i:D[i,j])
        k = D[parent,j]
        assert w[parent][:k]==w[j][:k]
        copies.append(len(set(w[j][:k]))-1)
    def count(r):
        total = inclusion(82,sizes,r)
        assert total==sequential(82,sizes,r)
        return total
    forced = count(copies)
    total = count([0]*9)
    out.update(sizes=sizes,copies=copies,forced=forced,total=total,
               ratio=float(Fraction(forced,total)),seconds=time.perf_counter()-start)
    print(out['tiny'],sizes,copies,out['ratio'])
    (OUT/'naming.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
