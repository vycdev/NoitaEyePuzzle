"""Schedule-independent necessary conditions for W535."""
from itertools import product
import json
import time

from support import BANKS, costs
from contrast import packet, sample
from deadline import MENU, OUT, ALPHABET, translate, LENGTHS, legal


def allowed(row,word,sign,bank):
    # Mark all offsets where this cell could be generated from the bank.
    m = len(word)
    images = [{(ALPHABET.index(p)+sign*ALPHABET.index(k))%83 for p in bank} for k in word]
    return [sum(1<<j for j in range(m) if c in images[(j+t+sum(row[:t]))%m])
            for t,c in enumerate(row)]


def rotate(mask,d,m):
    d %= m
    return (mask>>d)|((mask&((1<<d)-1))<<(m-d))


def overlap(masks,m):
    return max(sum(1 for x in masks if x&(1<<i)) for i in range(m))


def intersect_span(masks,m,period):
    # A queue of viable starts is unnecessary. Preserve the earliest valid
    # suffix by recomputing the conflicting residue as the left edge moves.
    full = (1<<m)-1
    acc = [full]*period
    left = best = 0
    for t,b in enumerate(masks):
        r = t%period
        acc[r] &= b
        while not acc[r]:
            j = left%period
            left += 1
            acc[j] = full
            for k in range(t-(t-j)%period,left-1,-period):
                acc[j] &= masks[k]
        best = max(best,t-left+1)
    return best


def periodic(row,word,sign,bank,period=8):
    m = len(word)
    allowed_at = allowed(row,word,sign,bank)
    table = costs([row],word,sign,bank)
    lower = len(row)
    biggest = 0
    for d in range(m):
        masks = [rotate(x,d*(t//period),m) for t,x in enumerate(allowed_at)]
        by_votes = len(row)-sum(overlap(masks[r::period],m) for r in range(period))
        by_cost = sum(min(sum(fee[(b+q*d)%m] for q,fee in enumerate(table[r::period]))
                          for b in range(m)) for r in range(period))
        assert by_votes==by_cost
        lower = min(lower,by_cost)
        # Longest compatible suffix per possible offset, per residue.
        starts = [[0]*m for _ in range(period)]
        best = 0
        for t,fee in enumerate(table):
            q,r = divmod(t,period)
            for b in range(m):
                if fee[(b+q*d)%m]:
                    starts[r][b] = t+1
            best = max(best,t+1-max(map(min,starts)))
        assert best==intersect_span(masks,m,period)
        biggest = max(biggest,best)
    assert (lower==0)==(biggest==len(row))
    return [lower,biggest]


def common(rows,word,sign,bank):
    m = len(word)
    table = costs(rows,word,sign,bank)
    rights = [allowed(row,word,sign,bank) for row in rows]
    misses = []
    for t,fee in enumerate(table):
        masks = [r[t] for r in rights if t<len(r)]
        assert len(masks)-overlap(masks,m)==min(fee)
        misses.append(min(fee))
    return sum(misses)


def test():
    tiny = 0
    for word,sign,bank in product(('AZ','BAR','ZEST'),(1,-1),BANKS):
        for start in range(6):
            row = [(start*12+19*t)%83 for t in range(14)]
            missed,best = len(row),0
            for d,x,y in product(range(len(word)),repeat=3):
                n = current = 0
                for i,c in enumerate(row):
                    j = (i+sum(row[:i])+i//2*d+(x,y)[i%2])%len(word)
                    if ALPHABET[(c-sign*ALPHABET.index(word[j]))%83] in bank:
                        current += 1
                        best = max(best,current)
                    else:
                        current = 0
                        n += 1
                missed = min(missed,n)
            assert periodic(row,word,sign,bank,2)==[missed,best]
            tiny += 1
    sources = {l:sample(l) for l in ('EN','FI')}
    controls = json.loads((OUT/'contrast.json').read_text())['positive']
    n = 0
    for lang,a,i,starts,_,_ in controls:
        if i!=1:
            continue
        arm = MENU[a]
        word,sign,date = arm
        rows = []
        for off,length in zip(starts,LENGTHS):
            p = [ALPHABET.index(c) for c in sources[lang][off:off+length-1]]
            rows.append(translate(p,arm,False)[0])
        assert common(rows,word,sign,BANKS[0])==0
        x = rows[a%9]
        assert periodic(x,word,sign,BANKS[0])==[0,len(x)]
        y = x.copy()
        k = len(x)//2
        y[k] = next(v for v in range(83) if v not in x[k-1:k+2] and
                    all((v-sign*ALPHABET.index(c))%83>=30 for c in word))
        assert legal(y)
        assert periodic(y,word,sign,BANKS[0])[0]>0
        assert common([*rows,y],word,sign,BANKS[0])>0
        n += 1
    return dict(exhaustive=tiny,positive=n,damaged=n)


def main():
    start = time.perf_counter()
    result = dict(controls=test(),entries=[])
    rows = packet()
    for a in range(0,12,3):
        word,sign,_ = MENU[a]
        for j,bank in enumerate(BANKS+[BANKS[-1]+'0123456789']):
            joint = common(rows,word,sign,bank)
            stats = [periodic(row,word,sign,bank) for row in rows]
            bad,spans = zip(*stats)
            print(a,j,joint,sum(bad),min(bad),max(spans),bad,spans,flush=True)
            result['entries'].append(dict(arm=a,bank=j,shared=joint,panels=stats))
    result['seconds'] = time.perf_counter()-start
    print(result['seconds'])
    (OUT/'bounds.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
