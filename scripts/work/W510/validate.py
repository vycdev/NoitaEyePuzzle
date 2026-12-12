"""Block-held-out evaluation of the composite score with independent decision replay."""
import hashlib
import json
import math
import sys
import time
from moments import ARMS, parameters, pools, diagnosis
from screen import L, LANG, OUT, generate, rng_for, emit, occupancy, features, save
from train import ALL
from profile_law import STRIDE

N = 1024


def load(lang):
    summary = json.loads((OUT/f'{lang}-fit.json').read_text())
    models = {}
    for arm in ALL:
        fit = json.loads((OUT/f'{lang}-{arm}.json').read_text())
        models[arm] = fit
        assert fit['training']==summary[arm]['training']
        for t in fit['logp']:
            z = sum(math.exp(x) for x in t.values())+(3569-len(t))*math.exp(summary['floor'])
            assert abs(z-1)<1e-10
    return summary['floor'],models


def evaluate(obs,floor,models):
    logs,probs = {},{}
    for arm,m in models.items():
        terms = [t.get(str(d*STRIDE+s),floor) for t,(d,s) in zip(m['logp'],obs)]
        norm = m['acceptance']
        logs[arm] = sum(terms)-math.log(norm)
        probs[arm] = math.prod(map(math.exp,terms))/norm
    margin = {a:logs['scaled']-logs[a] for a in ALL[1:]}
    margin['joint'] = min(margin.values())
    ratios = {a:probs['scaled']/probs[a] for a in ALL[1:]}
    ratios['joint'] = probs['scaled']/max(probs[a] for a in ALL[1:])
    assert max(abs(margin[k]-math.log(v)) for k,v in ratios.items())<1e-10
    return margin,ratios


def cohort(lang,arm,texts,par,floor,models):
    i = 0
    history = []
    digest = hashlib.sha256()
    for block in (texts[16:24],texts[24:]):
        attempts = i
        records = []
        invalid = 0
        while len(records)<N:
            assert i<5904
            rng = rng_for(f'{lang}-profile-{arm}',i)
            i += 1
            if arm=='uniform':
                words = ['?'*n for n in L]
                banks = [{} for w in words]
            else:
                words = generate(rng,block)
                banks = [pools(w,arm,par) for w in words]
                if None in banks:
                    invalid += 1
                    continue
            wires = [emit(rng,w,b) for w,b in zip(words,banks)]
            packet = b''.join(wires)
            if len(set(packet))<83:
                continue
            digest.update(packet)
            obs = list(map(occupancy,wires))
            log,ratio = evaluate(obs,floor,models)
            records.append((features(obs),log,ratio))
        history.append((records,dict(proposals=i-attempts,infeasible=invalid)))
    (cal,ac),(val,av) = history
    print(lang,arm,i,flush=True)
    return cal,val,dict(calibration=ac,validation=av,digest=digest.hexdigest())


def assess(metric,cal,val):
    rivals = ALL[1:] if metric=='joint' else [metric]
    # ceil(.975*1024)=999. The 26th largest is the same order statistic.
    thresholds = {a:sorted(r[1][metric] for r in cal[a])[998] for a in rivals}
    cutoff = max(thresholds.values())
    ratio_cut = max(sorted((r[2][metric] for r in cal[a]),reverse=True)[25] for a in rivals)
    assert abs(math.log(ratio_cut)-cutoff)<1e-10
    counts = {}
    gaps = []
    for arm in ['scaled']+rivals:
        calls = 0
        for x,log,ratio in val[arm]:
            flag = log[metric]>cutoff
            assert flag==(ratio[metric]>ratio_cut)
            gaps.append(abs(log[metric]-cutoff))
            calls += flag
        counts[arm] = calls
    assert min(gaps)>1e-10  # includes the effect of stored probability precision
    passed = counts['scaled']>=820 and all(counts[a]<=51 for a in rivals)
    return dict(thresholds=thresholds,cutoff=cutoff,counts=counts,passed=passed,min_gap=min(gaps))


def main(lang):
    start = time.perf_counter()
    assert lang in LANG
    texts,par = parameters(lang)
    floor,models = load(lang)
    cal,val,audit = {},{},{}
    for a in ALL:
        cal[a],val[a],audit[a] = cohort(lang,a,texts,par,floor,models)
    scores = {m:assess(m,cal,val) for m in ['joint']+ALL[1:]}
    moments = json.loads((OUT/'moments.json').read_text())[lang]['model']
    samples = {a:[r[0] for r in val[a]] for a in ARMS}
    multi = diagnosis(ARMS,moments,samples)
    binary = {a:diagnosis(['scaled',a],moments,samples) for a in ARMS[1:]}
    report = dict(audit=audit,scores=scores,lda=multi,binary=binary,seconds=time.perf_counter()-start)
    save(lang+'-validation',report)
    print(lang,scores['joint'],multi,flush=True)


if __name__=='__main__':
    main(sys.argv[1])
