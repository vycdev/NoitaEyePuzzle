"""Full incremental replay. A signature is the set of all equal index pairs."""
import json
import hashlib
import time
import math
from collections import Counter
from itertools import combinations
import screen as sc
import confirm

STEPS = (7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9)


def edges(x):
    return tuple((i,j) for i in range(len(x)) for j in range(i) if x[i]==x[j])


def direct(x):
    valid = []
    for p in range(17):
        positions = [None]*83
        wheel = 0
        matches = []
        repeats = 0
        for i,v in enumerate(x):
            label = (v+wheel)%83
            a = positions[label]
            if a:
                if a[-1]==i-1:
                    break
                repeats += 1
                for j in a:
                    matches.append((i,j))
            else:
                a = positions[label] = []
            a.append(i)
            wheel += STEPS[(i+p)%17]
        else:
            valid.append((tuple(matches),repeats,p))
    return valid


def remake(w,bank,data):
    if bank=='A':
        sigs = set()
        for row in json.loads(sc.ATLAS.read_text())['rows']:
            x = row['core_signature']
            for i in range(len(x)-w+1):
                y = x[i:i+w]
                t = list(dict.fromkeys(y))
                if len(t)<=w-4:
                    sigs.add(bytes(map(t.index,y)))
        shapes = sorted(sigs)
        assert shapes == [bytes(z['shape']) for z in data['meta']['sources']]
    else:
        text = b'\x1d'.join(sc.gate.halves(bank))
        last = [-1]*83
        prev = []
        for i,c in enumerate(text):
            prev.append(last[c])
            last[c] = i
        eligible = [i for i in range(len(text)-w+1)
                    if sum(j>=i for j in prev[i:i+w])>=4]
        assert len(eligible)==data['meta']['eligible']
        r = sc.rng('starts',f'{w}-{bank}')
        starts = [eligible[r.randrange(len(eligible))] for _ in range(512)]
        assert starts == data['meta']['starts']
        shapes = []
        for i in starts:
            y = text[i:i+w]
            t = list(dict.fromkeys(y))
            shapes.append(bytes(map(t.index,y)))
    r = sc.rng('ranks',f'{w}-{bank}')
    for s in shapes:
        for j in range(512):
            yield s,r


def audit(w,bank,fresh):
    started = time.perf_counter()
    case = ('confirm-' if fresh else '') + f'{w}-{bank}'
    ref = json.loads((sc.OUT/f'{case}.json').read_text())
    stream = confirm.stream(w,bank) if fresh else remake(w,bank,ref)
    digest = hashlib.sha256()
    n = redrawn = 0
    sums = Counter()
    pooled = Counter()
    hist = Counter()
    pairs = [[0,0] for _ in range(17*17)]
    for s,r in stream:
        while True:
            table = r.sample(range(83),len(set(s)))
            ys = direct([table[c] for c in s])
            k = len(ys)
            if k>=2:
                break
            redrawn += 1
        keep = sum(pat==edges(s) for pat,rep,p in ys if rep==len(s)-1-max(s))
        hits = []
        for a,b in combinations(ys,2):
            equal = a[0]==b[0]
            if equal:
                hits.append(min(4,a[1]))
            if fresh:
                rec = pairs[a[2]*17+b[2]]
                rec[0] += 1
                rec[1] += equal
        rich = hits.count(4)
        digest.update(bytes([k,len(hits),keep] + ([] if fresh else [rich])))
        d = k*(k-1)//2
        m = sum(rep>=4 for pat,rep,p in ys)
        counts = dict(perfect=len(hits),both_input=keep*(keep-1)//2,
                      both_rich=m*(m-1)//2,rich_match=rich)
        for key,val in counts.items():
            pooled[key] += val
            sums[key] += val/d
        for t in hits:
            sums[f'repeats_{t}'] += 1/d
        sums['one_rich'] += m/k
        sums['one_input'] += keep/k
        pooled['den'] += d
        hist[k,len(hits)] += 1
        n += 1
    assert digest.hexdigest()==ref['digest']
    assert redrawn==(ref['redrawn'] if fresh else ref['counts'].get('redrawn',0))
    assert abs(sums['perfect']/n - ref['bounds' if fresh else 'primary']['mean'])<1e-12
    if fresh:
        assert [[k,h,v] for (k,h),v in sorted(hist.items())]==ref['histogram']
    info = dict(n=n, sha256=digest.hexdigest(), pooled=pooled,
                rates={k:v/n for k,v in sums.items()},
                given_first=sums['rich_match']/sums['one_rich'],
                given_both=sums['rich_match']/sums['both_rich'],
                seconds=time.perf_counter()-started)
    if fresh:
        stats = []
        for p,q in sc.PAIRS:
            den,num = pairs[17*p+q]
            mu = num/den
            L = math.log(2*2*6*136/.05)
            margin = math.sqrt(2*mu*(1-mu)*L/(den-1))+7*L/(3*(den-1))
            stats.append([p,q,den,num,mu,max(0,mu-margin),min(1,mu+margin)])
        assert sum(z[2] for z in stats)==pooled['den']
        assert sum(z[3] for z in stats)==pooled['perfect']
        info['pairs'] = stats
    print(case, n, info['rates'],info['seconds'],flush=True)
    (sc.OUT/f'audit-{case}.json').write_text(json.dumps(info,indent=1)+'\n')


if __name__=='__main__':
    for fresh in (True,False):
        for w in (24,26):
            for bank in ('A','EN','FI'):
                audit(w,bank,fresh)
