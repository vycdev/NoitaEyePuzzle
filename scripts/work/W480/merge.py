"""Follow-up 5. Exact enumeration of arbitrary merges and independent grid counts."""
from functools import lru_cache
from collections import Counter
from itertools import combinations, product
from math import comb
from screen import read, windows, trie, OUT, perf_counter, json
from order import greater, FULL, orders


def local(a,b):
    # Binary strings on one orientation, 0 for A. Record population of
    # allowed orders and independently check a witness for every survivor.
    seq = a+b
    digits = [(v//25,v//5%5,v%5) for v in seq]
    @lru_cache(None)
    def good(i,j):
        return (greater(0,digits[j][0],digits[i][0]) |
                greater(1,digits[j][1],digits[i][1]) |
                greater(2,digits[j][2],digits[i][2]))
    ok = FULL
    for part in (range(len(a)),range(len(a),len(seq))):
        for i,j in combinations(part,2):
            ok &= good(i,j)
    # Check every new cross-comparison when appending one letter.
    result = {}
    def visit(i,j,p,mask,path):
        if not mask:
            return
        if i==len(a) and j==len(b):
            k = (mask & -mask).bit_length()-1
            r = orders[[k//14400,k//120%120,k%120]]
            points = [[r[u,int(c)] for u,c in enumerate(f'{digits[x][0]}{digits[x][1]}{digits[x][2]}')]
                      for x in path]
            assert all(any(x<y for x,y in zip(s,t)) for s,t in combinations(points,2))
            result[p] = mask.bit_count()
        if i<len(a):
            m = mask
            for z in range(len(a),len(a)+j):
                m &= good(z,i)
            visit(i+1,j,p+'0',m,path+[i])
        if j<len(b):
            m = mask
            for z in range(i):
                m &= good(z,len(a)+j)
            visit(i,j+1,p+'1',m,path+[len(a)+j])
    visit(0,0,'',ok,[])
    return result


def direct(a,b,sets):
    hist = Counter()
    seen = 0
    def visit(i,j,s,t,last,cost):
        nonlocal seen
        if i==len(a) and j==len(b):
            seen+=1
            if s in sets[0] and t in sets[1]:
                hist[cost]+=1
            return
        if i<len(a):
            if a[i][1]:
                visit(i+1,j,s,t+'0',0,cost+(last==0))
            else:
                visit(i+1,j,s+'0',t,0,cost+(last==0))
        if j<len(b):
            if b[j][1]:
                visit(i,j+1,s,t+'1',1,cost+(last==1))
            else:
                visit(i,j+1,s+'1',t,1,cost+(last==1))
    visit(0,0,'','',-1,0)
    assert seen==comb(len(a)+len(b),len(a))
    return hist


def grid(a,b,sets):
    # Count extensions of each pair of projected chains. A state consumes
    # exactly i of A and j of B, so each orientation clock is determined.
    counts = [[sum(o for v,o in z[:i]) for i in range(len(z)+1)] for z in (a,b)]
    hist = Counter()
    for u,d in product(*sets):
        todo = {(0,0):Counter({(-1,0):1})}
        for i in range(len(a)+1):
            for j in range(len(b)+1):
                if (i,j) not in todo:
                    continue
                down = counts[0][i]+counts[1][j]
                up = i+j-down
                for bit,z,k,target in [(0,a,i,(i+1,j)),(1,b,j,(i,j+1))]:
                    if k==len(z):
                        continue
                    if int(d[down] if z[k][1] else u[up])!=bit:
                        continue
                    dst = todo.setdefault(target,Counter())
                    for (last,cost),n in todo[i,j].items():
                        dst[bit,cost+(bit==last)] += n
        for (_,cost),n in todo.get((len(a),len(b)),{}).items():
            hist[cost]+=n
    return hist


def solve(a,b):
    sets = [local([v for v,r in a if r==o],[v for v,r in b if r==o]) for o in (0,1)]
    h = direct(a,b,sets)
    assert h==grid(a,b,sets)
    return dict(local=list(map(len,sets)),compatible=sum(h.values()),hist=dict(sorted(h.items())))


def main():
    start = perf_counter()
    a,b = [(0,0),(2,1)],[(1,0),(3,1)]
    assert solve(a,b)['compatible']==6
    assert solve(a,a)['compatible']==0
    assert solve([(0,0),(1,0)],[(6,0),(5,0)])['compatible']==0
    t = read()
    survivors = {name:w for key,rows in windows(t,trie(t)) if key.startswith('F')
                 for name,w in rows.items() if len(set(w))==24}
    assert sorted(survivors)==['E2-W1','W1-E2']
    w = survivors['W1-E2']
    results = [solve(w[::2],w[1::2][::s]) for s in (1,-1)]
    print(results,perf_counter()-start)
    (OUT/'merge.json').write_text(json.dumps(results)+'\n')


if __name__=='__main__':
    main()
