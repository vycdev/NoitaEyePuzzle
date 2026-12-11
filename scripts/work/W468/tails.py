"""Local support across partial blocks with a repeated clock. No schedule extraction."""
from itertools import product
from time import perf_counter
import json
from bounds import BAD, ORDERS, layout
from trial import OUT, KEYS, DIGITS, CHART, TEXTS, panels, route


def high_cut(packet,w,h,right):
    # Domains represented as bits for six choices of order, each with 125 offsets.
    masks = [(1<<750)-1]*w
    for row in packet:
        n = len(row)
        for pos in range(n*h,n*(h+1)):
            j,r = divmod(pos,3)
            slot = j+right*(w-n)
            for i,perm in enumerate(ORDERS):
                masks[slot] &= ~(BAD[row[j]][perm[r]]<<(125*i))
    return masks


def reduce_domains(packet,w,h,m,right):
    # For one column all digit contributions are nonnegative and additive.
    # Group repeated clocks together before minimizing the other terms.
    cuts = []
    domain = [set(range(750)) for j in range(w)]
    for row in packet:
        n = len(row)
        for c in range(n):
            terms = {}
            for lane,power in zip([h,m,3-h-m],[25,5,1]):
                j,r = divmod(n*lane+c,3)
                slot = j+right*(w-n)
                terms.setdefault(slot,[]).append((row[j],r,power))
            cuts.append({slot:[sum(power*DIGITS[(v-t)%125][order[r]] for v,r,power in parts)
                               for order in ORDERS for t in range(125)] for slot,parts in terms.items()})
    for clause in cuts:
        for j,terms in clause.items():
            domain[j] = {i for i in domain[j] if terms[i]<100}
    assert [sum(1<<i for i in d) for d in domain]==high_cut(packet,w,h,right)
    result = []
    for z in [None]+list(range(6)):
        live = [d.copy() if z is None else {i for i in d if i//125==z} for d in domain]
        stage = 'high'
        trace = []
        while all(live):
            size = sum(map(len,live))
            for ix,clause in enumerate(cuts):
                lo = {j:min(scores[i] for i in live[j]) for j,scores in clause.items()}
                for j,scores in clause.items():
                    cap = 82-sum(lo.values())+lo[j]
                    removed = {i for i in live[j] if scores[i]>cap}
                    if removed:
                        trace.append((ix,j,removed))
                        live[j] -= removed
                if not all(live):
                    break
            if sum(map(len,live))==size:
                stage = 'unknown'
                break
            stage = 'rank'
        if trace:
            assert verify(packet,w,h,m,right,z,domain,trace)==(stage=='rank')
        result.append(stage)
    return result


def verify(packet,w,h,m,right,z,domain,trace):
    # Read index locations anew. For each cut, test the best attainable sum
    # of the other clocks directly from base-five residuals.
    locations = [(row,c) for row in packet for c in range(len(row))]
    live = [d.copy() if z is None else {i for i in d if i//125==z} for d in domain]
    for ix,j,removed in trace:
        row,c = locations[ix]
        n = len(row)
        def score(k,i):
            slot = k-right*(w-n)
            val = (row[slot]-i%125)%125
            return sum(val//5**(2-ORDERS[i//125][r])%5*5**(2-[h,m,3-h-m].index((3*slot+r)//n))
                       for r in range(3) if (3*slot+r)%n==c)
        others = {(c+t*n)//3+right*(w-n) for t in range(3)}-{j}
        lo = sum(min(score(k,i) for i in live[k]) for k in others)
        assert removed<=live[j] and all(score(j,i)+lo>82 for i in removed)
        live[j] -= removed
        if not all(live):
            return True
    return False


def main():
    start = perf_counter()
    rows,sizes = panels()
    result = {}
    controls = 0
    for label,groups in json.loads((OUT/'phases.json').read_text())['common'].items():
        k,scope,_ = label.split()
        w = len(KEYS[k])
        packet = layout(rows,sizes,k,scope,False)
        cases = []
        for a,b,h,m,orders in groups:
            for right in [0,1]:
                stages = reduce_domains(packet[a]+packet[b],w,h,m,right)
                cases.append([a,b,h,m,right,stages])
                print(label,a,b,h,m,right,stages,flush=True)
        for right in [0,1]:
            for h,m in [(1,0),(1,2)]:
                order = ''.join(str([h,m,3-h-m].index(i)) for i in range(3))
                samples = []
                for n in [w,w-1,4,2,1]:
                    plain = [CHART.index(v) for v in TEXTS[right][:n]]
                    raw = route(plain,(k,scope,order,'S-'),False)
                    samples.append([(v+ord(KEYS[k][j+right*(w-n)])-65)%125 for j,v in enumerate(raw)])
                assert reduce_domains(samples,w,h,m,right)[:2]==['unknown','unknown']
                controls += 1
        result[label] = cases
    seconds = perf_counter()-start
    print(seconds,controls)
    (OUT/'tails.json').write_text(json.dumps(dict(seconds=seconds,controls=controls,cases=result))+'\n')


if __name__=='__main__':
    main()
