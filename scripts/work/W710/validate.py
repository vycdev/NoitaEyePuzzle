"""Exhaustive forward images, explicit physical tapes and injected excerpts."""
from collections import Counter, defaultdict, deque
from itertools import product, permutations
from common import (main,indep,check,Index,book,decks,write,BOOKS,random,time)

def emit(deck,start,step,word,prev):
    n=len(deck)
    tapes=[[deck[(b+i*d)%n] for i in range(n)] for b,d in zip(start,step)]
    x=main.encode(tapes,word,prev)
    assert x==indep.encode(tapes,word,prev)
    qs=[deque(q) for q in tapes]
    seen=set()
    skips=[]
    for i,a in enumerate(word):
        y,m=indep.emit(qs[a],prev)
        if m==2:
            skips.append((i,a not in seen))
        assert x[i]==y and m in (1,2)
        prev=y
        seen.add(a)
    return bytes(x),skips

def tiny():
    stats=Counter()
    for n,h in [(3,4),(5,2)]:
        deck=bytes(reversed(range(n)))
        words=list(map(bytes,product(range(2),repeat=h)))
        wires=list(map(bytes,product(range(n),repeat=h)))
        for prev in (-1,1):
            valid=defaultdict(set)
            for slots in permutations(range(n),2):
                for steps in product(range(1,n),repeat=2):
                    stats['keys_with_frame']+=1
                    m={a:emit(deck,slots,steps,a,prev)[0] for a in words}
                    for a,b in product(words,repeat=2):
                        valid[a,b].add((m[a],m[b]))
            for a,b in product(words,repeat=2):
                expected=valid[a,b]
                for w,z in product(wires,repeat=2):
                    t,why=check(deck,prev,w,z,a,b)
                    assert (t==h)==((w,z) in expected)
                    stats['reason_'+str(why)]+=1
                    stats['tested']+=1
    assert all(stats['reason_'+str(i)] for i in range(5))
    return stats

def pair_conflicts(deck,prev):
    # Both excerpts separately valid, different stride forced on a repeated letter.
    # Place the conflict right on tier boundaries and immediately after them.
    counts=Counter()
    for k in (1,31,32,47,48,63):
        text=bytes([0]+[1]*(k-1)+[0]+[1]*(63-k))
        slots=[deck.index(10),deck.index(11)]
        w,_=emit(deck,slots,[3,7],text,prev)
        for d in range(4,83):
            z,_=emit(deck,slots,[d,7],text,prev)
            if check(deck,prev,w,z,text,text)==(k,3):
                break
        else:
            raise AssertionError
        with Index(text) as index:
            res=index.run(deck,prev,w,z)
        assert res['possible']==1 and res['joint']==[int(k>=t) for t in (32,48,64)]
        assert res['joint_fail'][2][k]==1
        counts['stride_conflicts']+=1
    # A and B have identical marginal starts, with neither able to use the predecessor.
    v=bytes([10,11,12])
    if prev<0:
        assert check(deck,prev,v,v,b'\0\0\0',b'\1\1\1')==(0,4)
    # Coalesced prefixes must still contribute separately and permit equal offsets.
    t=bytes(68)
    w,_=emit(deck,[1],[82],t[:64],prev)
    with Index(t) as index:
        for cap in (0,1,24,25,26):
            r=index.run(deck,prev,w,w,cap)
            assert r['cap']==(cap<25) and r['possible']==25 and r['joint']==[min(cap,25)]*3
            counts['cap_checks']+=1
    return counts

def injections():
    rng=random.Random(710)
    by={}
    for lang in BOOKS:
        codes,_=book(lang)
        size=len(BOOKS[lang][1])+1
        with Index(codes) as idx:
            for name,deck in decks().items():
                for prev in (-1,5):
                    label=f'{lang}-{name}-c{1 if prev==-1 else 3}'
                    s=by[label]=Counter()
                    for k in range(6):
                        # Require an actually skipped first visit within 32, including c1.
                        for attempt in range(10000):
                            i=rng.randrange(len(codes)-63)
                            j=i if k==0 else rng.randrange(len(codes)-63)
                            a,b=codes[i:i+64],codes[j:j+64]
                            slots=rng.sample(range(83),size)
                            steps=rng.choices(range(1,83),k=size)
                            if prev==5 and k%2==0:
                                v=deck.index(5)
                                if v in slots:
                                    slots[slots.index(v)]=slots[a[0]]
                                slots[a[0]]=v
                            w,x=emit(deck,slots,steps,a,prev)
                            if any(first and t<32 for t,first in x):
                                break
                        else:
                            raise AssertionError
                        assert len(set(slots))==size
                        z,y=emit(deck,slots,steps,b,prev)
                        assert check(deck,prev,w,z,a,b)==(64,0)
                        r=idx.run(deck,prev,w,z)
                        assert not r['cap'] and r['joint'][2]>=1
                        s['injected']+=1
                        s['same_offset']+=int(i==j)
                        s['skipped_first']+=sum(first for _,first in x+y)
                        s['skipped_repeat']+=sum(not first for _,first in x+y)
                        s['pairs_checked']+=r['examined']
                        s['joint64']+=r['joint'][2]
                    s.update(pair_conflicts(deck,prev))
    return by

if __name__=='__main__':
    start=time.monotonic()
    t=tiny()
    print(t,flush=True)
    by=injections()
    summary=sum(by.values(),Counter())
    print(summary)
    write('checks.json',dict(tiny=t,controls=by,total=summary,seconds=time.monotonic()-start))
