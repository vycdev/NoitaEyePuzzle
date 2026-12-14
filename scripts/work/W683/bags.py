"""Cross-check W683 disjoint rank-pool certificates."""
import csv
from collections import Counter
import itertools
import random
import subprocess
from time import perf_counter
from rows import (GEN,OUT,PANELS,decode,menu,save)
from physical import play
from main import header
from cyclic_pool_pair_bound import pair_witness
from shuffled_pool_pair_bound import pair_conflict


def packets():
    with (GEN/'ranks.tsv').open() as f:
        it=csv.DictReader(f,delimiter='\t')
        for k in menu():
            entries=[]
            for panel in PANELS:
                rec=next(it)
                assert (rec['setting'],rec['panel'])==(k.name(),panel)
                entries.append(bytes.fromhex(rec['rank_hex']))
            start=2 if k.frame in ('sent','skip') else k.start
            yield k,start,[r[start-k.start:] for r in entries]


def ok(lines,a,b,rule):
    # Fresh bags have complete pairs from the first observed member.
    for seq in lines:
        xs=[v for v in seq if v==a or v==b]
        if rule=='cycle' and any(x==y for x,y in zip(xs,xs[1:])):
            return False
        if rule!='cycle':
            even=any(x==y for x,y in zip(xs[::2],xs[1::2]))
            if even and (rule=='fresh' or any(x==y for x,y in zip(xs[1::2],xs[2::2]))):
                return False
    return True


def plants():
    rng=random.Random(6834)
    cnt=0
    for i,k in enumerate(menu()):
        count=(27,30)[(i//3)%2]
        order=list(range(82))
        rng.shuffle(order)
        rule=['cycle','partial','fresh'][i%3]
        pools=[order[j::count] for j in range(count)]
        bags=[b[:] for b in pools]
        if rule!='fresh':
            bags=[b[rng.randrange(len(b)):] for b in bags]
        payload=[]
        for _ in range(165):
            j=rng.randrange(count)
            if not bags[j]:
                bags[j]=pools[j][:]
                if rule!='cycle':
                    rng.shuffle(bags[j])
            payload.append(bags[j].pop(0))
        m=i%9
        wire=play(k,m,header(k,m),payload)[0]
        verified=decode(k,wire)[0]
        assert list(verified)==payload
        for group in pools:
            for a,b in itertools.combinations(group,2):
                assert ok([verified],a,b,rule)
                cnt+=1
    return cnt


def main():
    before=perf_counter()
    good=plants()
    then=perf_counter()
    data={k.name():(start,lines) for k,start,lines in packets()}
    parts=[]
    for name,(start,lines) in data.items():
        assert set(b''.join(seq[3-start:] for seq in lines))==set(range(82))
        parts.append(' '.join([name,str(start),*(seq.hex() for seq in lines)]))
    with (OUT/'bags.csv').open('w') as f:
        subprocess.run([GEN/'bags'],input='\n'.join(parts)+'\n',text=True,stdout=f,check=True)
    mid=perf_counter()
    rows=list(csv.DictReader((OUT/'bags.csv').open()))
    assert len(rows)==936
    rng=random.Random(68341)
    checks=Counter()
    for row in rows:
        start,lines=data[row['setting']]
        rule=row['rule']
        if rule!='fresh':
            lines=[v[3-start:] for v in lines]
        labels=[i for i,x in enumerate(row['certificate_in_rank_order']) if x=='1']
        assert len(labels)==int(row['lower'])
        # Directly verify within each panel using intervening equalities.
        for a,b in itertools.combinations(labels,2):
            assert not ok(lines,a,b,rule)
            checks[rule]+=1
        if rule!='fresh':
            predicate=pair_witness if rule=='cycle' else pair_conflict
            for _ in range(32):
                a,b=rng.sample(range(82),2)
                assert (predicate(lines,a,b) is None)==ok(lines,a,b,rule)
                checks['reference']+=1
    summary={rule:Counter(int(r['lower']) for r in rows if r['rule']==rule)
             for rule in ('cycle','partial','fresh')}
    info=dict(short_binary=8191,summary=summary,checks=checks,planted_pairs=good,
              seconds=[then-before,mid-then,perf_counter()-mid])
    save('bags.json',info)
    print(info)


if __name__=='__main__':
    main()
