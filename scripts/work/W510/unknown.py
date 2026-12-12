"""One language-unsupplied score, protecting all named negative strata."""
import math
import time
from collections import Counter
from moments import parameters, pools
from strata import budgets
from audit import allocate
from screen import L, LANG, rng_for, generate, emit, occupancy, save
from train import ALL
from validate import load

TYPES = ALL+['packet','matched']


def score(obs,models):
    keys = [str(d*128+s) for d,s in obs]
    pos,neg = [],[]
    probs = [[],[]]
    for floor,tables in models:
        for a,t in tables.items():
            terms = [row.get(k,floor) for row,k in zip(t['logp'],keys)]
            norm = t['acceptance']
            (pos if a=='scaled' else neg).append(math.fsum(terms)-math.log(norm))
            probs[int(a!='scaled')].append(math.prod(math.exp(x) for x in terms)/norm)
    log = max(pos)-max(neg)
    ratio = max(probs[0])/max(probs[1])
    assert abs(log-math.log(ratio))<1e-10
    return log,ratio


def design(rng,block,arm,par):
    if arm=='uniform':
        return ['A'*n for n in L],[{}]*9
    words = generate(rng,block)
    if arm in ('packet','matched'):
        ref = 'expected' if arm=='packet' else 'ranked'
        freq = Counter(''.join(words))
        banks = [budgets(w,ref,freq,par[1]) for w in words]
        assert banks == [allocate(w,ref,freq,par[1],None) for w in words]
    else:
        banks = [pools(w,arm,par) for w in words]
    return words,banks


def sample(lang,arm,texts,par,models):
    i = 0
    data = []
    audit = []
    for block in (texts[16:24],texts[24:]):
        start = i
        values = []
        rejected = 0
        while len(values)<1024:
            assert i<10000
            rng = rng_for(lang+'-blindlang-'+arm,i)
            i += 1
            words,banks = design(rng,block,arm,par)
            if None in banks:
                rejected += 1
                continue
            wires = [emit(rng,w,b) for w,b in zip(words,banks)]
            if len(set(b''.join(wires)))==83:
                values.append(score(list(map(occupancy,wires)),models))
        data.append(values)
        audit.append(dict(proposals=i-start,infeasible=rejected))
    print(lang,arm,i,flush=True)
    return data,audit


def main():
    start = time.perf_counter()
    models = [load(l) for l in LANG]
    audit = {}
    scores = {}
    cuts = {}
    ratios = []
    for lang in LANG:
        texts,par = parameters(lang)
        for arm in TYPES:
            key = lang+'-'+arm
            (cal,scores[key]),audit[key] = sample(lang,arm,texts,par,models)
            if arm!='scaled':
                cuts[key] = sorted(x for x,r in cal)[998]
                ratios.append(sorted((r for x,r in cal),reverse=True)[25])
    cutoff = max(cuts.values())
    ratio = max(ratios)
    calls = {}
    gaps = []
    passed = True
    for key,vals in scores.items():
        calls[key] = sum(x>cutoff for x,r in vals)
        assert all((x>cutoff)==(r>ratio) for x,r in vals)
        gaps.extend(abs(x-cutoff) for x,r in vals)
        passed &= calls[key]>=820 if key.endswith('scaled') else calls[key]<=51
    assert min(gaps)>1e-10
    print(calls,passed,flush=True)
    save('unknown',dict(audit=audit,thresholds=cuts,cutoff=cutoff,minimum_gap=min(gaps),
                        calls=calls,passed=passed,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
