"""Frozen profile detector under packet-level reallocation and unspliced windows."""
from collections import Counter
import json
import time

from screen import L, LANG, OUT, source, save, generate, rng_for, occupancy, emit
from strata import budgets
from validate import load, evaluate
from audit import allocate


def simulate(lang,arm,texts,alphabet,models,floor,threshold):
    calls = 0
    values = []
    for case in range(10000):
        rng = rng_for(lang+'-stress-'+arm,case)
        if arm=='natural':
            words = []
            for n in L:
                text = rng.choice(texts)
                k = rng.randint(0,len(text)-n)
                words.append(text[k:k+n])
        else:
            words = generate(rng,texts)
        freq = Counter(''.join(words))
        ref = dict(packet='expected',matched='ranked',natural='scaled')[arm]
        wires = []
        for w in words:
            b = budgets(w,ref,freq,alphabet)
            assert b==allocate(w,ref,freq,alphabet,None)
            wires.append(emit(rng,w,b))
        if len(set(b''.join(wires)))!=83:
            continue
        obs = list(map(occupancy,wires))
        log,ratio = evaluate(obs,floor,models)
        calls += log['joint']>threshold
        values.append(log['joint'])
        if len(values)==1024:
            values.sort()
            assert min(abs(v-threshold) for v in values)>1e-10
            return dict(proposals=case+1,calls=calls,passed=calls>=820 if arm=='natural' else calls<=51,
                        q05_50_95=[values[i] for i in [51,511,972]])
    raise RuntimeError('stress cap')


def main():
    report = {}
    start = time.perf_counter()
    for lang in LANG:
        texts,freq,pin = source(lang)
        alphabet = sorted(set(freq).union(''.join(texts)))
        floor,models = load(lang)
        cutoff = json.loads((OUT/(lang+'-validation.json')).read_text())['scores']['joint']['cutoff']
        report[lang] = {arm:simulate(lang,arm,texts[24:],alphabet,models,floor,cutoff)
                        for arm in ['packet','matched','natural']}
        print(lang,report[lang],flush=True)
    report['seconds'] = time.perf_counter()-start
    save('stress',report)


if __name__=='__main__':
    main()
