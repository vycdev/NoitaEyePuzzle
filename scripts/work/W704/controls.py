"""Interleaved positive controls and finite checks by whole-partition re-encoding."""
import re
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter

from core import (P,G,S,ROOT,TARGETS,STOPS,POLICIES,draws,decks,frame,to_slots,intervals,
                  sets,Projection,boundaries,reverse_check,cover,certificate,save)


def corpus(lang):
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang else '')+' '
    source = ('english_pg5186','finnish_pg7000')[lang]
    path = ROOT/'data/reference_texts'/('kalevala_'+source+'.txt')
    return alphabet, re.sub('[^'+alphabet[:-1]+']+', ' ', path.read_text().upper())


def plants(rng):
    # All plants use a real interleaved selector, with no projection or bitmaps.
    # Choose sizes 2..4, including deliberate pairs for singleton draws.
    series = decks()
    for lang in (0,1):
        alpha,text = corpus(lang)
        for stop,c,(offset,skip),mixed in product(STOPS,(1,3),POLICIES,(False,True)):
            b,state = series[stop]
            sizes = [2]*len(alpha)
            for _ in range(83-sum(sizes)):
                i = rng.choice([j for j in range(1,len(alpha)) if sizes[j]<4])
                sizes[i] += 1
            slots = list(range(83))
            if mixed:
                rng.shuffle(slots)
            groups = []
            for w in sizes:
                groups.append(tuple(sorted(slots[:w])))
                slots = slots[w:]
            sources = []
            for i,n in enumerate([99,103,118,102,137,124,119,120,114]):
                j = rng.randrange(len(text)-n)
                sources.append([alpha.index(x) for x in text[j:j+n-c]])
            prev = 5 if c==3 else None
            yield b,state,c,offset,skip,mixed,groups,sources,prev,lang,stop


def encode(groups,b,state,offset,skip,sources,prev,stats):
    pools = [[b[t] for t in g] for g in groups]
    rows = []
    for src in sources:
        streams = [draws(state,min(g) if offset else 0) for g in groups]
        wire = []
        last = prev
        for t,letter in enumerate(src):
            pool = pools[letter][:]
            if last in pool:
                pool.remove(last)
                stats['repeat' if t else 'frame_deletion'] += 1
            if not pool:
                stats['empty'] += 1
                return None
            if len(pool)==1:
                stats['skip' if skip else 'consume'] += 1
            i = 0 if skip and len(pool)==1 else streams[letter](len(pool))
            last = pool[i]
            wire.append(last)
        rows.append(wire)
    return rows


def partitions(n):
    # Restricted growth sequences enumerate Bell(n) unlabeled partitions.
    a = [0]
    def walk(k):
        if len(a)==n:
            yield [tuple(i for i,v in enumerate(a) if v==j) for j in range(k)]
        else:
            for x in range(k+1):
                a.append(x)
                yield from walk(max(k,x+1))
                a.pop()
    yield from walk(1)


def reencodes(groups,b,state,offset,skip,rows,prev,stats):
    owner = {b[x]:i for i,g in enumerate(groups) for x in g}
    sources = [[owner[v] for v in r] for r in rows]
    return encode(groups,b,state,offset,skip,sources,prev,stats)==rows


