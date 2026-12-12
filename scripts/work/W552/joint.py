"""Measure the joint screen's transfer between the two languages."""
from bisect import bisect_left
import time
import json
import hashlib
from test_screen import Check, LANG, ARMS, L, N, OUT, c, cell, layers, holm


def references():
    primary = json.loads((OUT/'primary.json').read_text())
    refs = {}
    for lang in LANG:
        check = Check(lang)
        for arm in ARMS:
            key = lang+'-'+arm
            actual,refs[key] = cell(lang,arm,check)
            saved = primary['cells'][key]
            for k in ('sha256','attempts','accepted','calls'):
                assert actual[k]==saved[k]
    return refs


def thresholds(refs,replay):
    q,s = {},{}
    for key,rows in refs.items():
        lang,arm = key.split('-')
        prefix = 'replay' if replay else ''
        if arm=='scaled':
            q[lang] = sorted(x[prefix+'Q']['scaled'] for x in rows)
        else:
            s[key] = sorted(x[prefix+'S'] for x in rows)
    return q,s


def judge(scores,checks,ranks,alt):
    q,s = ranks
    basic = all(x['call'] for x in scores.values())
    if not alt:
        def tail(a,v):
            return (N+1-bisect_left(a,v))/(N+1)
        support = all(tail(q[l],x['Q']['scaled'])>.05 for l,x in scores.items())
        rivals = {k:tail(a,scores[k[:2]]['S']) for k,a in s.items()}
        strong = max(holm(rivals).values())<=.05
    else:
        assert basic==all(x['replayS']>checks[l].params['cut'] for l,x in scores.items())
        # For N=1024, plus-one > .05 requires at least 51 references >= target.
        support = all(x['replayQ']['scaled']<=q[l][-51] for l,x in scores.items())
        # Holm critical counts are nested. At rank j require at least j
        # strict successes against threshold j, avoiding numerical p-values.
        strong = True
        for j in range(1,7):
            limit = (N+1)//(20*(7-j))
            hits = sum(scores[k[:2]]['replayS']>a[-limit] for k,a in s.items())
            strong &= hits>=j
    return [basic,basic and support,basic and support and strong]


def validate(lang,arm,ranks):
    tag = f'{lang}-20261203552-W552-joint-{arm}'
    checks = {l:Check(l) for l in LANG}
    texts,par = c.parameters(lang)
    values,info = c.sample(tag,texts[14:],par,N,False)
    chapters,freq = c.read_book(lang)
    rule = {'apportioned':c.seats,'matched':lambda w,p,abc:c.allocate(w,'ranked',p,abc,None)}.get(arm)
    h = hashlib.sha256()
    outcomes = []
    for i in range(info['attempts']):
        blob = c.draw(tag,i,chapters[14:],freq,par[1],rule)
        h.update(blob)
        if all(x in blob for x in range(83)):
            rows = []
            for n in L:
                rows.append(layers(blob[:n]))
                blob = blob[n:]
            mu = values[0][len(outcomes)]
            scores = {l:ck.score(rows,rows,mu) for l,ck in checks.items()}
            a,b = [judge(scores,checks,rank,j) for j,rank in enumerate(ranks)]
            assert a==b
            outcomes.append([v['call'] for v in scores.values()]+a)
    assert h.hexdigest()==info['sha256'] and len(outcomes)==N
    info['calls'] = list(map(sum,zip(*outcomes)))
    info['max_error'] = max(check.err for check in checks.values())
    print(tag,info['calls'],flush=True)
    return info


def main():
    before = time.perf_counter()
    refs = references()
    ranks = [thresholds(refs,alt) for alt in (False,True)]
    result = {'reference_seconds':time.perf_counter()-before}
    for l in LANG:
        for a in ARMS:
            result[l+'-'+a] = validate(l,a,ranks)
    result['seconds'] = time.perf_counter()-before
    (OUT/'joint.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
