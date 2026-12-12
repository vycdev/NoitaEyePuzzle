"""Fresh draws from the same mixture, one independent source per assignment."""
import hashlib
import json
import math
import time
from collections import Counter
import screen as sc

N = 65536


def stream(w,bank):
    case = f'{w}-{bank}'
    src, r = sc.rng('confirm-start',case), sc.rng('confirm-rank',case)
    if bank=='A':
        a,_ = sc.sample(w,bank)
    else:
        text = b'\x1d'.join(sc.gate.halves(bank))
    for j in range(N):
        if bank=='A':
            s = src.choice(a)
        else:
            while True:
                i = src.randrange(len(text)-w+1)
                s = sc.shape(text[i:i+w])
                if max(s)+1 <= w-4:
                    break
        yield s,r


def run(w,bank):
    start = time.perf_counter()
    case = f'{w}-{bank}'
    wheels = sc.offsets(w)
    samples = []
    digest = hashlib.sha256()
    histogram = Counter()
    redrawn = 0
    source = stream(w,bank)
    for _ in range(N):
        s,r = next(source)
        while True:
            x = sc.inject(s,r)
            counts = Counter(sc.encode(x,wheels))
            k = 17-counts.pop(None,0)
            if k>=2:
                break
            redrawn += 1
        hits = sum(math.comb(n,2) for n in counts.values())
        digest.update(bytes([k,hits,counts[s]]))
        histogram[k,hits] += 1
        samples.append(hits/math.comb(k,2))
    b = sc.bounds(samples,sc.rng('confirm-boot',case))
    b['lower_diagnostic'] = max(0,2*b['mean']-b['upper'])
    res = dict(bounds=b,histogram=[[k,h,v] for (k,h),v in sorted(histogram.items())],
               digest=digest.hexdigest(),redrawn=redrawn,seconds=time.perf_counter()-start)
    print(case,b,redrawn,res['seconds'],flush=True)
    (sc.OUT/f'confirm-{case}.json').write_text(json.dumps(res,indent=1)+'\n')


if __name__ == '__main__':
    for w in (24,26):
        for bank in ('A','EN','FI'):
            run(w,bank)
