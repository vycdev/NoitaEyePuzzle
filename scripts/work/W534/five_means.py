"""Portable five-mean screen for W534 synthetic profiles. No target data loading."""
import json
import math
from pathlib import Path

MODEL = Path('results/work/W534/five_means.json')


def evaluate(model, language, rows):
    """Rows are the nine unnormalized integer sign counts in bins 1,2,3,4,5+."""
    if len(rows)!=9 or any(len(row)!=5 for row in rows):
        raise ValueError('expected nine five-bin panel count rows')
    lengths = model['lengths']
    for n,row in zip(lengths,rows):
        used = sum(k*v for k,v in enumerate(row,1))
        if (any(type(x) is not int or x<0 for x in row) or sum(row)>83 or used>n
                or (not row[4] and used!=n) or not sum(row)):
            raise ValueError('invalid occupancy counts')
    mu = [sum(x/n for x,n in zip(c,lengths))/9 for c in zip(*rows)]
    params = model[language]
    scores = []
    for arm in model.get('arms',('scaled','packet')):
        part = params[arm]
        d = [x-m for x,m in zip(mu,part['mu'])]
        q = math.fsum(d[i]*v*d[j] for i,r in enumerate(part['precision']) for j,v in enumerate(r))
        scores.append(-.5*(part['logdet']+q))
    score = scores[0]-max(scores[1:])
    return score,score>params['cut']


def raw_model(samples,cut):
    from statistics import fmean, variance
    from gaussian import inverse
    params = dict(cut=cut)
    def covariance(u,v):
        a,b = fmean(u),fmean(v)
        return math.fsum((x-a)*(y-b) for x,y in zip(u,v))/(len(u)-1)
    penalty = [.1*variance(c) for c in zip(*sum(samples.values(),[]))]
    for arm in samples:
        cols = list(zip(*samples[arm]))
        cov = [[covariance(u,v)+(penalty[i] if i==j else 0)
                for j,v in enumerate(cols)] for i,u in enumerate(cols)]
        inv,ld = inverse(cov)
        params[arm] = dict(mu=list(map(fmean,cols)),precision=inv,logdet=ld)
    return params


def export():
    from time import perf_counter
    from packets import ARMS, LANG, OUT, L, bins, load, save
    from balanced import model
    from profiles import profile
    start = perf_counter()
    balanced = json.loads((OUT/'balanced.json').read_text())['results']
    out = dict(lengths=L)
    audit = {}
    for lang in LANG:
        score,cut = model(lang)
        assert abs(cut-balanced[lang]['cut'])<1e-10
        samples = {}
        for arm in ARMS:
            samples[arm] = [[sum(col)/9 for col in zip(*[[v/len(w) for v in bins(w)] for w in wires])]
                            for wires in load(lang+'-train-'+arm)]
        out[lang] = raw_model(samples,cut)
        exported = json.loads(json.dumps(out))
        errors = []
        for split in ('train','test'):
            for arm in ARMS:
                for wires in load(f'{lang}-{split}-{arm}'):
                    rows = list(map(bins,wires))
                    value,label = evaluate(exported,lang,rows)
                    x,y = score(profile(rows))
                    assert label==(x>cut)==(y>cut)
                    errors.append(max(abs(value-x),abs(value-y)))
        assert max(errors)<1e-7
        audit[lang] = dict(cases=len(errors),max_error=max(errors))
    save('five_means',out)
    save('export_check',dict(audit=audit,seconds=perf_counter()-start))


if __name__=='__main__':
    export()
