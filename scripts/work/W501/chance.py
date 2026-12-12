"""Rigorous upper probability for a fixed decision applied to 24 independent pairs."""
import json, math
from collections import Counter
from fractions import Fraction
from audit import separate
from certificate import DEN, GRID, certify, merge, panel, table
from source import L, MASK, OUT
from source import Book, top
from itertools import product

def feasible(book):
    s,p = book.streams['W']
    partial = [0]
    for c in s:
        partial.append(partial[-1]+c.isdigit())
    counts = [Counter(partial[i+n]-partial[i] for i in p) for n in L]
    totals = Counter({0:1})
    for a in counts:
        out = Counter()
        for i,u in totals.items():
            for j,v in a.items():
                out[i+j]+=u*v
        totals = out
    possible = book.dp[0]
    assert sum(totals.values())==book.starts**9
    return dict(word=[min(totals),max(totals)],doubles=[min(possible),max(possible)],
                excluded=sorted(set(totals)-set(possible)),
                acceptance=sum(v for k,v in totals.items() if k in possible)/book.starts**9)

def pairtail(p,q,n=24,target=18,limit=2):
    # Minimal joint overlap, with both probabilities on the same integer grid.
    d = math.lcm(p.denominator,q.denominator)
    x,y = int(p*d),int(q*d)
    both = max(0,x+y-d)
    only_w,only_r,neither = x-both,y-both,d-x-y+both
    z = 0
    for b in range(limit+1):
        for r in range(limit-b+1):
            t = n-b-r
            for w in range(max(0,target-b),t+1):
                z+=math.comb(n,b)*math.comb(n-b,r)*math.comb(t,w)*both**b*only_r**r*only_w**w*neither**(t-w)
    return Fraction(z,d**n)

def tiny():
    for x,y in [(1,2),(2,2),(4,3),(4,1)]:
        scores = []
        for b in range(max(0,x+y-5),min(x,y)+1):
            cells = [(1,1)]*b+[(1,0)]*(x-b)+[(0,1)]*(y-b)+[(0,0)]*(5-x-y+b)
            z = sum(sum(a)>=3 and sum(c)<=1 for row in product(cells,repeat=5) for a,c in [zip(*row)])
            scores.append(Fraction(z,5**5))
        assert scores==sorted(scores,reverse=True)
        assert scores[0]==pairtail(Fraction(x,5),Fraction(y,5),5,3,1)

def upper(tab,roots,grid):
    total = sum(tab.values())
    rows = []
    for j in sorted(tab):
        q,r = divmod(j,GRID)
        ratio = (roots[r]<<q) if q>=0 else (roots[r]>>-q)
        rows.append((ratio,tab[j]))
    used = spent = index = 0
    top = Fraction(-1)
    for i in range(grid):
        budget = total*DEN*(i+1)
        while index<len(rows):
            x,w = rows[index]
            if (spent+x*w)*grid>budget:
                break
            spent+=x*w
            used+=w
            index+=1
        p = Fraction(used,total)
        if index<len(rows):
            p+=Fraction(budget-spent*grid,grid*total*x)
        q = Fraction(i,grid)
        z = pairtail(p,q)
        if z>top:
            top=z
            best = dict(index=i,grid=grid,p=float(p),q=float(q),upper=float(z),
                        numerator=z.numerator,denominator=z.denominator)
    return best

def run():
    tiny()
    res = {lang:feasible(Book(lang)) for lang in ['EN','FI']}
    print(res,flush=True)
    dev,test = separate('FI')
    codes = top(dev)
    seq = [0 if w in codes else len(w) for w in test]
    roots = table()
    tab = merge([panel(seq,n,m) for n,m in list(zip(L,MASK))[4:]])
    z = certify(tab,roots)
    assert z==json.loads((OUT/'certificate.json').read_text())['held']
    p = Fraction(z['numerator'],z['denominator'])
    res['at_1_12']=float(sum(math.comb(24,i)*p**i*(1-p)**(24-i) for i in range(18,25)))
    res['any']=upper(tab,roots,1000)
    print(res['at_1_12'],res['any']['upper'])
    (OUT/'chance.json').write_text(json.dumps(res,indent=2)+'\n')

if __name__=='__main__':
    run()
