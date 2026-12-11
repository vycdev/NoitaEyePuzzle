"""Necessary conditions for full-block translations and arbitrary source charts."""
from itertools import combinations, permutations, product
from time import perf_counter
import json
from trial import OUT, KEYS, DIGITS, panels, route, TEXTS, CHART

ORDERS = list(permutations(range(3)))
MASKS = [(i,bin(i).count('1')) for i in range(1,512)]
PAIRS = list(combinations(range(9),2))


def layout(rows,sizes,k,scope,late):
    """Use cumulative stops from native spans. Partition independently of trial.blocks."""
    w = len(KEYS[k])
    result = []
    for row,counts in zip(rows,sizes):
        runs = []
        start = 2
        for count in (counts if scope=='pair' else [len(row)-2]):
            stop = start+count
            while start < stop:
                block = row[start:min(stop,start+w)]
                if not late or (start>=25 and len(block)==w):
                    runs.append(block)
                start += len(block)
        assert start==len(row)
        result.append(runs)
    return result


def support(packet,k,mode,perm,triples_only=False):
    sets = []
    for body in packet:
        triples = set()
        check = set()
        for block in body:
            n = len(block)
            key = KEYS[k][:n]
            word = sorted(key) if mode[0]=='s' else key
            sign = {'+':1,'-':-1,'0':0}[mode[-1]]
            values = [(v-sign*(ord(c)-65))%125 for v,c in zip(block,word)]
            stream = [DIGITS[v][d] for v in values for d in perm]
            triples.update(zip(stream[:n],stream[n:2*n],stream[2*n:]))
            for i in range(n):
                t = 0
                for pos in (i,i+n,i+n+n):
                    j,r = divmod(pos,3)
                    a = key[j] if not mode.startswith('s') else ''.join(sorted(key))[j]
                    b = (block[j]-sign*'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(a))%125
                    t = t*5 + b//(25,5,1)[perm[r]]%5
                check.add(t)
        assert {25*a+5*b+c for a,b,c in triples}==check
        sets.append(check)
    if triples_only:
        counts = [len(a|b|c) for a,b,c in combinations(sets,3)]
        return [min(counts),sum(t>83 for t in counts)]
    return [len(set.union(*sets)), min(len(sets[a]|sets[b]) for a,b in PAIRS),
            sum(len(sets[a]|sets[b])>83 for a,b in PAIRS)]


def digit_masks():
    # For ciphertext value v and base-five place d, which offsets expose digit four?
    masks = []
    for v in range(125):
        row = []
        for mod in (125,25,5):
            bad = 0
            for b in range(4*mod//5,mod):
                for a in range(b,125,mod):
                    bad |= 1<<((v-a)%125)
            row.append(bad)
        masks.append(row)
    for v,d,a in product(range(125),range(3),range(125)):
        assert bool(masks[v][d] & (1<<a)) == (DIGITS[(v-a)%125][d]==4)
    return masks


BAD = digit_masks()


def bound(packet,w,lane,limit):
    # A clock may contribute one, two or three selected digits to the high lane.
    # Detect subset contradictions with all choices at each clock, independently
    # verifying subset outcomes by intersecting bitsets of surviving choices.
    impossible = set()
    impossible2 = set()
    minima = []
    for j in range(w):
        count = sum(lane*w<=3*j+t<(lane+1)*w for t in range(3))
        if count==0:
            continue
        seen = [[x[j] for x in body if len(x)==w] for body in packet]
        hits = set()
        best = sum(map(len,seen))*3+1
        check_best = best
        valid = [0]*9
        for index,digits in enumerate(combinations(range(3),count)):
            for offset in range(limit):
                bad = [sum(DIGITS[(v-offset)%125][d]==4 for v in row for d in digits) for row in seen]
                hits.add(sum(1<<p for p,t in enumerate(bad) if t))
                best = min(best,sum(bad))
            # Independent bitset intersection and bit-sliced addition.
            counts = [0]
            clip = (1<<limit)-1
            for p,row in enumerate(seen):
                allowed = clip
                for v in row:
                    for d in digits:
                        carry = BAD[v][d]&clip
                        allowed &= ~carry
                        h = 0
                        while carry:
                            if h==len(counts):
                                counts.append(0)
                            counts[h],carry = counts[h]^carry,counts[h]&carry
                            h += 1
                valid[p] |= allowed<<(index*limit)
            possible,lo = clip,0
            for bits in counts[::-1]:
                lo *= 2
                if possible&~bits:
                    possible &= ~bits
                else:
                    lo += 1
            check_best = min(check_best,lo)
        assert best==check_best
        minima.append([j,best])
        masks = [-1]*512
        for m,_ in MASKS:
            if all(m&h for h in hits):
                impossible.add(m)
            masks[m] = masks[m&(m-1)] & valid[(m&-m).bit_length()-1]
            if not masks[m]:
                impossible2.add(m)
        assert impossible==impossible2
    return dict(by_size=[sum(m in impossible for m,n in MASKS if n==i) for i in range(1,10)],
                minimum=sum(x[1] for x in minima),clocks=minima)


def main():
    start = perf_counter()
    rows,sizes = panels()
    result = {}
    controls = 0
    for k,scope,late in product(KEYS,['body','pair'],[False,True]):
        w = len(KEYS[k])
        packet = layout(rows,sizes,k,scope,late)
        chart = {mode+''.join(map(str,order)):support(packet,k,mode,order)
                 for mode in ['o+','o-','s+','s-','o0'] for order in ORDERS}
        translations = {f'{a}/{i}':bound(packet,w,i,a) for a,i in product([26,125],range(3))}
        label = f"{k} {scope} {'late' if late else 'all'}"
        result[label] = dict(chart=chart,translation=translations,
                             full=[sum(len(x)==w for x in body) for body in packet])
        print(label,min(x[0] for x in chart.values()),min(x[1] for x in chart.values()),
              [(v['minimum'],v['by_size']) for v in translations.values()],flush=True)
        for order in ['012','210']:
            s = (k,scope,order,'ST')
            for custom in [True,False]:
                samples = []
                for p,body in enumerate(packet):
                    text = TEXTS[p%3]*4
                    plain = [CHART.index(c) for c in text]
                    if custom:
                        plain = [(r*23+87)%125 for r in plain]
                    run = []
                    for x in body:
                        run.append(route(plain[:len(x)],s,False))
                        plain = plain[len(x):]
                    samples.append(run)
                assert support(samples,k,'o+',ORDERS[0])[0]<=83
                if not custom:
                    for limit in [26,125]:
                        test = bound(samples,w,order.index('0'),limit)
                        assert test['minimum']==0 and not any(test['by_size'])
                controls += 1
    seconds = perf_counter()-start
    print(seconds,controls)
    (OUT/'bounds.json').write_text(json.dumps(dict(seconds=seconds,controls=controls,cases=result))+'\n')


if __name__=='__main__':
    main()
