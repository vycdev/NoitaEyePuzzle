"""Tail audit. Store only sorted decoy scores in ignored bulk."""
from array import array
from bisect import bisect_left,bisect_right
import json
import math
import sys
import time
from replay import rebuild_chain,Replay,pct
from design import G,R,Chain,rng,books,judge,pin,save

B = 200000
M = (10,100,1000)


def generate(cell):
    lang,k = cell[:2],int(cell[2])
    tic = time.monotonic()
    assert pin(G/'table.json')==json.loads((R/'freeze.json').read_text())['table']
    model = json.loads((G/'table.json').read_text())[lang]
    rows = books(lang)
    test = rows[30:]
    chain,ind = Chain(test,k),rebuild_chain(test,k)
    alt = Replay(rows[:20],27 if lang=='EN' else 30)
    r = rng('tails',cell)
    scores = []
    error = 0
    hits = 0
    source = '\n'.join(test)
    for i in range(B):
        if i%1000==0:
            s = r.getstate()
        x,j = chain.sample(r)
        score = judge.score(model,x)
        if i%1000==0:
            other = rng('check')
            other.setstate(s)
            assert ind(other)==(x,j) and other.getstate()==r.getstate()
            error = max(error,abs(score-alt.score(x)))
            assert error<1e-12
        if x in source:
            hits += 1
        scores.append(score)
        if (i+1)%50000==0:
            print(cell,i+1,time.monotonic()-tic,flush=True)
    path = G/(cell+'.bin')
    path.write_bytes(array('d',sorted(scores)).tobytes())
    save(R/(cell+'.json'),dict(pin=pin(path),n=B,error=error,hits=hits))


if __name__=='__main__' and sys.argv[1]=='generate':
    for name in sys.argv[2:]:
        generate(name)


def superseded(m):
    q = -math.expm1(math.log(31/32)/m)
    assert abs((1-q)**m-31/32)<1e-12
    alpha = .05/24
    k = 0
    mass = math.exp(B*math.log1p(-q))
    cumulative = 0.
    while cumulative+mass<=alpha:
        cumulative += mass
        k += 1
        mass *= (B-k+1)*q/(k*(1-q))
    # Independent log-combinations using exact integer binomial coefficients.
    cdf = lambda j: sum(math.exp(math.log(math.comb(B,i))+i*math.log(q)+
                                 (B-i)*math.log(1-q)) for i in range(j))
    assert abs(cdf(k)-cumulative)<1e-11 and cdf(k)<=alpha<cdf(k+1)
    return dict(q=q,k=k,cdf=cumulative,next=cumulative+mass)


def natural(rows,model,size):
    alt = Replay(rows[:20],size)
    scores = []
    error = 0.
    for row in rows[30:]:
        seen,rare,default = model['logs'],model['rare'],model['default']
        logs = [seen.get(row[j:j+5],rare.get(row[j:j+4],default))
                for j in range(len(row)-4)]
        total = math.fsum(logs[:1023])
        for j in range(len(row)-1026):
            if j:
                total += logs[j+1022]-logs[j-1]
            if j==0 or row[j-1]==' ':
                s = total/1023
                if len(scores)%100==0 or j==0:
                    error = max(error,abs(s-alt.score(row[j:j+1027])))
                scores.append(s)
    assert error<1e-10
    return sorted(scores),error


def hyper_good(good,draw):
    # Probability of drawing only smaller scores, without replacement.
    # Update C(good,draw)/C(B,draw) downwards from good=B.
    weights = {B:1.}
    p = 1.
    for g in range(B-1,max(-1,min(good)-1),-1):
        p *= max(0,1-draw/(g+1))
        weights[g] = p
    for g in [min(good),max(good),B-draw,B-1]:
        if g in weights:
            assert abs(weights[g]-math.comb(g,draw)/math.comb(B,draw))<1e-12
    return weights


