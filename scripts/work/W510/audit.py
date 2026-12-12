"""Reproduce the two profile blocks with separate parser, simulator and decision code."""
from collections import Counter
import hashlib
import json
import math
import sys
import time

from replay import rerun, read_book, plan, out
from screen import save

ARMS = 'scaled fixed static expected ranked quota uniform'.split()


def allocate(w,a,freq,alphabet,quota):
    if a in ('scaled','fixed'):
        return plan(w,freq,a=='fixed')
    letters = sorted(set(w))
    floor = {c:1+int(c+c in w) for c in letters}
    if a=='quota':
        ranks = sorted((3*s-w.count(c),c) for c in letters for s in range(floor[c],5))
        n = quota-sum(floor.values())
        assert 0<=n<=len(ranks)
        return Counter(floor)+Counter(c for _,c in ranks[:n])
    if a=='ranked':
        sizes = sorted([len(range(0,min(w.count(c),15),3)) for c in letters],reverse=True)
        b = dict(zip(sorted(letters,key=freq.__getitem__,reverse=True),sizes))
    else:
        n = len(w) if a=='expected' else 114
        t = 3*sum(freq.values())
        b = {c:min(5,max(1,(n*freq[c]+t-1)//t)) for c in alphabet}
    for c in letters:
        b[c] = max(floor[c],b[c])
    return b


def classify(pairs,predictors):
    keys = [str(128*d+s) for d,s in pairs]
    prob = [math.prod(table.get(key,1.e-9) for key,table in zip(keys,tables))/norm
            for tables,norm in predictors]
    return [prob[0]/p for p in [max(prob[1:])]+prob[1:]]


def main(lang):
    start = time.perf_counter()
    report = json.loads((out/f'{lang}-validation.json').read_text())
    runes,freq = read_book(lang)
    # The parser here retained evaluation chapters only. Get the independent quota
    # from the conditional-moment receipt, then check it by the wire digest.
    quota = json.loads((out/'moments.json').read_text())[lang]['quota']
    alphabet = sorted(set(freq).union(''.join(runes)))
    predictors = []
    for arm in ARMS:
        fit = json.loads((out/f'{lang}-{arm}.json').read_text())
        predictors.append(([{k:math.exp(v)*(1+3569e-9) for k,v in t.items()} for t in fit['logp']],
                           fit['acceptance']))
    samples = {}
    for arm in ARMS:
        h = hashlib.sha256()
        i = 0
        def planner(w):
            return allocate(w,arm,freq,alphabet,quota)
        pair = []
        for batch,block in zip(('calibration','validation'),(runes[16:24],runes[24:])):
            calls = []
            for _ in range(report['audit'][arm][batch]['proposals']):
                obs = rerun(lang+'-profile-'+arm,i,block,freq,h,planner)
                i += 1
                if obs:
                    calls.append(classify(obs,predictors))
            assert len(calls)==1024
            pair.append(calls)
        assert h.hexdigest()==report['audit'][arm]['digest']
        samples[arm] = pair
        print(lang,arm,i,flush=True)
    total = 0
    for j,key in enumerate(['joint']+ARMS[1:]):
        rivals = [key] if j else ARMS[1:]
        threshold = max(sorted(row[j] for row in samples[a][0])[-26] for a in rivals)
        actual = report['scores'][key]
        assert abs(math.log(threshold)-actual['cutoff'])<1e-10
        for arm in ['scaled']+rivals:
            assert sum(row[j]>threshold for row in samples[arm][1])==actual['counts'][arm]
            total += 1024
    save(lang+'-audit',dict(accepted=1024*14,decisions=total,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main(sys.argv[1])
