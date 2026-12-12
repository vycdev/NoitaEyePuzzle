"""Rebuild validation packets and scan the empirical tradeoff by individual events."""
from collections import Counter
import math
import time
import hashlib
from confirm import ARMS, allocate, read_book, rerun, save, load, score


def sweep(samples):
    events = sorted(((value,key) for key,rows in samples.items() for value in rows),reverse=True)
    pos = [k for k in samples if k.endswith('-scaled')]
    neg = [k for k in samples if k not in pos]
    current = Counter()
    best = None
    worst = None
    for i,(v,k) in enumerate(events):
        current[k] += 1
        if i+1<len(events) and events[i+1][0]==v:
            continue
        fp = max(current[a] for a in neg)
        if fp<=51:
            best = {p:current[p] for p in pos}
        if worst is None and all(current[p]>=820 for p in pos):
            worst = fp
    return best,worst


def main():
    start = time.perf_counter()
    report = load('unknown')
    data = load('frontier')['cells']
    models = []
    for l in ['EN','FI']:
        for a in ARMS:
            m = load(l+'-'+a)
            m['logp'] = [{divmod(int(k),128):math.exp(v)*(1+3569e-9) for k,v in t.items()} for t in m['logp']]
            models.append((l,a,m))
    known,latent = {},{}
    for lang in ['EN','FI']:
        texts,training = read_book(lang)
        alphabet = sorted(set(training).union(''.join(texts)))
        quota = load('moments')[lang]['quota']
        same = [(a,m) for l,a,m in models if l==lang]
        either = [(a,m) for l,a,m in models]
        for arm in ARMS+['packet','matched']:
            def select(words):
                new = {'packet':'expected','matched':'ranked'}
                freq = Counter(''.join(words)) if arm in new else training
                return lambda word:allocate(word,new.get(arm,arm),freq,alphabet,quota)
            key = lang+'-'+arm
            known[key],latent[key] = [],[]
            a,b = [t['proposals'] for t in report['audit'][key]]
            h = hashlib.sha256()
            for i in range(a,a+b):
                obs = rerun(lang+'-blindlang-'+arm,i,texts[24:],training,h,packet_planner=select)
                if obs:
                    known[key].append(score(obs,same))
                    latent[key].append(score(obs,either))
            assert len(known[key])==1024
        print(lang,flush=True)
    checks = {}
    for key,expected in data.items():
        sample = latent if key.startswith('hidden') else known
        selected = {k:v for k,v in sample.items() if (sample is latent or k[:2]==key[:2])
                    and (key.endswith('8') or k[3:] in ARMS)}
        best,worst = sweep(selected)
        assert best==expected['detections'] and worst==expected['minimum_worst_false']
        checks[key] = [best,worst]
    save('bounds',dict(checks=checks,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
