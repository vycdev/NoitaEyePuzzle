"""Count decimal walks consistent with the generous plaintext alphabet."""
import itertools
import json
import time
from bounds import allowed, rotate
from contrast import packet, sample
from deadline import MENU, OUT, ALPHABET, translate, LENGTHS, NAMES
from support import BANKS, costs, phase_costs, distribution, halves

BANK = BANKS[-1]+'0123456789'


def masks_for(row,word,sign):
    m = len(word)
    table = costs([row],word,sign,BANK)
    free = allowed(row,word,sign,BANK)
    phases = []
    for d in range(m):
        masks = [(1<<m)-1]*8
        for t,mask in enumerate(free):
            masks[t%8] &= rotate(mask,d*(t//8),m)
        fees = phase_costs(table,d)
        assert masks==[sum(1<<j for j,v in enumerate(f) if not v) for f in fees]
        phases.append(masks)
    return phases


def ways(phases,radix=10):
    m = len(phases)
    at_zero = total = 0
    for d,masks in enumerate(phases):
        if not all(masks):
            continue
        choices = [[j for j in range(m) if b>>j&1] for b in masks]
        for j in choices[0]:
            end = (j+d)%m
            states = [int(x==j) for x in range(m)]
            for r in range(1,8):
                states = [sum(states[(x-k)%m] for k in range(radix))
                          if masks[r]>>x&1 else 0 for x in range(m)]
            count = sum(states[(end-k)%m] for k in range(radix))
            # Independent meet in the middle, testing differences between
            # feasible phase labels instead of advancing with digit values.
            left = {j:1}
            for r in (1,2,3,4):
                left = {v:sum(n for u,n in left.items() if (v-u)%m<radix) for v in choices[r]}
            right = {end:1}
            for r in (7,6,5,4):
                right = {v:sum(n for u,n in right.items() if (u-v)%m<radix) for v in choices[r]}
            assert count==sum(n*right[v] for v,n in left.items())
            total += count
            if j==0:
                at_zero += count
    return [at_zero,total]


def paired(first,second):
    m = len(first)
    counts = []
    for delta in range(m):
        together = [[a&rotate(b,delta,m) for a,b in zip(u,v)] for u,v in zip(first,second)]
        counts.append(ways(together))
    return counts[0][0],sum(n for _,n in counts)


def tests():
    for a in range(0,12,3):
        word,sign,_ = MENU[a]
        m = len(word)
        row = [(i*17+2)%83 for i in range(19)]
        total = anchored = 0
        for digits in itertools.product(range(2),repeat=8):
            for start in range(m):
                j = start
                for t,c in enumerate(row):
                    if ALPHABET[(c-sign*ALPHABET.index(word[j]))%83] not in BANK:
                        break
                    j = (j+1+c+digits[t%8])%m
                else:
                    total += 1
                    anchored += start==0
        assert ways(masks_for(row,word,sign),2)==[anchored,total]
        assert ways([[(1<<m)-1]*8]*m)==[10**8,m*10**8]
        assert ways([[0]+[(1<<m)-1]*7]*m)==[0,0]
    # Two distinct legal K panels with the same generating date.
    sources = {l:sample(l) for l in ('EN','FI')}
    n = 0
    for lang,a,i,starts,_,_ in json.loads((OUT/'contrast.json').read_text())['positive']:
        if i!=1:
            continue
        pair = []
        for off,length in zip(starts[:2],LENGTHS):
            p = [ALPHABET.index(c) for c in sources[lang][off:off+length-1]]
            c = translate(p,MENU[a],False)[0]
            pair.append(masks_for(c,*MENU[a][:2]))
        assert paired(*pair)[0]>0
        n += 1
    return n


def main():
    start = time.perf_counter()
    rows = packet()
    old = json.loads((OUT/'bounds.json').read_text())
    result = dict(positivePairs=tests(),entries=[])
    for ent in old['entries']:
        if ent['bank']!=3:
            continue
        a = ent['arm']
        word,sign,_ = MENU[a]
        dist = distribution(costs(rows,word,sign,BANK))
        assert dist==halves(rows,word,sign,BANK)
        possible = {}
        for name,row,(bad,length) in zip(NAMES,rows,ent['panels']):
            ph = masks_for(row,word,sign)
            assert any(all(b) for b in ph)==(bad==0)
            if bad==0:
                possible[name]=ph
        individual = {k:ways(v) for k,v in possible.items()}
        pairs = {k+'-'+l:paired(possible[k],possible[l]) for k,l in itertools.combinations(possible,2)}
        result['entries'].append(dict(arm=a,histogram=dist,individual=individual,pairs=pairs))
        print(a,min(dist),max(dist),individual,pairs,flush=True)
    result['seconds'] = time.perf_counter()-start
    print(result['seconds'])
    (OUT/'decimal.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
