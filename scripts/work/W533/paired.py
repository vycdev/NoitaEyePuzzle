"""Full development grid with a circular-score decomposition. No fresh draws."""
from draws import *
import math
import time
from functools import lru_cache


def pair(starts,index,lang):
    seed = ['W533','paired',index,lang,starts.band[0]]
    rng = rng_for(*seed,'seeds')
    p = [rng.randrange(16),rng.randrange(16)]
    for c in proposals(starts,seed):
        plain = c['plain']
        h = plain[0][0]
        interval,donor = starts.window(h,24,c['windows'],rng_for(*seed,'donor',c['proposal']))
        shared = [donor+b[24:] for b in plain]
        key = [p,h]
        wires = [emit(t,key) for t in (plain,shared)]
        if all(map(samples.full,wires)):
            for t,w in zip([plain,shared],wires):
                packet_shape(w)
                assert audit.forward(t,key)==w
            return key,c['proposal'],list(zip([plain,shared],wires))
    raise samples.Exhausted


def build(tables):
    functions = []
    for lang,size in running.PALETTES.items():
        def logp(q,size=size,table=tables[lang]):
            return running.term(q,size,table)
        @lru_cache(None)
        def heads(triple,f=logp):
            return tuple(f((h,*triple)) for h in range(29))
        functions.append((logp,heads))
    return functions


def fast(wire,true,functions,replay):
    rows = running.ranks(wire)
    (u,v),h = true
    classes = [[],[],[]]  # unrestricted, correct difference, correct difference and h
    for d in range(-15,16):
        # reference quotient cut at zero. parity advanced by d
        tails = [running.restore(row,(d,0)) for row in rows]
        for logp,heads in functions:
            cycles = []
            for t in tails:
                x = t+t[:3]
                cycles.append([logp(q) for q in zip(x,x[1:],x[2:],x[3:])])
            base = math.fsum(val for c in cycles for val in c)
            for j in range(max(0,-d),min(16,16-d)):
                constant = base-sum(c[j-3]+c[j-2]+c[j-1] for c in cycles)
                values = list(map(sum,zip(*(heads(tuple(t[j:j+3])) for t in tails))))
                opts = [(constant+x,(j+d,j,k)) for k,x in enumerate(values)]
                classes[0].extend(opts)
                if d==u-v:
                    classes[1].extend(opts)
                    classes[2].append(opts[h])
    assert len(classes[0])==2*7424
    exact = {}
    def replay_top(pool):
        lead = max(pool)[0]
        choices = {k for val,k in pool if lead-val<=1e-7}
        for k in choices:
            if k not in exact:
                x = audit.invert(wire,(k[:2],k[2]))
                exact[k] = max(audit.score(x,t) for t in replay.values())
                approx = max(v for v,p in classes[0] if p==k)
                assert abs(1000*exact[k]-approx)<1e-7
        high = max(exact[k] for k in choices)
        return [[list(k[:2]),k[2]] for k in sorted(choices) if exact[k]==high]
    return list(map(replay_top,classes))


def evaluate(t,w,key,functions,tables,replay,checks,index):
    keys,diag,fixed = fast(w,key,functions,replay)
    p,h = key
    texts = {tuple(map(bytes,audit.invert(w,k))) for k in keys}
    phase_error = keys[0][0]!=p or len(texts)!=1
    if index==0 or (phase_error and 'loss' not in checks):
        o = running.solve(w,tables)
        assert o['winners']==keys and o['distinct']==len(texts)
        checks['loss' if phase_error else 'start'] = index
    r = dict(diag=diag==[key] or (len(diag)==1 and diag[0][0]==p),fixed=fixed==[key])
    if len(texts)>1:
        return dict(r,abstain=True)
    y = list(map(list,texts.pop()))
    assert audit.forward(y,keys[0])==w
    (a,b),z = keys[0]
    err = hamming(t,y)
    return dict(r,relative=a-b==p[0]-p[1],absolute=[a,b]==p,exact=err==0,credit=err<=20,
                errors=err,key=keys[0])


def study(lang,band,books,tables,replay):
    starts = samples.Starts(books[lang],band)
    functions = build(tables)
    cases,skipped,checks = [],[],[{},{}]
    for i in range(128):
        try:
            key,attempt,arms = pair(starts,i,lang)
        except samples.Exhausted:
            skipped.append(i)
            continue
        tests = [evaluate(t,w,key,functions,tables,replay,check,i)
                 for (t,w),check in zip(arms,checks)]
        cases.append(dict(index=i,key=key,attempt=attempt,arms=tests))
    return dict(lang=lang,start=band.start,cases=cases,skipped=skipped,checks=checks)


if __name__=='__main__':
    import sys
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    lang = sys.argv[1]
    assert lang in ['EN','FI']
    for band in DEVELOPMENT:
        data = study(lang,band,books,tables,replay)
        data['cpu'] = time.process_time()-start
        print(lang,band.start,len(data['cases']),data['cpu'],flush=True)
        write(OUT/f"paired_{lang}_{band.start}.json",data)
        start = time.process_time()
