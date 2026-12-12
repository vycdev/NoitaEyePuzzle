"""Minimum shared contradiction sets and a native word-break variant."""
from collections import Counter
import json
from itertools import combinations
import time
from .screen import OUT,eyes,encode,first
from .replay import source,tokens,physical,pattern
from .lengths import spelling


def cover(schedules,w):
    masks = {}
    dp = {0:0}
    for i,j in combinations(range(len(w)),2):
        if w[i]!=w[j]:
            continue
        v = sum(1<<l for l,t in enumerate(schedules) if t[i]!=t[j])
        masks[i,j]=v
        for a,k in list(dp.items()):
            dp[a|v] = min(dp.get(a|v,5),k+1)
    for size in range(1,5):
        for pairs in combinations(masks,size):
            if all(any(s[i]!=s[j] for i,j in pairs) for s in schedules):
                assert size==dp[15]
                return [[i,j,w[i]] for i,j in pairs]
    assert 15 not in dp
    return None


def main():
    bodies,starts = eyes()
    x,cuts = physical()
    out = []
    for n,b in bodies.items():
        for a in starts[n]:
            w = b[a:a+35]
            if len(w)!=35:
                continue
            assert w==x[n][a:a+35]
            schedules,relaxed,actual = [],[],[]
            for d in (1,-1):
                phrase = ' '.join(source()[::d])
                cut = next(c-a for c in cuts[n] if c>a)
                text = ''
                j = 0
                for c in phrase:
                    if j==cut:
                        text+=' '
                    text+=c
                    j+=int(c!=' ')
                for k in 'LR':
                    t = tokens(phrase,k)[0]
                    schedules.append([c[-1] for c in t])
                    reset = tokens(text,k)[0]
                    start = 0
                    lengths = []
                    for word in phrase.split():
                        end = start+len(word)
                        if start<cut<end:
                            lengths.extend([cut-start,end-cut])
                        else:
                            lengths.append(end-start)
                        start=end
                    tags = [i%3 for length in lengths for i in
                            list(range(length))[::1 if k=='L' else -1]]
                    assert tags==[int(c[1:]) for c in reset]
                    ok = spelling(tags,w)
                    assert ok==(len(set(w))==len(set(zip(tags,w))))
                    if ok:
                        relaxed.append(str(d)+k)
                    f = first(encode([(0,text.split())],k=='R'),w)
                    assert (f is None)==(pattern(reset)==pattern(w))
                    actual.append(f)
            p = cover(schedules,w)
            assert p
            out.append([n,a,p,relaxed,actual])
    print(len(out),Counter(len(p) for n,a,p,r,f in out),
          Counter(v for n,a,p,r,f in out for v in r),sum(t is None for *_,f in out for t in f))
    (OUT/'certificate.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
