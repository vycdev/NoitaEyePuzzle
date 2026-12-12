"""Deterministic clock and order bounds for W515."""
import itertools as it
import json
import time

import echo as e

HEADERS = '012 120 201 021 210 102 012 021 102'.split()


def lcp(a,b):
    return next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)


def common(choices):
    return sorted(set.intersection(*(set(c) for c in choices)))


def scan(body):
    splits = sorted({lcp(body[x],body[y]) for x,y in it.combinations(e.P,2)})
    first = [[e.extraction(body,(x,y),(HEADERS[x],HEADERS[y]),e.CONV[0])
              for y in range(3,6)] for x in range(3)]
    report = []
    for p,q in e.NAMED:
        split = lcp(body[p],body[q])
        role = []
        for x,y in [(p,q),(q,p)]:
            viable = {}
            rows = {}
            for k in range(2,len(body[y])):
                conv = ('10',k,'direct')
                outputs = {u+'/'+v:e.extraction(body,(x,y),(u,v),conv) for u,v in e.FREE}
                hits = [uv for uv,s in outputs.items() if s==e.TARGET]
                # Independently solve the exit by locating each target digit.
                s = body[y][k]
                expect = ['201/'+''.join(str(s.index(d)) for d in '243')] if set(s)==set('243') else []
                assert hits==expect
                if hits:
                    viable[k] = hits[0]
                if k in splits+[5]:
                    rows[k] = dict(exit=s,table=outputs[HEADERS[x]+'/'+HEADERS[y]],
                                   n=len(hits))
            role.append(dict(left=e.IDS[x],right=e.IDS[y],viable=viable,rows=rows))
        report.append(dict(split=split,roles=role))
    return splits,first,report


def align(report,reverse,only_new):
    absolute,relative = [],[]
    for pair in report[int(only_new):]:
        options = pair['roles'][:1+int(reverse)]
        clocks = {k for r in options for k in r['viable']}
        absolute.append(clocks)
        relative.append({k-pair['split'] for k in clocks})
    return dict(common_clock=common(absolute),common_shift=common(relative),
                independent_count=[len(x) for x in absolute])


def main():
    start = time.perf_counter()
    body = e.inputs()
    splits,first,report = scan(body)
    settings = {direction+'_'+scope:align(report,reverse,only_new)
                for reverse,direction in enumerate(['given','both'])
                for only_new,scope in enumerate(['all','new'])}
    # A clock-aligned positive off the trie, a split-relative positive and
    # a one-digit break. Cells beyond every observed split preserve all LCPs.
    for rel in (False,True):
        test = [row[:] for row in body]
        for (x,y),r in zip(e.NAMED,report):
            k = 40+rel*r['split']
            test[y][k]='432'
        key = 'common_shift' if rel else 'common_clock'
        assert 40 in align(scan(test)[2],False,False)[key]
        test[y][k]='431'
        assert 40 not in align(scan(test)[2],False,False)[key]
    result = dict(splits=splits,first=first,report=report,settings=settings,
                  seconds=time.perf_counter()-start)
    (e.OUT/'splits.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main()
