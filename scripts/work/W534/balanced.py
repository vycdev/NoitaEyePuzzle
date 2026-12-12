"""Balanced validation, including two packet-frequency controls with local budgets."""
import hashlib
import time
from collections import Counter
from packets import LANG, ARMS, L, bins, load, design, emit, parameters, rng, save
from transfer import paired
from profiles import profile

TYPES = ARMS+('matched','apportioned')
DEN = 3*sum(L)


def apportion(word,totals,target):
    seats = {c:1+int(c+c in word) for c in set(word)}
    def cost(c,s):
        return (2*s+1)*DEN-2*len(word)*totals[c]
    order = sorted((cost(c,s),c) for c in seats for s in range(seats[c],5))
    for _,c in order[:target-sum(seats.values())]:
        seats[c] += 1
    assert sum(seats.values())==target
    remove = max((cost(c,s-1) for c,s in seats.items() if s>1+int(c+c in word)),default=-10**9)
    add = min((cost(c,s) for c,s in seats.items() if s<5),default=10**9)
    assert remove<=add
    return seats


def model(lang):
    train = [[profile(list(map(bins,p))) for p in load(f'{lang}-train-{a}')] for a in ARMS]
    score = paired(train,'means')
    cal = [score(profile(list(map(bins,p)))) for p in load(lang+'-independent-cal-packet','independent')]
    assert max(abs(x-y) for x,y in cal)<1e-7
    cut = sorted(x for x,y in cal)[3993]
    assert abs(sorted(y for x,y in cal)[3993]-cut)<1e-7
    return score,cut


def sample(lang,arm,texts,par,score,cut):
    tag = lang+'-balanced-'+arm
    h = hashlib.sha256()
    n = 0
    runos = []
    error = 0
    gap = float('inf')
    for text in texts:
        count = 0
        calls = 0
        start = n
        while count<100:
            assert n<10000
            r = rng(tag,n)
            n += 1
            words,banks = design(r,[text],'scaled' if arm=='apportioned' else arm,par)
            if arm=='apportioned':
                totals = Counter(''.join(words))
                banks = [apportion(w,totals,sum(b.values())) for w,b in zip(words,banks)]
            wires = [emit(r,w,b) for w,b in zip(words,banks)]
            blob = b''.join(wires)
            h.update(blob)
            if len(set(blob))<83:
                continue
            count += 1
            x,y = score(profile(list(map(bins,wires))))
            error = max(error,abs(x-y))
            gap = min(gap,abs(x-cut))
            assert error<1e-7 and gap>1e-7
            calls += x>cut
        runos.append([n-start,calls])
    return dict(attempts=n,all_sha256=h.hexdigest(),max_error=error,gap=gap,by_runo=runos,
                calls=sum(c for _,c in runos),failed=sum(c<80 if arm=='scaled' else c>5 for _,c in runos))


def main():
    start = time.perf_counter()
    out = {}
    for lang in LANG:
        texts,par = parameters(lang)
        score,cut = model(lang)
        out[lang] = dict(cut=cut)
        for arm in TYPES:
            a = out[lang][arm] = sample(lang,arm,texts[14:],par,score,cut)
            print(lang,cut,arm,a['calls'],a['failed'],flush=True)
    save('balanced',dict(results=out,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
