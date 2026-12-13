"""Where the fixed eight-panel-support set loses shared compatibility."""
import itertools
import json
import math
import time
from collections import Counter
from functools import lru_cache
from circle import eyes, jump, names, out, positions, sizes
from recurring import decide


def independent(tapes,keep,deadline):
    # Build constraints on retained endpoint colors directly from ordered arcs.
    # This route synchronizes options by forward checking, not the CRT boxes.
    q = len(keep)
    ids = {x:i for i,x in enumerate(sorted(keep))}
    fresh = itertools.count(q)
    masked = [[ids[a] if a in ids else next(fresh) for a in t] for t in tapes]
    packet = {(i,d):(t,jump(len(t),d)) for i,t in enumerate(masked)
              for d in range(1,len(t)) if math.gcd(len(t),d)==1}
    def legal(path):
        labels = positions([packet[k] for k in path])[0]
        m = len({v for k in path for v in packet[k][0] if v<q})
        return len(set(zip(labels[0:2*m:2],labels[1:2*m:2])))==m

    domains = {i:[d for j,d in packet if i==j and legal([(i,d)])] for i in range(9)}

    @lru_cache(maxsize=None)
    def pair(i,d,j,e):
        if (d-e)%math.gcd(sizes[i],sizes[j]):
            return False
        return legal([(i,d),(j,e)])

    def verify(path,remaining):
        if not remaining:
            return True
        if time.perf_counter()>deadline:
            raise TimeoutError
        i = min(remaining,key=lambda j:(len(remaining[j]),-j))
        for d in remaining[i]:
            extended = path+[(i,d)]
            if len(path)>=2 and not legal(extended):
                continue
            tail = {}
            for j,ds in remaining.items():
                if i==j:
                    continue
                choices = [e for e in ds if (pair(i,d,j,e) if i<j else pair(j,e,i,d))]
                if not choices:
                    break
                tail[j] = choices
            else:
                if verify(extended,tail):
                    return True
        return False

    def audit(subset,witness):
        if witness is None:
            assert not verify([],{i:domains[i] for i in subset})
        else:
            assert math.gcd(witness,math.lcm(*(sizes[i] for i in subset)))==1
            assert legal([(i,witness%sizes[i]) for i in subset])
    return audit


def main():
    start = time.perf_counter()
    deadline = start+720
    tapes = eyes()
    keep = {a for a in range(83) if sum(a in t for t in tapes)>=8}
    assert len(keep)==28
    audit = independent(tapes,keep,deadline)
    failed = []
    report = dict(positive={},minimal=[],by_size={})
    for k in range(1,10):
        counts = Counter()
        for subset in itertools.combinations(range(9),k):
            if any(set(f)<=set(subset) for f in failed):
                counts['implied'] += 1
                continue
            if time.perf_counter()>=deadline:
                raise TimeoutError
            row = decide([tapes[i] for i in subset],keep,deadline)
            witness = row['shared_first']
            assert witness!='UNKNOWN' and row['local_count']>0
            audit(subset,witness)
            label = ' '.join(names[i] for i in subset)
            if witness is None:
                failed.append(subset)
                report['minimal'].append(label)
                counts['minimal'] += 1
            else:
                report['positive'][label] = witness
                counts['positive'] += 1
        assert sum(counts.values())==math.comb(9,k)
        report['by_size'][k] = counts
        print(k,counts,time.perf_counter()-start,flush=True)
        (out/'subsets.json').write_text(json.dumps(report)+'\n')
    assert sum(map(lambda c:sum(c.values()),report['by_size'].values()))==511


if __name__=='__main__':
    main()
