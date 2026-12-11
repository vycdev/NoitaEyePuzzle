"""Simultaneous feasibility cuts over the W468 clock conventions."""
from functools import lru_cache
import json
from itertools import product, permutations
from time import perf_counter
from trial import OUT, KEYS, DIGITS, TEXTS, CHART, panels
from bounds import ORDERS, layout, BAD


def schedules(k):
    w = KEYS[k]
    yield (0,)*len(w)
    for spelling,step,start,sign in product([w,''.join(sorted(w))],[1,-1],range(len(w)),[1,-1]):
        yield tuple(sign*(ord(spelling[(start+j*step)%len(w)])-65) for j in range(len(w)))


def spans(sizes,scope,first,clock,width):
    start = 0
    for span in (sizes if scope=='pair' else [sum(sizes)]):
        p = 0
        while p<span:
            n = min(first if p==0 else width,span-p)
            yield start+p,n,{'block':0,'span':p,'body':p+start}[clock]%width
            p += n
        start += span


def table(words):
    # Bits encode (schedule, packed digit order). A digit can be either high,
    # middle or low when expanded into a rank.
    w = len(words[0])
    allbits = (1<<(6*len(words)))-1

    @lru_cache(None)
    def masks(value,phase,place):
        result = [0]*5
        for t,word in enumerate(words):
            digits = DIGITS[(value-word[phase])%125]
            for a,order in enumerate(ORDERS):
                result[digits[order[place]]] |= 1<<(6*t+a)
        assert sum(result)==allbits
        return result

    # Residue-first replay. Each offset maps to every bit bearing it.
    weights = {}
    for j in range(w):
        for r in range(3):
            sets = {}
            for t,word in enumerate(words):
                for a,order in enumerate(ORDERS):
                    key = word[j]%125,5**(2-order[r])
                    sets[key] = sets.get(key,0) | 1<<(t*6+a)
            weights[j,r] = sets

    @lru_cache(None)
    def verify(value,phase,place):
        ans = [0]*5
        for (off,power),bits in weights[phase,place].items():
            ans[((value-off)% (5*power))//power] |= bits
        assert ans==masks(value,phase,place)
        return ans
    return allbits,verify


def surviving(row,geometry,w,allbits,lookup):
    live = [allbits]*6
    for start,n,phase in geometry:
        for i in range(n):
            lanes = []
            for t in (i,i+n,i+n+n):
                j,r = divmod(t,3)
                lanes.append(lookup(row[start+j],(phase+j)%w,r))
            for z,(h,m,l) in enumerate(ORDERS):
                if not live[z]:
                    continue
                a,b,c = lanes[h],lanes[m],lanes[l]
                bad = a[4] | a[3] & (b[4]|b[3]|b[2]|b[1]&(c[3]|c[4]))
                ok = a[0]|a[1]|a[2]|a[3] & (b[0]|b[1]&(c[0]|c[1]|c[2]))
                assert ok^bad==allbits and not ok&bad
                live[z] &= ok
            if not any(live):
                return live
    return live


def known(words,w,allbits,lookup):
    count = 0
    # Cover all schedules with balanced lane and packed orders, active clocks and tails.
    for t,word in enumerate(words):
        z,a = t%6,t//6%6
        g = list(spans([24,26,17],'pair',t%w+1,['block','span','body'][t%3],w))
        row = []
        text = TEXTS[t%2]
        for start,n,phase in g:
            src = [DIGITS[CHART.index(c)] for c in text[start:start+n]]
            stream = [d[ORDERS[z].index(j)] for j in range(3) for d in src]
            for j in range(n):
                y = sum(stream[3*j+r]*5**(2-ORDERS[a][r]) for r in range(3))
                row.append((y+word[(phase+j)%w])%125)
        assert surviving(row,g,w,allbits,lookup)[z] & (1<<(6*t+a))
        count += 1
    return count


def common_order(rows,sizes):
    report = {}
    base = json.loads((OUT/'pairs.json').read_text())['cases']
    for label,record in base.items():
        gaps = []
        k,scope,subset = label.split()
        packet = layout(rows,sizes,k,scope,False)
        w = len(KEYS[k])
        for a,b,h,m,_,_,_ in record['gaps']:
            viable = []
            for order in ORDERS:
                ok = True
                for j in range(w):
                    bad = 0
                    for block in packet[a]+packet[b]:
                        if len(block)==w:
                            for r in range(3):
                                if (3*j+r)//w==h:
                                    bad |= BAD[block[j]][order[r]]
                    if bad==(1<<125)-1:
                        ok = False
                if ok:
                    viable.append(order)
            gaps.append([a,b,h,m,viable])
        if gaps:
            report[label] = gaps
    return report


def main():
    start = perf_counter()
    rows,sizes = panels()
    result = dict(common=common_order(rows,sizes),cases={})
    print(result['common'],flush=True)
    for k in KEYS:
        w = len(KEYS[k])
        words = list(schedules(k))
        allbits,lookup = table(words)
        controls = known(words,w,allbits,lookup)
        for scope in ['body','pair']:
            counts = [0]*9
            pair = 0
            for first,clock in product(range(1,w+1),['block','span','body']):
                seen = [0]*6
                for p,row in enumerate(rows):
                    g = spans(sizes[p],scope,first,clock,w)
                    live = surviving(row[2:],g,w,allbits,lookup)
                    for z,mask in enumerate(live):
                        counts[p] += bin(mask).count('1')
                        pair += bin(seen[z]&mask).count('1')
                        seen[z] |= mask
            result['cases'][k+' '+scope] = dict(controls_per_key=controls,per_panel=w*3*36*len(words),
                                               survivors=counts,additional_bodies=pair)
            print(k,scope,result['cases'][k+' '+scope],flush=True)
    result['seconds'] = perf_counter()-start
    print(result['seconds'])
    (OUT/'phases.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
