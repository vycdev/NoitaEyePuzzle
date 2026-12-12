"""Private two-state transducers reading the card's exact occurrence ordinal."""
from join import *


def demand_masks(row, cap, literal=False):
    # row alphabet of ordinal types is 0..cap-1. Compare labelled tables
    # at start zero with a tree which defines each entry on demand.
    seen=Counter()
    events=[]
    for t,g in enumerate(row):
        events.append((min(seen[g],cap-1),g))
        seen[g]+=1
    counts=Counter()
    if literal:
        gaps=[]
        for t,(_,g) in enumerate(events):
            if g in row[:t]:
                a=t-1-row[:t][::-1].index(g)
                mids=list({row[j]:j for j in range(a+1,t)}.values())
                gaps.append((a,mids))
        for table in it.product(range(4),repeat=2*cap):
            s=0
            bits=0
            for t,(r,g) in enumerate(events):
                k=table[cap*s+r]
                s=k%2
                if k>=2:bits|=1<<t
            mask=0
            for a,mids in gaps:
                b=pop(bits&sum(1<<j for j in mids))
                mask|=1<<(82-b if bits>>a&1 else len(mids)-b)
            counts[mask]+=1
        return counts
    tab={}
    def branch(t,s,front,back,mask):
        while t<len(events):
            r,g=events[t]
            key=(s,r)
            if key not in tab:
                for v in range(4):
                    tab[key]=v
                    branch(t,s,front,back,mask)
                del tab[key]
                return
            if g in front:
                mask|=1<<front.index(g)
                front=front.replace(g,'')
            elif g in back:
                mask|=1<<(82-back.index(g))
                back=back.replace(g,'')
            v=tab[key]
            if v<2:front=g+front
            else:back=g+back
            s=v&1
            t+=1
        counts[mask]+=4**(2*cap-len(tab))
    events=[(r,chr(g)) for r,g in events]
    branch(0,0,'','',0)
    return counts


def verify(row,cap):
    a=demand_masks(row,cap)
    b=demand_masks(row,cap,True)
    assert a==b and sum(a.values())==4**(2*cap)
    return sorted(a)


def screen():
    for i in range(24):
        packet,_,table,starts,bank=plant(i)
        p=i%9
        row=packet[p]
        masks=verify(row,2)
        assert reduce_rows(scan(row,table,starts[p])[0])[0] in masks
    # Direct ordinal-sensitive supplies.
    for i in range(24):
        rng=seed('ordinal',i)
        bank=rng.sample(range(83),27+i%2*3)
        table=rng.choices(range(4),k=6)
        state=rng.randrange(2)
        deck=list(range(83))
        rng.shuffle(deck)
        first=bank[0]
        j=deck.index(66)
        deck[first],deck[j]=66,deck[first]
        row=[]
        for t in range(w539.LENGTHS[i%9]):
            x=first if t==0 else rng.choice([x for x in bank if deck[x]!=row[-1]])
            g=deck.pop(x)
            v=table[state*3+min(2,row.count(g))]
            state=v%2
            deck.insert(82 if v>=2 else 0,g)
            row.append(g)
        assert any(not x&~sum(1<<j for j in bank) for x in verify(row,3))
    packet=w539.eyes()
    records=[]
    # Intersect low-ordinal prefixes. Least truncated within the declared difficulty order.
    unions={k:[0] for k in (27,30)}
    for p in [x for x in ORDER if max(Counter(packet[x]).values())<=4]+[x for x in ORDER if max(Counter(packet[x]).values())>4]:
        row=packet[p]
        cut=next((t for t,g in enumerate(row) if row[:t].count(g)==4),len(row))
        t=time.monotonic()
        masks=verify(row[:cut],4)
        counts={}
        for k in (27,30):
            right=[x for x in masks if pop(x)<=k]
            a=indexed(unions[k],right,k)
            assert a==direct(unions[k],right,k)
            unions[k]=list(a)
            counts[k]=[len(right),sum(a.values()),len(a)]
        records.append(dict(panel=p,cut=cut,distinct=len(masks),minimum=min(map(pop,masks)),
                            counts=counts,seconds=time.monotonic()-t))
        print(records[-1],flush=True)
        if not unions[30]:break
    assert not unions[30]
    (OUT/'ordinal.json').write_text(json.dumps(records)+'\n')


if __name__=='__main__':screen()
