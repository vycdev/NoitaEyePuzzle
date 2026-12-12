"""Reconstruct the last two experiments without their generator or log classifier."""
from collections import Counter
import hashlib
import json
import math
import sys
import time

from audit import ARMS, allocate, out, read_book, rerun
from screen import save


def load(key):
    return json.loads((out/(key+'.json')).read_text())


def score(obs,models):
    numerator = []
    denominator = []
    for arm,m in models:
        p = 1.
        for (d,s),t in zip(obs,m['logp']):
            p *= t.get((d,s),1e-9)
        (numerator if arm=='scaled' else denominator).append(p/m['acceptance'])
    return max(numerator)/max(denominator)


def main(mode):
    start = time.perf_counter()
    stress = mode=='stress'
    report = load(mode)
    fitted = []
    for lang in ('EN','FI'):
        for arm in ARMS:
            m = load(lang+'-'+arm)
            m['logp'] = [{divmod(int(k),128):math.exp(v)*(1+3569e-9) for k,v in t.items()} for t in m['logp']]
            fitted.append((lang,arm,m))
    receipts = {}
    vals = {}
    cuts = {}
    for lang in ('EN','FI'):
        texts,training = read_book(lang)
        alphabet = sorted(set(training).union(''.join(texts)))
        quota = load('moments')[lang]['quota']
        models = [(a,m) for l,a,m in fitted if not stress or l==lang]
        for arm in (['packet','matched','natural'] if stress else ARMS+['packet','matched']):
            def recipe(words):
                if arm in ('packet','matched'):
                    freq = Counter(c for w in words for c in w)
                    ref = 'expected' if arm=='packet' else 'ranked'
                else:
                    ref = 'scaled' if arm=='natural' else arm
                    freq = training
                return lambda w:allocate(w,ref,freq,alphabet,quota)
            key = lang+'-'+arm
            label = lang+('-stress-' if stress else '-blindlang-')+arm
            h = hashlib.sha256()
            case = 0
            batches = [report[lang][arm]] if stress else report['audit'][key]
            for batch,block in zip(batches,[texts[24:]] if stress else [texts[16:24],texts[24:]]):
                sample = []
                for i in range(batch['proposals']):
                    obs = rerun(label,case,block,training,h,packet_planner=recipe,natural=arm=='natural')
                    case += 1
                    if obs:
                        sample.append(score(obs,models))
                assert len(sample)==1024
                sample.sort()
                if stress:
                    for i,expected in zip([51,511,972],batch['q05_50_95']):
                        assert abs(math.log(sample[i])-expected)<1e-10
                elif len(block)==8 and arm!='scaled':
                    cuts[key] = sample[-26]
                    assert abs(math.log(cuts[key])-report['thresholds'][key])<1e-10
                vals[key] = sample
            receipts[key] = h.hexdigest()
            print(mode,key,case,flush=True)
    for key,sample in vals.items():
        lang,arm = key.split('-')
        if stress:
            cutoff = math.exp(load(lang+'-validation')['scores']['joint']['cutoff'])
            expected = report[lang][arm]['calls']
        else:
            cutoff = max(cuts.values())
            expected = report['calls'][key]
        assert sum(x>cutoff for x in sample)==expected
    save(mode+'-replay',dict(digests=receipts,decisions=1024*len(vals),seconds=time.perf_counter()-start))


if __name__=='__main__':
    main(sys.argv[1])