def stats(x):
    return [pct(x,p) for p in (0,.001,.01,.1,.5,.9,.99,.999,1)]


def boundary(m):
    q = -math.expm1(math.log(31/32)/m)
    alpha = .05/24
    k = 0
    mass = math.exp(B*math.log1p(-q))
    cumulative = 0.
    while 1-cumulative>alpha:
        cumulative += mass
        k += 1
        mass *= (B-k+1)*q/(k*(1-q))
    # Independent adjacent masses from exact combination coefficients,
    # then forward ratios, summing the small upper tail directly.
    def pmf(i):
        return math.exp(math.log(math.comb(B,i))+i*math.log(q)+(B-i)*math.log(1-q))
    term = pmf(k)
    total = term
    for j in range(k+1,B+1):
        term *= (B-j+1)*q/(j*(1-q))
        total += term
        if term<1e-22:
            assert (B-j)*term < 1e-15
            break
    assert abs(total-(1-cumulative))<1e-11
    assert total+1e-15<=alpha<total+pmf(k-1)
    return dict(q=q,k=k,tail=total,previous=total+pmf(k-1))


def analyze(legacy=False):
    models = json.loads((G/'table.json').read_text())
    out = {}
    for lang in ('EN','FI'):
        model = models[lang]
        floor = model['floor']
        p,err = natural(books(lang),model,27 if lang=='EN' else 30)
        tpr = 1-bisect_right(p,floor)/len(p)
        for k in ('2','3'):
            cell = lang+k
            path = G/(cell+'.bin')
            assert pin(path)==json.loads((R/(cell+'.json')).read_text())['pin']
            d = list(array('d',path.read_bytes()))
            assert len(d)==B and sorted(d)==d
            fpr = 1-bisect_right(d,floor)/B
            smaller = [bisect_left(d,x) for x in p]
            tied = sum(bisect_right(d,x+1e-10)-bisect_left(d,x-1e-10) for x in p)
            result = dict(eligible=len(p),p=stats(p),d=stats(d),maxError=err,
                          passP=tpr,passD=fpr,tiesWithinTolerance=tied)
            for m in M:
                limit = superseded(m) if legacy else boundary(m)
                j = limit['k']
                a,b = (d[j-1],d[-j]) if j else (math.inf,-math.inf)
                below = bisect_right(p,a+1e-10)/len(p)
                above = 1-bisect_left(p,b-1e-10)/len(p)
                weights = hyper_good(smaller,m-1)
                wr = math.fsum((g/B)**(m-1) for x,g in zip(p,smaller) if x>floor)/len(p)
                wor = math.fsum(weights[g] for x,g in zip(p,smaller) if x>floor)/len(p)
                no_call = 1-tpr
                logno = math.log1p(-fpr)*m/math.log(10)
                missed = B-bisect_right(d,floor)
                finite_none = math.comb(B-missed,m)/math.comb(B,m)
                result[str(m)] = dict(limit=limit,cut=[a,b] if j else None,lowerTail=below,
                                 upperTail=above,both=min(1.,below+above),rankWR=wr,
                                 rankWOR=wor,log10NullSilence=logno,nullWOR=1-finite_none,
                                 wrongWR=1-wr-no_call*(1-fpr)**(m-1),
                                 singlePPV=tpr/(tpr+(m-1)*fpr))
            out[cell] = result
            print(cell,result)
    if legacy:
        save(R/'tails_superseded.json',out)
    else:
        old = json.loads((R/'tails_superseded.json').read_text())
        for c in out:
            for m in map(str,M):
                for key in ('lowerTail','upperTail','both'):
                    assert out[c][m][key]>=old[c][m][key]
                assert out[c][m]['rankWR']==old[c][m]['rankWR']
        save(R/'tails.json',out)


if __name__=='__main__' and sys.argv[1] in ('analyze','legacy'):
    analyze(sys.argv[1]=='legacy')
