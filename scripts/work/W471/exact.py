"""Exact expected count of distinct suffix windows in no-double permutations.

Use inclusion-exclusion on equal-letter bonds outside the marked window.
The inserted token interrupts any adjacency across it. Correct only its
two edges and the initial seam separately. No Monte Carlo in exact().
"""
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial as fac, prod
import json
import time
from match import Counter, defaultdict, load_corpus, PANELS, OUT, draw


def options(c,w):
    # Multiply every term by c! (same scaling for all subsets).
    for inside in range(1+int(c>0 and w>0)):
        residual=c-inside
        if not residual:
            yield inside,0,fac(c)
        else:
            for blocks in range(1,residual+1):
                yield (inside,blocks,(-1)**(residual-blocks)*
                       comb(residual-1,blocks-1)*(fac(c)//fac(blocks)))


def weight(n,w,q,t,A,B,C):
    # Sum over all orders of n external blocks and w marked glyphs.
    # q counts external blocks of the seam label, t its inclusion indicator.
    # A,B,C are weighted sums of 1, selected block count s, and the number
    # of ordered pairs of selected blocks carrying different labels.
    if w==0:
        return (fac(n)-q*fac(n-1))*A if n else A
    if n==0:
        return (fac(w)-t*fac(w-1))*A
    assert w>=2
    # Gap zero has left neighbor the seam. Right is a uniform block.
    left_right=t*(B-q*A)
    before=(fac(w)*n*A-fac(w-1)*(n*t*A+B)+fac(w-2)*left_right)*fac(n-1)
    # In all other gaps, discard external orders starting in q.
    # The left ends cover every block, right ends all but the first.
    first_ok=(n-q)*A
    sum_endpoints=2*(n-q)*B-(B-t*q*A)
    after=(fac(w)*n*first_ok-fac(w-1)*sum_endpoints)*fac(n-1)
    # Forbid both ends simultaneously only with two distinct selected roles.
    # Among orders with q first, one incoming adjacency to q disappears.
    if n>=2:
        after+=fac(w-2)*(fac(n-1)*C-q*fac(n-2)*(C-left_right))
    return before+after


def exact(row,seam,w):
    counts=Counter(row)
    scale=prod(map(fac,counts.values()))
    qfull=counts.pop(seam,0)
    # (selected roles, number of outside blocks) -> three moments
    table={(0,0):(1,0,0)}
    for index,c in enumerate(sorted(counts.values())):
        dest=defaultdict(lambda:[0,0,0])
        for (k,n),(A,B,C) in table.items():
            for t,b,m in options(c,w):
                if k+t>w or k+t+len(counts)-index-1+int(qfull>0)<w:
                    continue
                target=dest[k+t,n+b]
                target[0]+=m*A
                target[1]+=m*(B+t*b*A)
                target[2]+=m*(C+2*t*b*B)
        table=dest
    total=0
    for (k,n),(A,B,C) in table.items():
        for t,q,m in options(qfull,w):
            if k+t==w:
                total+=m*weight(n+q,w,q,t,A,B+t*q*A,C+2*t*q*B)
    assert total>=0 and total%scale==0
    return total//scale


def small():
    checked=0
    for n in range(1,9):
        groups=defaultdict(list)
        for word in product(range(3),repeat=n):
            key=tuple(sorted(word))
            if all(a!=b for a,b in zip(word,word[1:])):
                groups[key].append(word)
            else:
                groups[key]
        for row,words in groups.items():
            for seam in range(4):
                allowed=[x for x in words if seam!=x[0]]
                assert exact(row,seam,0)==len(allowed)
                for w in range(2,min(4,n)+1):
                    brute=sum(len(set(x[p:p+w]))==w for x in allowed for p in range(n-w+1))
                    assert exact(row,seam,w)==brute,(row,seam,w,brute)
                    checked+=1
    return checked


def main():
    start=time.monotonic()
    checks=small()
    rows=load_corpus()
    result={}
    rates=[]
    for panel,row in zip(PANELS,rows):
        d=exact(row[24:],row[23],0)
        m=exact(row[24:],row[23],30)
        value=Fraction(m,d)
        result[panel]=dict(legal=d,marked=m,mean=float(value))
        rates.append(value)
    pairs=sum(a*b for a,b in combinations(rates,2))
    simulated=[]
    for k in range(999):
        packet=draw(rows,"N",k)
        nums=[sum(len(set(row[i:i+30]))==30 for i in range(24,len(row)-29))
              for row in packet]
        simulated.append(nums+[sum(a*b for a,b in combinations(nums,2))])
    means=[sum(x)/999 for x in zip(*simulated)]
    result.update(pairs=str(pairs),expected=float(pairs),mean_draws=means,checks=checks,
                  seconds=time.monotonic()-start)
    print(checks,[float(v) for v in rates],float(pairs),means,result["seconds"])
    (OUT/"exact.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
