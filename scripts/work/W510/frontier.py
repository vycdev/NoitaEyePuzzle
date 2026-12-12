"""Empirical feasibility for monotone thresholds. No fresh validation claim."""
import time
from validate import load
from screen import LANG, save, occupancy, rng_for, emit
from moments import parameters
from unknown import TYPES, design, score
from confirm import load as receipt


def assess(samples,positive,negative):
    # For strict greater-than, the lower endpoint is attainable, the upper is open.
    lo = max(sorted(samples[k])[-52] for k in negative)
    hi = min(sorted(samples[k])[-820] for k in positive)
    found = {k:sum(x>lo for x in samples[k]) for k in positive}
    fp = {k:sum(x>=hi for x in samples[k]) for k in negative}
    assert (min(found.values())>=820)==(max(fp.values())<=51)==(lo<hi)
    return dict(lower=lo,upper=hi,detections=found,minimum_worst_false=max(fp.values()),
                feasible=lo<hi)


def main():
    start = time.perf_counter()
    fixed = receipt('unknown')
    models = {l:load(l) for l in LANG}
    known,hidden = {},{}
    for lang in LANG:
        texts,par = parameters(lang)
        for arm in TYPES:
            key = lang+'-'+arm
            known[key],hidden[key] = [],[]
            a,b = [x['proposals'] for x in fixed['audit'][key]]
            for i in range(a,a+b):
                rng = rng_for(lang+'-blindlang-'+arm,i)
                words,banks = design(rng,texts[24:],arm,par)
                if None in banks:
                    continue
                wires = [emit(rng,w,bank) for w,bank in zip(words,banks)]
                if len(set(b''.join(wires)))!=83:
                    continue
                obs = list(map(occupancy,wires))
                known[key].append(score(obs,[models[lang]])[0])
                hidden[key].append(score(obs,models.values())[0])
            assert len(hidden[key])==1024
            assert sum(x>fixed['cutoff'] for x in hidden[key])==fixed['calls'][key]
    result = {}
    for n in (6,8):
        for label in ('EN','FI','hidden'):
            langs = list(LANG) if label=='hidden' else [label]
            pos = [l+'-scaled' for l in langs]
            neg = [l+'-'+a for l in langs for a in TYPES[1:n+1]]
            result[label+str(n)] = assess(hidden if label=='hidden' else known,pos,neg)
    print(result)
    save('frontier',dict(cells=result,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
