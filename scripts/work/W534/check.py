"""Recount via frequencies, covariance via raw moments, likelihood via Cholesky."""
import json
import math
import time
from collections import Counter
from statistics import fmean, stdev
from operator import mul
from packets import OUT, ARMS, LANG, L, save, load, rng
from profiles import data


def independent(packet):
    cols = list(zip(*packet))
    def moment(a,b):
        u,v = cols[a],cols[b]
        return (math.fsum(x*y for x,y in zip(u,v))-sum(u)*sum(v)/9)/8
    return [x for row in packet for x in row]+[moment(i,i) for i in range(5)]+[
            moment(i,j) for i in range(5) for j in range(i+1,5)]


def recount(lang):
    samples = {}
    primary = data(lang)
    for split in ('train','test'):
        for arm in ARMS:
            tag = '-'.join([lang,split,arm])
            rows = []
            for wires in load(tag):
                assert set(b''.join(wires))==set(range(83))
                packet = []
                for n,w in zip(L,wires):
                    assert len(w)==n and w[0]==66 and all(a!=b for a,b in zip(w,w[1:]))
                    counts = Counter(min(5,k) for k in Counter(w).values())
                    packet.append([counts[k]/n for k in range(1,6)])
                rows.append(packet)
            indices = []
            for i in range(9):
                r = rng(tag+'-mix',i)
                idx = list(range(len(rows)))
                for j in reversed(range(1,len(idx))):
                    k = r.randrange(j+1)
                    idx[k],idx[j] = idx[j],idx[k]
                indices.append(idx)
            mixed = [[rows[k][i] for i,k in enumerate(ids)] for ids in zip(*indices)]
            for kind,group in [('intact',rows),('mixed',mixed)]:
                key = split,arm,kind
                samples[key] = list(map(independent,group))
                assert max(abs(x-y) for a,b in zip(samples[key],primary[key])
                           for x,y in zip(a,b))<1e-14
    return samples


def chol(a):
    rows = []
    for i,c in enumerate(a):
        l = []
        for j in range(i):
            l.append((c[j]-sum(map(mul,l,rows[j])))/rows[j][-1])
        l.append(math.sqrt(c[i]-sum(map(mul,l,l))))
        rows.append(l)
    return rows


def verifier(groups, ridge=.1,shared=False):
    # Work in original units with diagonal penalty ridge * pooled variance.
    keep = [(i,stdev(c)) for i,c in enumerate(zip(*sum(groups,[]))) if min(c)<max(c)]
    means,covs = [],[]
    for rows in groups:
        cols = list(zip(*rows))
        m = [fmean(c) for c in cols]
        means.append(m)
        covs.append([[(math.fsum(map(mul,cols[i],cols[j]))-len(rows)*m[i]*m[j])/(len(rows)-1)
                       + (ridge*s*s if i==j else 0) for j,_ in keep] for i,s in keep])
    if shared:
        covs = [[[fmean(p) for p in zip(x,y)] for x,y in zip(*covs)]]*2
    factors = list(map(chol,covs))
    logs = [math.fsum(math.log(row[-1]) for row in l) for l in factors]
    def score(row):
        parts = []
        for mu,l,ld in zip(means,factors,logs):
            y = []
            for (i,_),a in zip(keep,l):
                y.append((row[i]-mu[i]-sum(map(mul,a,y)))/a[-1])
            parts.append(-ld-.5*math.fsum(map(mul,y,y)))
        return parts[0]-max(parts[1:])
    return score


def main():
    start = time.perf_counter()
    raw = json.loads((OUT/'scores.json').read_text())
    summary = json.loads((OUT/'primary.json').read_text())['results']
    receipt = {}
    for lang in LANG:
        samples = recount(lang)
        for width in (45,50,60):
            for fitkind in ('intact','mixed'):
                name = f'{lang}-{width}-{fitkind}'
                train = [[x[:width] for x in samples['train',a,fitkind]] for a in ARMS]
                score = verifier(train)
                cal = list(map(score,train[1]))
                threshold = sorted(cal,reverse=True)[25]
                errors = [abs(x-y) for x,y in zip(cal,raw[name]['cal'])]
                for test in raw[name]:
                    if test=='cal':
                        continue
                    s = [[score(x) for x in samples['test',a,test]] for a in ARMS]
                    ref = raw[name][test]
                    stats = summary[name][test]
                    for x,y in zip(sum(s,[]),sum(ref,[])):
                        errors.append(abs(x-y))
                        assert (x>threshold)==(y>stats['cut'])
                    assert [sum(x>threshold for x in v) for v in s]==stats['calls']
                    assert [sum(x>sorted(s[1])[243] for x in s[0]),
                            sum(y>=sorted(s[0])[51] for y in s[1])]==stats['frontier']
                assert max(errors)<1.e-7
                receipt[name] = dict(n=len(errors),max_error=max(errors))
                print(name,max(errors),flush=True)
    save('check',dict(scores=receipt,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
