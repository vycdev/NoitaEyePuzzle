"""Anonymous sharpness checks. No completion to a named alphabet."""
import itertools
import json
import math
import time
from collections import Counter
from circle import crt, endpoints, eyes, jump, names, out, partitions, positions, sizes
from partial import incidence
from unit_partial import branches


def metrics(seq):
    histogram = Counter(zip(seq[::2],seq[1::2]))
    return len(histogram), -max(histogram.values())


def verify_cut(tapes,a,d):
    ids = itertools.count(83)
    packet = [([next(ids) if v==a else v for v in t],jump(len(t),d)) for t in tapes]
    ends,_ = positions(packet)
    return metrics(ends[:164])


def sharp(tapes,a,witness):
    syms,edges = incidence(tapes,a)
    assert len(syms)==82
    best = list(verify_cut(tapes,a,witness))
    winners = [witness,witness]
    largest = 0
    for giant,dom,x in branches(164,edges):
        free = [i for i in range(164) if not giant>>i&1]
        largest = max(largest,len(free))
        for pattern in partitions(1+len(free)):
            labels = [0]*164
            for i,c in zip(free,pattern[1:]):
                labels[i] = c
            scores = metrics(labels)
            if all(s<=b for s,b in zip(scores,best)):
                continue
            blocks = [0]*(1+max(pattern))
            for i,v in enumerate(labels):
                blocks[v] |= 1<<i
            choices = []
            for n,row in zip(sizes,dom):
                residues = [r for r in range(1,n) if math.gcd(n,r)==1 and (r-x)%math.gcd(540,n)==0]
                assert len(residues)==len(row)
                for r,m in zip(residues,row):
                    if all((m[i]&blocks[labels[i]])==m[i] for i in free if labels[i]):
                        choices.append((n,[n-r]))
                        break
                else:
                    break
            if len(choices)==9:
                d = next(crt(choices))
                check = verify_cut(tapes,a,d)
                for j,(s,c) in enumerate(zip(scores,check)):
                    assert c>=s
                    if c>best[j]:
                        best[j],winners[j] = c,d
    return dict(max_pairs=best[0],min_peak=-best[1],jumps=winners,largest_free=largest)


def substitution(tapes):
    report = json.loads((out/'branch.json').read_text())
    d = report['joint_upper']['jump']
    summary = {}
    for name,t in zip(names,tapes):
        n = len(t)
        row, = [v for v in report['panels'][name].values() if d%n in (v['d'],n-v['d'])]
        drop = set(row['erase'])
        masked = [v if i not in drop else 83+i for i,v in enumerate(t)]
        alphabet = sorted(set(masked))
        packet = [(masked,jump(n,d))]
        classes,_ = positions(packet)
        assert classes==endpoints(packet)[0]
        pairs = dict(zip(alphabet,zip(classes[::2],classes[1::2])))
        assert len({pairs[x] for x in set(masked) if x<83})==len(set(t)-{x for x in t if x not in masked})
        seq = [pairs[v] for v in masked]
        assert all(t[i] not in pairs or pairs[t[i]]!=seq[i] for i in drop)
        assert all(p[1]==seq[(i+d)%n][0] for i,p in enumerate(seq))
        summary[name] = dict(cost=len(drop),pairs=len(set(seq)),
                             doubles=[i for i in range(n-1) if seq[i]==seq[i+1]])
    assert sum(v['cost'] for v in summary.values())==43
    return summary


if __name__=='__main__':
    start = time.perf_counter()
    tapes = eyes()
    result = dict(substitutions=substitution(tapes),partial={})
    print(result,flush=True)
    records = json.loads((out/'unit_partial.json').read_text())['cases']
    assert len(records)==83
    for a,row in records.items():
        if 'jump' in row:
            assert time.perf_counter()-start<300
            result['partial'][a] = sharp(tapes,int(a),row['jump'])
            print(a,result['partial'][a],time.perf_counter()-start,flush=True)
    (out/'sharp.json').write_text(json.dumps(result)+'\n')
