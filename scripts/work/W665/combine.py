"""G: exact Neyman-Pearson envelopes on the observed count summaries."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import comb, prod
import time

from counts import log_derivative, LABELS
import primary as p


def groups(weights,high):
    sums = [sum(w**j for w in weights) for j in range(1,high+1)]
    return [log_derivative(sums,cap,high) for cap in range(high+1)]


def joint(n,w,A,B,wanted):
    # w is E weight. A and B bound maxima within MFL minus E and
    # outside MFL. Pick positions for all three disjoint sets.
    triple = {}
    pair = Counter()
    marginal = [[0]*(n+1) for _ in range(3)]
    for e in range(n+1):
        first = comb(n,e)*w**e
        for a in range(n-e+1):
            b = n-e-a
            factor = first*comb(n-e,a)
            prev = 0
            for m in range(e,max(e,a,b)+1):
                cum = A[m][a]*B[m][b]
                if cum!=prev:
                    mass = (cum-prev)*factor
                    assert mass>0
                    pair[m,e] += mass
                    marginal[0][m] += mass
                    marginal[1][e] += mass
                    marginal[2][e+a] += mass
                    key = (m,e,e+a)
                    if wanted is None or key in wanted:
                        triple[key] = mass
                    prev = cum
    return pair,triple,marginal


def tiny():
    words = 0
    for weights in [[1,1,1,1],[1,2,3,4]]:
        A = groups(weights[1:3],8)
        B = groups(weights[3:],8)
        for n in range(1,9):
            counts = Counter()
            for word in product(range(4),repeat=n):
                key = (max(Counter(word).values()),word.count(0),n-word.count(3))
                counts[key] += prod(weights[x] for x in word)
                words += 1
            assert counts==joint(n,weights[0],A,B,None)[1]
    return words


def windows(book,ids,n):
    hist = Counter()
    for i in ids:
        x = book[i]
        h = [x[:n].count(j) for j in range(26)]
        ten = sum(h[j] for j in p.TEN)
        for end in range(n,len(x)+1):
            hist[max(h),h[4],ten] += 1
            if end<len(x):
                a,b = x[end-n],x[end]
                h[a] -= 1
                h[b] += 1
                ten += int(b in p.TEN)-int(a in p.TEN)
    return hist


def collapse(triple):
    pair = Counter()
    for (m,e,_),v in triple.items():
        pair[m,e] += v
    return pair


def rule(verse,other,null,den):
    # Integer costs q and benefits v. Need sum v*x >= 19/20 of all v.
    demand = Fraction(19*sum(verse.values()),20)
    order = sorted(verse,key=lambda k:(Fraction(null[k],verse[k]),k))
    value = cost = test = 0
    for j,key in enumerate(order):
        if value+verse[key]>=demand:
            break
        value += verse[key]
        cost += null[key]
        test += other[key]
    fraction = (demand-value)/verse[key]
    assert 0<fraction<=1
    objective = cost+null[key]*fraction
    # Lagrange lower bound. Cells outside observed support have zero
    # benefit and never contribute a negative reduced cost.
    q,v = null[key],verse[key]
    lower = (q*demand+sum(min(0,v*null[k]-q*b) for k,b in verse.items()))/v
    assert objective==lower
    return dict(observed=len(verse),full_cells=j,boundary=key,
                keep=[fraction.numerator,fraction.denominator],
                rate=float(objective/den),over_half=2*objective>den,
                test_retention=float((test+fraction*other[key])/sum(other.values())),
                exact_mass=[objective.numerator,objective.denominator*den])


def main():
    before = time.process_time()
    task = dict(words=tiny())
    book = p.english()
    census = json.loads((p.OUT/'census.json').read_text())
    hist = {}
    for n in p.N:
        h = windows(book,range(1,17),n)
        g = windows(book,range(17,51),n)
        for name,f in [('train',h),('test',g)]:
            for j in range(3):
                marg = [0]*(n+1)
                for k,v in f.items():
                    marg[k[j]] += v
                assert marg==census[str(n)][name][j]
        hist[n] = h,g
    training = json.loads((p.OUT/'paired.json').read_text())['training_histogram']
    for label,weights in [('training',training),('uniform',[1]*26)]:
        A = groups([w for i,w in enumerate(weights) if i in p.TEN and i!=4],max(p.N))
        B = groups([w for i,w in enumerate(weights) if i not in p.TEN],max(p.N))
        task[label] = {}
        for n,(h,g) in hist.items():
            pair,triple,marginal = joint(n,weights[4],A,B,h.keys()|g.keys())
            raw = json.loads((p.OUT/f'tails_{label}{n}.json').read_text())
            den = raw['denominator']
            for row,key in zip(marginal,LABELS):
                tail = raw[key]
                assert row==[u-v for u,v in zip(tail,tail[1:])]
            ans = {}
            for name,train,test,q in [('pair',collapse(h),collapse(g),pair),('triple',h,g,triple)]:
                ans[name] = dict(oracle=rule(test,test,q,den),learn=rule(train,test,q,den))
            assert ans['pair']['oracle']['rate']>=ans['triple']['oracle']['rate']
            task[label][n] = ans
            print(label,n,[(x['oracle']['rate'],x['learn']['rate'],x['learn']['test_retention'])
                           for x in ans.values()],time.process_time()-before,flush=True)
            if time.process_time()-before>600:
                raise TimeoutError('Remaining cells UNKNOWN')
    p.save(p.OUT/'joint.json',task)


if __name__ == '__main__':
    main()
