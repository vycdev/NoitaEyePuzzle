"""Audit out-of-sample calibration for six specified scores."""
from bisect import bisect_left, bisect_right
from collections import Counter
import json
import time
from packets import OUT, LANG, ARMS, bins, load, save
from gaussian import fit
from profiles import profile, mix
from check import verifier, independent

MODES = ('full','raw','moments','means','two','panel')


def transform(v,mode):
    if mode=='full':
        return [v]
    if mode=='raw':
        return [v[:45]]
    if mode=='moments':
        return [v[45:]]
    panels = [v[i:i+5] for i in range(0,45,5)]
    if mode=='panel':
        return panels
    avg = [sum(col)/9 for col in zip(*panels)]
    return [avg if mode=='means' else [sum(avg),avg[0]]]


def paired(train,mode):
    blocks = [list(zip(*(transform(v,mode) for v in group))) for group in train]
    models = [(fit([list(a),list(b)])[0],verifier([list(a),list(b)])) for a,b in zip(*blocks)]
    def score(v):
        x,y = 0.,0.
        for r,(first,second) in zip(transform(v,mode),models):
            x += first(r)
            y += second(r)
        return x,y
    return score


def rows_for(lang):
    data = {}
    for split in ('train','cal','same','later'):
        for arm in (('packet',) if split=='cal' else ARMS):
            tag = f'{lang}-independent-{split}-{arm}' if split!='train' else f'{lang}-train-{arm}'
            group = []
            for wires in load(tag,'generation' if split=='train' else 'independent'):
                rows = list(map(bins,wires))
                check = []
                for wire in wires:
                    hist = Counter(min(5,k) for k in Counter(wire).values())
                    check.append([hist[j]/len(wire) for j in range(1,6)])
                assert max(abs(x-y) for x,y in zip(profile(rows),independent(check)))<1e-14
                group.append(rows)
            data[split,arm] = list(map(profile,group))
            if split=='later':
                data['mix',arm] = list(map(profile,mix(group,tag)))
    return data


def summarize(scores,cut,old):
    p,n = scores
    ordered = sorted(n)
    auc = sum(bisect_left(ordered,x)+bisect_right(ordered,x) for x in p)/(2*len(p)*len(n))
    result = dict(auc=auc, calls=[sum(x>cut for x in g) for g in scores],
                  in_fit_calls=[sum(x>old for x in g) for g in scores],
                  neg95=ordered[1945],pos20=sorted(p)[409])
    return result


def evaluate(lang,mode,data,labels):
    score = paired([data['train',a] for a in ARMS],mode)
    error = 0.
    def scores(split,arm):
        nonlocal error
        vals = [score(v) for v in data[split,arm]]
        error = max(error,max(abs(x-y) for x,y in vals))
        assert error<1e-7
        return [x for x,y in vals]
    old = sorted(scores('train','packet'))[486]
    cut = sorted(scores('cal','packet'))[3891]
    result = dict(old=old,cut=cut)
    gap = float('inf')
    for split in ('same','later','mix'):
        s = [scores(split,a) for a in ARMS]
        gap = min(gap,min(min(abs(x-cut),abs(x-old)) for group in s for x in group))
        assert gap>1e-7
        r = result[split] = summarize(s,cut,old)
        if split!='mix':
            r['runos'] = {}
            for arm,values in zip(ARMS,s):
                tags = labels[f'{lang}-independent-{split}-{arm}']
                r['runos'][arm] = [[sum(x>cut and i==j for x,i in zip(values,tags)),tags.count(j)]
                                   for j in range(14 if split=='same' else 20)]
    result.update(max_error=error,gap=gap)
    print(lang,mode,old,cut,*[result[t]['calls'] for t in ('same','later','mix')],flush=True)
    return result


def main():
    start = time.perf_counter()
    labels = json.loads((OUT/'independent.json').read_text())['labels']
    result = {}
    for lang in LANG:
        data = rows_for(lang)
        for mode in MODES:
            result[lang+'-'+mode] = evaluate(lang,mode,data,labels)
    save('transfer',dict(results=result,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