def small(rng):
    checked = Counter()
    ev = Counter()
    for n in range(2,8):
        tiny = list(partitions(n))
        assert len(tiny)==[0,1,2,5,15,52,203,877][n]
        for offset,skip in POLICIES:
            for case in range(16):
                b = list(range(n))
                rng.shuffle(b)
                state = rng.randrange(1,P)
                prev = None if case%2==0 else rng.randrange(n)
                k = n-1 if case<6 else n
                rows = [[rng.randrange(k) for _ in range(rng.randrange(0,10))] for _ in range(3)]
                if case>=10:
                    g = rng.choice(tiny)
                    src = []
                    for _ in range(3):
                        line = []
                        for _ in range(7):
                            a = [i for i,t in enumerate(g) if len(t)>1 or
                                 (i!=line[-1] if line else b[t[0]]!=prev)]
                            if a:
                                line.append(rng.choice(a))
                        src.append(line)
                    rows = encode(g,b,state,offset,skip,src,prev,ev)
                    if case>=14:
                        rows[0][0] = (rows[0][0]+1)%n
                        checked['mutations'] += 1
                checked['packets'] += 1
                proj = Projection(n,to_slots((rows,prev),b),state)
                allowed = {g for g in set(intervals(n))|set(sets(n))
                           if proj.check(g,offset,skip)<0}
                contiguous = [g for g in allowed if g[-1]-g[0]+1==len(g)]
                bounded = [g for g in allowed if len(g)<=4]
                hit1,hit2 = set(),set()
                for groups in tiny:
                    interval = all(len(g)==g[-1]-g[0]+1 for g in groups)
                    limited = max(map(len,groups))<=4
                    check = reencodes(groups,b,state,offset,skip,rows,prev,ev)
                    assert check == all((g in allowed if len(g)<=4 or len(g)==g[-1]-g[0]+1
                                         else proj.check(g,offset,skip)<0) for g in groups)
                    checked['partitions'] += 1
                    if check and interval:
                        hit1.add(len(groups))
                    if check and limited:
                        hit2.add(len(groups))
                dp = boundaries(n,contiguous)
                second = reverse_check(n,contiguous)
                for q in range(1,n+1):
                    assert bool(dp>>q & 1)==second(n,q)==(q in hit1)
                    assert cover(n,bounded,q)[0]==(q in hit2)
                    checked['yes'] += (q in hit1)+(q in hit2)
                    checked['no'] += (q not in hit1)+(q not in hit2)
                    checked['decisions'] += 2
    assert ev['empty'] and ev['frame_deletion']
    return checked,ev


def full(rng):
    stats = Counter()
    for b,state,c,offset,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows = encode(groups,b,state,offset,skip,sources,prev,stats)
        packet = [([b[74+i],66,5][:c]+r) for i,r in enumerate(rows)]
        assert frame(packet,c)==(rows,prev)
        proj = Projection(83,to_slots(frame(packet,c),b),state)
        assert all(proj.check(g,offset,skip)<0 for g in groups)
        stats['policy_sensitive'] += any(proj.check(g,offset,not skip)>=0 for g in groups)
        stats['unseen'] += 83-len(set(x for r in rows for x in r))
        stats['characters'] += sum(map(len,rows))
        stats['groups'] += len(groups)
        stats['FI' if lang else 'EN'] += 1
        stats['panels'] += 9
        if not mixed:
            eligible = [g for g in intervals(83) if proj.check(g,offset,skip)<0]
            assert boundaries(83,eligible)>>len(groups)&1
            assert reverse_check(83,eligible)(83,len(groups))
        pool = set(groups)
        for _ in range(1024):
            pool.add(tuple(sorted(rng.sample(range(83),rng.randrange(1,5)))))
        eligible = [g for g in pool if proj.check(g,offset,skip)<0]
        assert cover(83,eligible,len(groups))[0] is True
        stats['decoys_tested'] += len(pool)-len(groups)
        assert cover(83,eligible,len(groups),cap=1)==(None,1)
    assert all(stats[k] for k in ('policy_sensitive','repeat','frame_deletion','unseen','skip','consume'))
    return stats


def edge():
    # c3-like fixed previous, singleton ruled out, unused cards are legal.
    for offset,skip in POLICIES:
        pr = Projection(5,([[1,0,1,2,2]],1),S)
        assert pr.check((1,),offset,skip)==0 and pr.check((2,),offset,skip)==4
        assert pr.check((3,4),offset,skip)==-1
        # The previous *wire* changes to a different group. Reusing the
        # last local label here would wrongly reject a singleton.
        assert Projection(2,([[0,1,0]],None),S).check((0,),offset,skip)==-1
    # In a pair the middle visit can be forced by deletion. A third
    # separated visit then exposes development of the local state.
    different = 0
    for s in (S,1465118639,278659395,1914101305):
        for skip in (True,False):
            r = encode([(0,1),(2,)],list(range(3)),s,False,skip,[[0,0,1,0]],None,Counter())
            proj = Projection(3,(r,None),s)
            assert proj.check((0,1),False,skip)==-1
            different += proj.check((0,1),False,not skip)==3
    assert different
    assert cover(5,[(0,1),(2,3)],2)[0] is False
    assert certificate(5,[(0,1),(2,3)])['uncovered']==1
    # The interlocking triples cannot be a disjoint cover despite full support.
    assert cover(6,[(0,1,2),(2,3,4),(1,4,5)],2)[0] is False
    return dict(pair_convention_changed=different)


if __name__=='__main__':
    start = perf_counter()
    rng = Random(704)
    result = dict(edge=edge(),full=full(rng),tiny=small(rng))
    result['seconds'] = perf_counter()-start
    print(result)
    save('controls.json',result)
