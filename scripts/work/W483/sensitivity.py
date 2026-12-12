"""End-to-end positive and damaged controls for both alternating charts."""
from collections import Counter
import json
from time import monotonic
from math import factorial
from blocks import physical
from screen import (A, B, MODES, OUT, inputs, pattern, tags, pairs, placements, rng,
                    templates, windows, score, shuffle)


def plant(data,seams,mode):
    r = rng('plant-'+mode,0)
    packet = {}
    for n,v in data.items():
        w = [66]
        while len(w)<len(v):
            x = r.randrange(83)
            if x != w[-1]:
                w.append(x)
        packet[n] = w
    for n,s in [('east1',seams['east1'][0]-13),('west3',1)]:
        v = packet[n]
        while True:
            signs = r.sample(range(83),31)
            w = [signs[i] for i in pattern(tags(A,mode))]
            if v[s-1]!=w[0] and v[s+31]!=w[-1]:
                break
        v[s:s+31] = w
        assert all(x!=y for x,y in zip(v,v[1:]))
    return packet


def pair_grade(data,seams,a):
    # Rebuild sites directly. Calculate pair relations by differences
    # of preceding occurrence counts, independent of the tag producer.
    observations = []
    for n,v in data.items():
        for b in [14]+seams[n]:
            if b<14 or len(v)-b<18:
                continue
            w = v[b-13:b+18]
            observations.append((n,{(i,j) for i in range(31) for j in range(i+1,31) if w[i]==w[j]}))
    t = a+B
    equals = pairs(t)
    best = (0,0)
    for m in MODES:
        counts = [t[13 if m=='restart' and i>=13 else 0:i].count(x) for i,x in enumerate(t)]
        needed = {(i,j) for i,j in equals if m=='plain' or (counts[j]-counts[i])%2==0}
        bound = len({j for i,j in needed if i<13<=j})
        if bound>=4:
            n = len({name for name,q in observations if q==needed})
            best = max(best,(n,n*bound))
    return best


def main():
    start = monotonic()
    data,seams = physical()
    assert (data,seams)==inputs()
    sites = placements(data,seams)
    output = {}
    for m in MODES[1:]:
        packet = plant(data,seams,m)
        tab = templates(A)
        obs = windows(packet,sites)
        value,by_mode = score(tab,obs)
        assert value==pair_grade(packet,seams,A)==by_mode[m] and value[0]==2
        report = dict(positive=value,detail=by_mode)
        for arm in ['N','cue']:
            hist = Counter()
            independent = 0
            for case in range(1,1000):
                r = rng(arm+'-'+m,case)
                if arm=='N':
                    d,_ = shuffle(packet,r)
                    a = A
                    s = score(tab,windows(d,sites))[0]
                else:
                    d = packet
                    t = list(A)
                    r.shuffle(t)
                    a = ''.join(t)
                    s = score(templates(a),obs)[0]
                replay = pair_grade(d,seams,a)
                assert replay==s
                independent += replay>=value
                hist[s] += 1
            tail = (1+sum(v for k,v in hist.items() if k>=value))/1000
            assert tail==(1+independent)/1000
            report[arm] = dict(p=tail,hist={str(k):v for k,v in hist.items()})
        lo,hi = sorted(['N','cue'],key=lambda a:report[a]['p'])
        report[lo]['holm'] = min(1,2*report[lo]['p'])
        report[hi]['holm'] = max(report[lo]['holm'],report[hi]['p'])
        assert report[hi]['holm']<=.05
        w = packet['west3']
        w[1+13+1] = min(set(range(83))-set(w[1:32]))
        broken = score(tab,windows(packet,sites))[0]
        assert broken==pair_grade(packet,seams,A) and broken[0]==1
        report['broken'] = broken
        output[m] = report
        print(m,report,flush=True)
    total = factorial(len(A))
    for k in Counter(A).values():
        total //= factorial(k)
    output['distinct_cues'] = total
    for m in MODES:
        internal = pairs(tags(A,m)[13:])
        assert all(not internal.issubset(pairs(v[i:i+18])) for v in data.values() for i in range(1,len(v)-17))
    output['possible_cues'] = 0
    output['seconds'] = monotonic()-start
    print(total,output['seconds'])
    (OUT/'sensitivity.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__ == '__main__':
    main()
