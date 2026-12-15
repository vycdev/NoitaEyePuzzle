"""Continuous left windows. Count right candidates without drawing bits."""
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
import math
import sys
import time
import numpy as np
from shared import B, F, T, C, book
from practice import Source
from main import alternate, simulate, summaries, SIZES, histogram, extra


class Passage:
    def __init__(self,right,alpha,counts,end,edits):
        self.end,self.edits = end,edits
        n = end-16
        sp = bytes([len(alpha)-1])
        self.space = sp
        freq = {bytes(map(alpha.index,w)):v for w,v in counts.items()}
        lengths = defaultdict(list)
        for word in freq:
            lengths[len(word)].append(word)
        self.windows = []
        self.suffix = {17:0}
        @lru_cache(None)
        def lookup(length,equal):
            index = defaultdict(list)
            for w in lengths[length]:
                index[bytes(w[k] for k in equal)].append(w)
            return index
        @lru_cache(None)
        def eligible(word,equal,diff):
            same = bytes(word[k] for k in equal)
            options = [w for w in lookup(len(word),equal)[same] if all(w[d]!=word[d] for d in diff)]
            # Slow route with full per-word comparison.
            allowed = set(range(len(word)))-set(equal)
            ref = [w for w in lengths[len(word)] if set(diff)<={i for i,(a,b) in enumerate(zip(w,word))
                    if a!=b}<=allowed]
            assert options==ref
            return options,list(accumulate(freq[w] for w in options))
        must = {d for c,k in edits for d in (c,c+k-1)}
        change = {d for c,k in edits for d in range(c,c+k)}
        totals = Counter()
        base = Counter()
        by_key = defaultdict(Counter)
        reports = {}
        def key(raw):
            return bytes(255 if i in change and a!=sp[0] else a for i,a in enumerate(raw,17))
        offsets = [i for i in range(len(right)) if i==0 or right[i-1]==sp[0]]
        hits = [i for i in offsets if i+n<=len(right) and right[i+n-1]==sp[0]]
        # Word counts give a second enumeration of the exact fills.
        words = right.split(sp)
        start = 0
        check = []
        for i in range(len(words)):
            size = 0
            for j in range(i,len(words)-1):
                size += len(words[j])+1
                if size>=n:
                    if size==n:
                        check.append(start)
                    break
            start += len(words[i])+1
        assert hits==check
        for offset in hits:
            raw = right[offset:offset+n]
            if any(raw[d-17]==sp[0] for d in must):
                continue
            totals['endpoints']+=1
            by_key[key(raw)][raw]+=1
            cols = []
            j = 17
            for word in raw[:-1].split(sp):
                eq = tuple(i for i in range(len(word)) if i+j not in change)
                diff = tuple(i for i in range(len(word)) if i+j in must)
                if diff:
                    opts,cdf = eligible(word,eq,diff)
                    if not opts:
                        break
                else:
                    assert len(eq)==len(word)
                    opts,cdf = [word],[1]
                cols.append((opts,cdf))
                j+=len(word)+1
            else:
                assert j==end+1
                base[raw]+=1
                self.windows.append((raw,cols))
                reports[raw]=cols
                k = math.prod(len(opt) for opt,cdf in cols)
                totals['alternatives_including_duplicate_bases']+=k
                if all(raw[d-17]!=sp[0] for d in change):
                    totals['no_space']+=1
        pairs = Counter()
        for raw,cols in reports.items():
            for target,count in by_key[key(raw)].items():
                if all(raw[i-17]!=target[i-17] for i in must):
                    if all(w in opts for w,(opts,cdf) in zip(target[:-1].split(sp),cols)):
                        pairs[raw,target]+=count*base[raw]
        self.suffix[17] = len(self.windows)
        self.meta = dict(starts=len(offsets),fills=len(hits),valid=len(self.windows),distinct=len(base),
                         distinct_right_choices_by_base=sum(math.prod(len(a) for a,b in cols)
                                for cols in reports.values()),both=len(pairs),both_with_duplicates=pairs.total(),
                         max_base=max(base.values(),default=0),**totals)

    def draw(self,g,trace=None):
        assert trace is None
        row,parts = g.choice(self.windows)
        choice = [options[bisect_right(cdf,g.randrange(cdf[-1]))] for options,cdf in parts]
        return row,self.space.join(choice)+self.space


def source(lang):
    counts,right,alpha = book(lang)
    panels = [Passage(right,alpha,counts,end,edits) for q,end,edits in F['SPLICE'].values()]
    report = [p.meta for p in panels]
    s = Source(lang,'natural',panels=panels) if all(p.windows for p in panels) else None
    return s,report


def run(lang):
    start = time.perf_counter()
    s,report = source(lang)
    print(lang,report,flush=True)
    obj = dict(support=report,cells={},support_seconds=time.perf_counter()-start)
    if s is not None:
        alt,meta = alternate(s,'natural')
        obj['meta']=meta
        alt.update(extra())
        samples = {}
        for m in B.DEPTH:
            tr,ca,own = [simulate(s,m,role,n,'natural') for role,n in SIZES.items()]
            train,cal = tr[0],ca[0]
            args = T.model(train,cal)
            ctrl = {}
            for role,x in dict(own=np.repeat(own[0][:,None,:],6,1),**alt).items():
                p = T.evaluate(x,*args)
                assert np.array_equal(p,T.by_frequency(x,train,cal))
                ctrl[role] = T.summarize(p)
            samples[m] = train,cal
            obj['cells'][m]=dict(bits=summaries(np.vstack([r[1] for r in (tr,ca,own)])),
                  controls=ctrl,medians=np.median(train,axis=0),retries=[r[2] for r in (tr,ca,own)],
                  hist=[histogram(r[0]) for r in (tr,ca,own)])
        x = C.inspect([B.E])[0][0]
        for m,(train,cal) in samples.items():
            p = T.evaluate(x,*T.model(train,cal))
            assert np.array_equal(p,T.by_frequency(x,train,cal))
            obj['cells'][m]['eye']=p
            print(lang,m,p,obj['cells'][m]['controls']['nc']['flags'],flush=True)
    obj['seconds']=time.perf_counter()-start
    B.dump('natural_'+lang,obj)


if __name__=='__main__':
    run(sys.argv[1])
