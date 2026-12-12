"""Average exact finite sign laws over shared source samples, validate on new draws."""
import math
import time
from collections import Counter
from statistics import mean, stdev
from screen import (LANG, book, source, save, rng_for, generate, allocate, emit,
                    features, occupancy)
from strata import budgets
from law import UPPER, tiny, conditional, forward, histogram

ARMS = ['scaled','fixed','static','expected','ranked','quota']
DIAG = [0,4,7,9]


def parameters(lang):
    texts,freq,pin = source(lang)
    alphabet = sorted(set(freq).union(''.join(texts)))
    windows = [r[i:i+114] for r in book(lang)[0][:16] for i in range(0,len(r)-113,114)]
    quota = round(mean(sum(allocate(w,freq,'scaled')[0].values()) for w in windows))
    return texts,(freq,alphabet,quota)


def pools(word,arm,par):
    freq,alphabet,quota = par
    if arm!='quota':
        return budgets(word,arm,freq,alphabet)
    f = Counter(word)
    b = {c:1+int(c+c in word) for c in f}
    if not sum(b.values())<=quota<=5*len(f):
        return None
    seats = quota-sum(b.values())
    # One ordered list of marginal priorities, checked against greedy allocation.
    ranks = sorted((3*k-f[c],c) for c in b for k in range(b[c],5))
    check = Counter(b)
    check.update(c for _,c in ranks[:seats])
    for _ in range(seats):
        c = min((c for c in b if b[c]<5),key=lambda c:(3*b[c]-f[c],c))
        b[c] += 1
    assert b==check and sum(b.values())==quota
    return b


def summarize(rows):
    weight = sum(r[0] for r in rows)
    def average(xs):
        return sum(p*x for (p,*rest),x in zip(rows,xs))/weight
    mu = [average(col) for col in zip(*(r[1] for r in rows))]
    draw = [average(col) for col in zip(*(r[2] for r in rows))]
    variation = [average((x[a]-mu[a])*(x[b]-mu[b]) for _,x,*_ in rows) for a,b in UPPER]
    cov = [x+y for x,y in zip(draw,variation)]
    return dict(n=len(rows), coverage=weight/len(rows), mu=mu, covariance=cov,
                unconditional=list(map(mean,zip(*(r[3] for r in rows)))),
                sd=[math.sqrt(cov[i]) for i in DIAG],
                draw_share=[draw[i]/cov[i] for i in DIAG])


def estimate(lang,par,sources,arm):
    rows = []
    error = 0.
    for words in sources:
        banks = [pools(w,arm,par) for w in words]
        if None in banks:
            continue
        h = [histogram(w,b) for w,b in zip(words,banks)]
        row = conditional(h)
        if len(rows)<3:
            p,mu,cov = forward(h)
            error = max(error,max(abs(a-b) for a,b in zip([p]+mu+cov,[row[0]]+row[1]+row[2])))
            assert error<1e-8
        rows.append(row)
    report = summarize(rows)
    report['forward_error'] = error
    print(lang,arm,len(rows),round(report['coverage'],4),[round(x,4) for x in report['mu']],
          [round(x,3) for x in report['draw_share']],flush=True)
    return report


def validate(lang,par,texts,arm):
    xs = []
    invalid = 0
    for i in range(10000):
        rng = rng_for(f'{lang}-verify-{arm}',i)
        words = generate(rng,texts)
        banks = [pools(w,arm,par) for w in words]
        if None in banks:
            invalid += 1
            continue
        wires = [emit(rng,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))==83:
            xs.append(features(list(map(occupancy,wires))))
            if len(xs)==512:
                return xs,dict(proposals=i+1,infeasible=invalid,means=list(map(mean,zip(*xs))),
                               sd=list(map(stdev,zip(*xs))))
    raise RuntimeError('validation cap')


def square(values):
    m = [[0.]*4 for _ in range(4)]
    for (a,b),v in zip(UPPER,values):
        m[a][b] = m[b][a] = v
    return m


def cholesky(m):
    low = [[0.]*4 for _ in range(4)]
    for i in range(4):
        for j in range(i+1):
            v = m[i][j]-sum(a*b for a,b in zip(low[i],low[j]))
            low[i][j] = math.sqrt(v) if i==j else v/low[j][j]
    return low


def whiten(x,low):
    z = []
    for i,row in enumerate(low):
        z.append((x[i]-sum(a*b for a,b in zip(row,z)))/row[i])
    return z


def solve(m,x):
    # Independent Gaussian elimination for checking every discriminant.
    a = [r+[v] for r,v in zip(m,x)]
    for i in range(4):
        a[i] = [v/a[i][i] for v in a[i]]
        for j in range(4):
            if i!=j:
                a[j] = [v-a[j][i]*u for u,v in zip(a[i],a[j])]
    return [row[-1] for row in a]


def diagnosis(arms,model,sample):
    m = square(list(map(mean,zip(*(model[a]['covariance'] for a in arms)))))
    low = cholesky(m)
    mus = [model[a]['mu'] for a in arms]
    coefficients = [solve(m,u) for u in mus]
    confusion = []
    for arm in arms:
        row = [0]*len(arms)
        for x in sample[arm]:
            scores = [sum(z*z for z in whiten([a-b for a,b in zip(x,u)],low)) for u in mus]
            decision = scores.index(min(scores))
            linear = [sum(w*(2*a-b) for a,b,w in zip(x,u,c)) for u,c in zip(mus,coefficients)]
            assert decision==linear.index(max(linear))
            row[decision] += 1
        confusion.append(row)
    return confusion


def main():
    start = time.perf_counter()
    report = dict(tiny=tiny(),order=ARMS)
    for lang in LANG:
        texts,par = parameters(lang)
        sources = [generate(rng_for(lang+'-moments',i),texts) for i in range(512)]
        model = {a:estimate(lang,par,sources,a) for a in ARMS}
        sample,audit = {},{}
        for a in ARMS:
            sample[a],audit[a] = validate(lang,par,texts,a)
        confusion = diagnosis(ARMS,model,sample)
        binary = {a:diagnosis(['scaled',a],model,sample) for a in ARMS[1:]}
        print(lang,par[-1],confusion,binary,flush=True)
        report[lang] = dict(quota=par[-1],model=model,validation=audit,
                            confusion=confusion,binary=binary)
    report['seconds'] = time.perf_counter()-start
    save('moments',report)


if __name__=='__main__':
    main()
