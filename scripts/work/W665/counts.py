"""Follow-up A and primary tails. Exact integer mass on every threshold."""
from collections import Counter
import itertools
from math import comb
import time

import primary as p
import audit665 as replay

C = [[comb(i,j) for j in range(i+1)] for i in range(max(p.N)+1)]
LABELS = ['max','E','MFL']


def binomial(a,b,n):
    # Numerators under denominator (a+b)^n.
    return [comb(n,j)*a**j*b**(n-j) for j in range(n+1)]


def bounded(weights,cap,n):
    prev = [1]+[0]*n
    for m,w in enumerate(weights):
        powers = [w**j for j in range(cap+1)]
        values = [0]*(n+1)
        for k in range(min(n,(m+1)*cap)+1):
            values[k] = sum(C[k][j]*prev[k-j]*powers[j]
                            for j in range(max(0,k-m*cap),min(k,cap)+1))
        prev = values
    return prev


def log_derivative(sums,cap,n):
    # Exponential series L = f'/f, f(x)=sum_{0<=i<=cap} x^i/i!
    # F = product f(w*x) so F' = F sum w*L(w*x).
    L,combined,F = [],[],[1]
    for j in range(n):
        L.append(int(j<cap) - sum(C[j][i]*L[j-i] for i in range(1,min(cap,j)+1)))
        combined.append(sums[j]*L[j])
        F.append(sum(C[j][i]*F[j-i]*v for i,v in enumerate(combined) if v))
    return F


def maximum(weights,lengths):
    top = max(lengths)
    sums = [sum(w**j for w in weights) for j in range(1,top+1)]
    cdfs = {n:[] for n in lengths}
    for cap in range(top+1):
        exact = bounded(weights,cap,top)
        assert exact==log_derivative(sums,cap,top)
        for n in lengths:
            if cap<=n:
                cdfs[n].append(exact[n])
    result = {}
    for n,vals in cdfs.items():
        assert vals[-1]==sum(weights)**n
        result[n] = [b-a for a,b in zip([0]+vals,vals)]
    return result


def tiny():
    total = 0
    cases = 0
    for weights in ([1,1],[1,1,1],[1,1,1,1],[1,2,3],[2,1,2,1]):
        M = maximum(weights,range(1,9))
        alphabet = list(range(len(weights)))
        for n in range(1,9):
            counts = [[0]*(n+1) for _ in range(3)]
            for seq in itertools.product(alphabet,repeat=n):
                w = 1
                for x in seq:
                    w *= weights[x]
                counts[0][max(Counter(seq).values())] += w
                counts[1][seq.count(0)] += w
                counts[2][sum(x%2 for x in seq)] += w
                total += 1
            assert counts[0]==M[n]
            assert counts[1]==binomial(weights[0],sum(weights[1:]),n)
            assert counts[2]==binomial(sum(weights[1::2]),sum(weights[::2]),n)
            cases += 1
    return dict(words=total,cases=cases)


def census(book,ids,n):
    freq = [[0]*(n+1) for _ in LABELS]
    for i in ids:
        s = book[i]
        counts = [s[:n].count(j) for j in range(26)]
        ten = sum(counts[j] for j in p.TEN)
        for k in range(n-1,len(s)):
            if k>=n:
                a,b = s[k-n],s[k]
                counts[a] -= 1
                counts[b] += 1
                ten += (b in p.TEN)-(a in p.TEN)
            freq[0][max(counts)] += 1
            freq[1][counts[4]] += 1
            freq[2][ten] += 1
    return freq


def recount(book,ids,n):
    tally = [Counter() for _ in LABELS]
    for i in ids:
        s = book[i]
        for j in range(len(s)-n+1):
            word = s[j:j+n]
            h = Counter(word)
            tally[0][max(h.values())] += 1
            tally[1][h['E']] += 1
            tally[2][sum(h[c] for c in 'ETOANIRSHD')] += 1
    return [[h[k] for k in range(n+1)] for h in tally]


def tails(mass):
    return list(itertools.accumulate(mass[::-1],initial=0))[::-1]


def rank_rate(parent,null):
    # Integrate over every verse start and every possible iid string.
    below = 0
    twice = 0
    for w,f in zip(parent,null):
        twice += w*(2*below+f)
        below += f
    return twice/(2*sum(parent)*below)


def main():
    before = time.process_time()
    test = tiny()
    print('tiny',test,flush=True)
    train = range(1,17)
    testset = range(17,51)
    book = p.english()
    check = replay.parse()
    assert book=={i:bytes(ord(x)-65 for x in s) for i,s in check.items()}
    text = ''.join(check[i] for i in train)
    weights = {'uniform':[1]*26,'training':[text.count(c) for c in replay.ALPH]}
    distributions = {n:{} for n in p.N}
    for law,w in weights.items():
        mx = maximum(w,p.N)
        a = w[4]
        b = sum(w[j] for j in p.TEN)
        for n in p.N:
            den = sum(w)**n
            data = [mx[n],binomial(a,sum(w)-a,n),binomial(b,sum(w)-b,n)]
            for pmf in data:
                assert min(pmf)>=0 and sum(pmf)==den
            distributions[n][law] = data
            p.save(p.OUT/f'tails_{law}{n}.json',
                   dict(denominator=den,**{key:tails(m) for key,m in zip(LABELS,data)}))
        print(law, time.process_time()-before,flush=True)
    for n in p.N:
        h = census(book,train,n)
        g = census(book,testset,n)
        assert h==recount(check,train,n)
        assert g==recount(check,testset,n)
        cells = {}
        for j,label in enumerate(LABELS):
            cutoff = max(k for k,u in enumerate(tails(h[j])) if 20*u>=19*sum(h[j]))
            row = dict(minimum=cutoff,train=[sum(h[j][cutoff:]),sum(h[j])],
                       test=[sum(g[j][cutoff:]),sum(g[j])])
            for law,d in distributions[n].items():
                row[law] = dict(pass_rate=sum(d[j][cutoff:])/sum(d[j]),
                                win=rank_rate(g[j],d[j]))
            cells[label] = row
        test[n] = dict(cells=cells,train=h,test=g)
        print(n,cells,flush=True)
    p.save(p.OUT/'census.json',{str(k):v for k,v in test.items()})
    print('CPU',time.process_time()-before)


if __name__ == '__main__':
    main()
