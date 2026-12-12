import time
from itertools import combinations
from packets import rng, L, LANG, ARMS, bins, load, save
from gaussian import fit, report

PAIRS = [(j,j) for j in range(5)]+list(combinations(range(5),2))


def profile(rows):
    frac = [[x/n for x in row] for row,n in zip(rows,L)]
    cols = list(zip(*frac))
    means = [sum(col)/9 for col in cols]
    return sum(frac,[])+[sum((x-means[i])*(y-means[j]) for x,y in zip(cols[i],cols[j]))/8
                         for i,j in PAIRS]


def mix(rows,tag):
    cols = list(map(list,zip(*rows)))
    for i,c in enumerate(cols):
        rng(tag+'-mix',i).shuffle(c)
    return list(zip(*cols))


def data(lang):
    samples = {}
    for split in ('train','test'):
        for arm in ARMS:
            tag = '-'.join([lang,split,arm])
            rows = [list(map(bins,p)) for p in load(tag)]
            for kind,group in [('intact',rows),('mixed',mix(rows,tag))]:
                samples[split,arm,kind] = list(map(profile,group))
    return samples


def main():
    start = time.perf_counter()
    results,raw = {},{}
    for lang in LANG:
        samples = data(lang)
        for width in (60,50,45):
            def groups(split,kind):
                return [[row[:width] for row in samples[split,a,kind]] for a in ARMS]
            for kind in ('intact','mixed'):
                name = f'{lang}-{width}-{kind}'
                train = groups('train',kind)
                score,d = fit(train)
                cal = list(map(score,train[1]))
                cut = sorted(cal)[486]
                results[name] = dict(d=d,train_false=sum(x>cut for x in cal))
                raw[name] = dict(cal=cal)
                for test in (['intact','mixed'] if kind=='intact' else ['mixed']):
                    s = raw[name][test] = [list(map(score,g)) for g in groups('test',test)]
                    results[name][test] = report(s,cut)
                    print(name,test,results[name][test]['calls'],results[name][test]['frontier'],flush=True)
    save('scores',raw)
    save('primary',dict(results=results,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
