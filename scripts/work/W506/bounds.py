"""Palette impossibility via integer inequalities, no Eye key extraction."""
import json
import time
from itertools import combinations, permutations
from screen import OUT, ABC, RING, inputs, verse, key, COUNTS

LETTERS=sorted(set(ABC.index(c) for c in RING))
Q=[RING.count(ABC[i]) for i in LETTERS]
PALS=[ABC[:30],ABC[:30]+ABC[68:],ABC[:30]+ABC[68:]+".,:;!?-'"+chr(34)]


def certificate(costs,qty):
    # Raising the prices of a set increases the sum of phase minima
    # once for each phase whose cheapest options all belong to that set.
    prices=[0]*len(qty)
    subsets=range(1<<len(qty))
    capacity=[sum(q for i,q in enumerate(qty) if mask>>i&1) for mask in subsets]
    while True:
        counts=[0]*len(subsets)
        value=-sum(q*p for q,p in zip(qty,prices))
        for row in costs:
            charged=[x+y for x,y in zip(row,prices)]
            m=min(charged)
            value+=m
            counts[sum(1<<j for j,x in enumerate(charged) if x==m)]+=1
        for i in range(len(qty)):
            for mask in subsets:
                if mask>>i&1:
                    counts[mask]+=counts[mask^(1<<i)]
        excess=[a-b for a,b in zip(counts,capacity)]
        if max(excess)==0:
            return value,prices
        mask=excess.index(max(excess))
        prices=[p+((mask>>i)&1) for i,p in enumerate(prices)]


def verify(columns,alphabet,sign,prices,answer):
    # Build sets by direct encryption, charge one price per original ring slot.
    reachable=[{(ABC.index(c)+sign*k)%83 for c in alphabet} for k in LETTERS]
    due=sum(prices[LETTERS.index(ord(c)-65)] for c in RING)
    choices=[]
    for col in columns:
        offers=[len(col)-sum(x in group for x in col)+p for group,p in zip(reachable,prices)]
        due-=min(offers)
        choices.append({i for i,x in enumerate(offers) if x==min(offers)})
    assert -due==answer
    # Capacitated Hall inequalities, without constructing a matching.
    for n in range(1,len(Q)+1):
        for subset in combinations(range(len(Q)),n):
            assert sum(s.issubset(subset) for s in choices)<=sum(Q[i] for i in subset)


def measure(packet,alphabet,sign):
    cols=[[x for row in packet for x in row[i::83]] for i in range(83)]
    allowed=set(map(ABC.index,alphabet))
    support={ (p+sign*k)%83 for p in allowed for k in LETTERS }
    forced=sum(x not in support for row in packet for x in row)
    assert forced==sum(all(ABC[(x-sign*k)%83] not in alphabet for k in LETTERS)
                       for col in cols for x in col)
    costs=[[sum((x-sign*k)%83 not in allowed for x in col) for k in LETTERS] for col in cols]
    val,prices=certificate(costs,Q)
    verify(cols,alphabet,sign,prices,val)
    free=sum(min(c) for c in costs)
    assert val>=free>=forced
    return dict(forced=forced,free=free,bound=val,prices=prices)


def general(packet,alphabet):
    # Any common phase shift, unrestricted by the phrase or multiplicities.
    cols=[[x for row in packet for x in row[i::83]] for i in range(83)]
    ok=set(map(ABC.index,alphabet))
    floor=sum(min(sum((x-k)%83 not in ok for x in col) for k in range(83)) for col in cols)
    counter=[[0]*83 for _ in range(83)]
    for row in packet:
        for i,x in enumerate(row):
            for p in ok:
                counter[i%83][(p-x)%83]+=1
    assert floor==sum(map(len,packet))-sum(map(max,counter))
    return floor


def tests():
    for z in range(50):
        costs=[[(i*i+z*i*j+3*j+z)%7 for j in range(3)] for i in range(7)]
        exact=min(sum(row[x] for row,x in zip(costs,p)) for p in permutations([0,0,1,1,2,2,2]))
        assert certificate(costs,[2,2,3])[0]==exact
    for s in [1,-1]:
        k=key(COUNTS)[1]
        plant=[[(ABC.index(c)+s*ABC.index(k[i%83]))%83 for i,c in enumerate(t)] for t in verse()]
        for pal in PALS:
            assert measure(plant,pal,s)['bound']==general(plant,pal)==0
            invalid=next(x for x in range(83) if all(ABC[(x-s*j)%83] not in pal for j in LETTERS))
            assert measure([[invalid]],pal,s)['bound']==1


def main():
    start=time.perf_counter()
    tests()
    packet=[row[2:] for row in inputs()]
    out=dict(letters=LETTERS,counts=Q,palettes=PALS,subsets=[])
    for size in (9,1,3):
        for indices in combinations(range(9),size):
            subset=[packet[i] for i in indices]
            record=dict(indices=indices,n=sum(map(len,subset)),palettes=[])
            for pal in PALS:
                record['palettes'].append(dict(any_shift=general(subset,pal),
                    plus=measure(subset,pal,1),minus=measure(subset,pal,-1)))
            out['subsets'].append(record)
            if size==9:
                print(record,flush=True)
        for i in range(3):
            values=[(r['palettes'][i][s]['bound'],r['n']) for r in out['subsets']
                    if len(r['indices'])==size for s in ['plus','minus']]
            print(size,i,min(values),min(values,key=lambda pair:pair[0]/pair[1]))
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'bounds.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
