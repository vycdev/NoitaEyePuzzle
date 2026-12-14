"""Regenerate the successful delayed-retry cuts and certify the forced rows."""
import itertools
import time
from collections import Counter,defaultdict
from functools import lru_cache
from boundary import GEN,OUT,P,G,S,H,save
from delays import parse
from verify import sc,ph,w,inputs,openings


@lru_cache(None)
def shuffle(d):
    # All accepted rows are checked as permutations in both directions.
    x=S*pow(G,-d,P)%P
    steps,y=ph.swap_tape(x,82)
    inv=ph.apply(reversed(steps))
    raw,z=sc.fy(x)
    assert y==z and inv==sc.inverse(raw)
    first=next((i for i,j in steps if not j),0)
    assert first==inv[0]
    return x,inv,raw


def replay(c,sched,d,a):
    rows=[]
    seen=set()
    x=S*pow(G,-d,P)%P
    while d>0:
        state,row,raw=shuffle(d)
        assert state==x
        r=row[0]
        if r in seen:
            step=sched[82-r]
            assert 83-r<=step<=c
        else:
            step=c
            if r:
                rows.append(row)
                seen.add(r)
                assert len(rows)<a or d==c
        d-=step
        x=x*PWR[step]%P
    assert len(rows)==len(seen)==a and d==0 and x==S
    assert ph.deal(x,True)==DECKS
    return tuple(rows)


PWR=[pow(G,i,P) for i in range(84)]


def walk(rows,raw,deck,wire,f):
    # Physical row availability at each step, checked independently by
    # row-wise card positions. Reverse exchanges give inv, physical forward
    # exchanges give raw. After each gather the emitted card is now on top.
    pos=sc.inverse(deck)
    read=bytes(q[0] for q in rows)
    inv={r:i for i,r in enumerate(read)}
    codes=bytearray()
    err=None
    for j in range(f,len(wire)):
        g=wire[j]
        r=pos[g]
        assert deck[r]==g
        if r not in inv:
            assert all(deck[q[0]]!=g for q in rows)
            err=(j,g,deck.index(g))
            break
        k=inv[r]
        assert deck[rows[k][0]]==g
        deck=bytes(map(deck.__getitem__,rows[k]))
        pos=pos.translate(raw[k])
        assert pos[g]==0 and deck[0]==g
        codes.append(k)
    return bytes(codes),err


def process(bank_id,rows,full,detail,packets,counts,examples):
    a=len(rows)
    raw=[sc.inverse(q)+bytes(173) for q in rows]
    for deck,f in itertools.product(DECKS,(1,3)):
        key=f'{bank_id}-{deck}-{f}'
        lines=[]
        errs=[]
        for j,msg in enumerate(DATA):
            p,err=walk(rows,raw,DECKS[deck],msg,f)
            lines.append(p)
            errs.append(err)
            if bank_id%251==0:
                x,y=w.decode(DECKS[deck],rows,msg,f)
                assert p==x and (list(err) if err else None)==y
            n=len(p)
            if n>counts[a]['max_depth']:
                counts[a]['max_depth']=n
                examples[a,'max_depth']=[key,w.NAMES[j],n,err]
            counts[a]['panels']+=1
            counts[a]['full_panels']+=err is None
        openings(lines,f)
        counts[a]['packets']+=1
        counts[a]['full_packets']+=not any(errs)
        first=next(((j,*e) for j,e in enumerate(errs) if e),None)
        if first:
            j=first[0]
            counts[a]['first_'+w.NAMES[j]]+=1
            if len(lines[0])>counts[a]['best_E1']:
                counts[a]['best_E1']=len(lines[0])
                examples[a,'first']=[key,first]
        else:
            assert a==82 or max(map(max,lines))<a
            packed=b''.join(lines)
            if packed not in packets:
                packets[packed]=key
                print(key,3,*[p.hex() for p in lines],file=full)
            first=packets[packed]
        print(key,','.join(str(len(v)) for v in lines),
              ','.join('-' if not x else str(x[2]) for x in errs),first,file=detail)


def main():
    global DECKS,DATA
    DECKS,DATA,_=inputs()
    t=time.perf_counter()
    ordered=set()
    bankids={}
    packets={}
    examples={}
    n=Counter()
    counts=defaultdict(Counter)
    with (GEN/'tables.txt').open() as menu,(GEN/'A.txt').open() as hits, \
         (GEN/'cuts.tsv').open('w') as cuts,(GEN/'panels.txt').open('w') as detail, \
         (GEN/'packets.txt').open('w') as full:
        assert int(next(menu).split()[0])==S
        print('cost','schedule','size','distance','bank',sep='\t',file=cuts)
        for setting,line in itertools.zip_longest(menu,hits):
            c,k,*sched=map(int,setting.split())
            b,j,u,v=parse(line)
            assert (b,j)==(c,k)
            if k%1000==0:
                print(c,k,n,len(bankids),len(packets),time.perf_counter()-t,flush=True)
            for a,ds in [(74,u),(82,v)]:
                n[f'{c}/{a}/positive_schedules']+=bool(ds)
                n[f'{c}/{a}/cuts']+=len(ds)
                for d in ds:
                    seq=replay(c,sched,d,a)
                    ordered.add(seq)
                    rows=tuple(sorted(seq))
                    if rows not in bankids:
                        bankids[rows]=len(bankids)
                        counts[a]['banks']+=1
                        process(bankids[rows],rows,full,detail,packets,counts,examples)
                    print(c,k,a,d,bankids[rows],sep='\t',file=cuts)
    receipt=dict(starts=n,ordered=len(ordered),unordered=len(bankids),packets=len(packets),
                 trials=counts,examples={str(k):v for k,v in examples.items()},seconds=time.perf_counter()-t)
    save('delayed',receipt)
    print(receipt)


if __name__=='__main__':
    main()
