"""Finite decision controls. The main and reference traversals return no free assignments."""
from collections import Counter
import itertools as it
import random
import subprocess
import time
from model import (ALPHA, CAP, COPY, SEED, TMP, Cell, books, cells, encode, save, slots,
                   tables, wires)
from independent import Reference, digits
from bounds import check, cover_one, audit_cover

FIELDS = 'decision nodes events over mismatch earliest farthest prefixes panel offset reason'.split()


def job(cell, ws, cap, copy, budget=CAP):
    packet = [cell.width,len(cell.B)-1,len(ws),cap,budget,len(copy)]
    packet.extend(k-cell.start for k in copy)
    for row in tables(cell):
        packet.extend(row)
    for w in ws:
        y = slots(cell,w)
        packet.extend([len(y),*y])
    return ' '.join(map(str,packet))+'\n'


def native(jobs):
    cmd = [str(TMP/'search')]
    raw = subprocess.check_output(cmd,input=''.join(jobs),text=True)
    parsed = [dict(zip(FIELDS,map(int,s.split()))) for s in raw.splitlines()]
    assert len(parsed)==len(jobs)
    return parsed


def reference(ref,ws,limit,copy,budget=CAP):
    # Revisit forced steps explicitly in a different order. No compressed wire trie.
    ys = [tuple(ref.y(w)) for w in ws]
    m = ref.m
    schedule = [(i,t) for t in range(max(map(len,ys))) for i,s in enumerate(ys) if t<len(s)]
    used, ranks, history = {},{},{}
    visits=0
    def walk(k):
        nonlocal visits
        if visits==budget:
            return -1
        visits+=1
        while k<len(schedule):
            i,t = schedule[k]
            h = history[i,t-1] if t else ()
            r = ranks[i,t] = ref.rank(ys[i][t],h)
            if i==1 and t+ref.frame in copy and r!=ranks[0,t]:
                return 0
            k+=1
            if r in used:
                history[i,t] = (*h,used[r])[-m:]
            elif len(used)==limit:
                return 0
            else:
                for b in (1,0):
                    used[r]=b
                    history[i,t] = (*h,b)[-m:]
                    out=walk(k)
                    del used[r]
                    if out: return out
                return 0
        return 1
    return walk(0),visits


def brute(ref,ws,limit,copy):
    """Enumerate every full binary table, compute least support and first two rows."""
    best=len(ref.pos)
    feasible=0
    for assignment in it.product((0,1),repeat=len(ref.pos)-1):
        traces=[]
        for w in ws:
            path=[]
            for y in ref.y(w):
                h=[assignment[x] for x in path[-ref.m:]]
                path.append(ref.rank(y,h))
            traces.append(path)
        if all(traces[0][k-ref.frame]==traces[1][k-ref.frame] for k in copy):
            cost=len(set(it.chain(*traces)))
            best=min(best,cost)
            feasible+=cost<=limit
    return int(feasible>0),best


def tiny():
    jobs,expected=[],[]
    seen=Counter()
    # Entire set of pairs of 3-slot permutations and pairs of three-event stable-slot wires.
    for p,q in it.product(list(it.permutations(range(3))),repeat=2):
        for m in range(1,5):
            cell = Cell('tiny','g',1,m,bytes(range(4)),(bytes(p),bytes(q)))
            ref = Reference(cell,True)
            assert tables(cell)==ref.tables()
            seqs = []
            for seq in it.product(range(3),repeat=3):
                w=bytearray([0])
                for y in seq:
                    w.append(y+(y>=w[-1]))
                seqs.append(bytes(w))
            for a,b in it.product(range(27),repeat=2):
                ws = (seqs[a],seqs[b])
                limit=1+(a+2*b)%3
                if m==1:
                    events=set(b''.join(slots(cell,w)[1:] for w in ws))
                    assert cover_one(tables(cell),events)[0]==audit_cover(ref,events)
                for copy in ((),(2,3)):
                    verdict,best=brute(ref,ws,limit,copy)
                    assert verdict==reference(ref,ws,limit,copy)[0]
                    if m==1:
                        assert cover_one(tables(cell),events)[0]<=best
                    seen[f'{len(copy)}-{verdict}']+=1
                    jobs.append(job(cell,ws,limit,copy))
                    expected.append(verdict)
    for r,v in zip(native(jobs),expected):
        assert r['decision']==v,(r,v)
    return dict(cases=len(jobs),full_tables=8*len(jobs),results=seen)


def planted():
    rng=random.Random(SEED)
    jobs,expected=[],[]
    stats=Counter()
    for lang,book,_ in books():
        for cell in cells():
            ref=Reference(cell)
            # Fixed 10-letter restriction of nine independently chosen excerpts.
            ten=ALPHA[lang][:9]+' '
            bank=rng.sample(range(82),10)
            key={c:(r,rng.randrange(2)) for c,r in zip(ten,bank)}
            texts=[]
            for _ in range(9):
                offset=rng.randrange(len(book)-600)
                texts.append(''.join(c for c in book[offset:offset+600] if c in key)[:110])
                assert len(texts[-1])==110
            for k in (*range(cell.start,25),*COPY):
                t=k-cell.start
                texts[1]=texts[1][:t]+texts[0][t]+texts[1][t+1:]
            ws=[encode(cell,i,s,key) for i,s in enumerate(texts)]
            assert check(cell,ws)['roots']>0
            for copy in ((),COPY):
                assert reference(ref,ws,10,copy)[0]==1
                jobs.append(job(cell,ws,10,copy))
                expected.append(1)
                stats['true']+=1
            # Copy constraint with identical preceding states and distinct wire at c29.
            broken=list(ws)
            broken[1]=ws[0][:29]+bytes([next(c for c in cell.B if c not in ws[0][28:31])])+ws[0][30:]
            assert reference(ref,broken,10,COPY)[0]==0
            jobs.append(job(cell,broken,10,COPY))
            expected.append(0)
            stats['false_copy']+=1
            jobs.append(job(cell,ws,1,()))
            expected.append(0)
            assert reference(ref,ws,1,())[0]==0
            stats['too_many']+=1
            jobs.append(job(cell,ws,37,(),1))
            expected.append(-1)
            assert reference(ref,ws,37,(),1)[0]==-1
            stats['cap']+=1
    results=native(jobs)
    assert [r['decision'] for r in results]==expected
    return dict(runs=stats,max_nodes=max(d['nodes'] for d in results))


def run():
    begin=time.perf_counter()
    tiny_stats=tiny()
    print('tiny',tiny_stats, time.perf_counter()-begin,flush=True)
    plant_stats=planted()
    print('plants',plant_stats,time.perf_counter()-begin,flush=True)
    save('controls.json',dict(tiny=tiny_stats,plants=plant_stats,seconds=time.perf_counter()-begin))
    start=time.perf_counter()
    ws=digits()
    assert ws==wires()
    keys,jobs=[],[]
    answers={}
    for c in cells():
        checks=check(c,ws)
        for copy in ((),COPY):
            key=c.name+('-copy' if copy else '-free')
            if checks.get('bound',0)>37 or (copy and not checks['roots']):
                answers[key]=dict(decision=0,nodes=1,reason='cover' if checks.get('bound',0)>37 else 'pair')
            else:
                keys.append(key);jobs.append(job(c,ws,37,copy))
    answers.update(zip(keys,native(jobs)))
    for k in keys:
        d=answers[k]
        if d['decision']!=-1:
            c=next(c for c in cells() if k.startswith(c.name+'-'))
            assert reference(Reference(c),ws,37,COPY if k.endswith('copy') else ())[0]==d['decision']
    counts=Counter(r['decision'] for r in answers.values())
    save('trees.json',dict(records=answers,seconds=time.perf_counter()-start))
    print(counts,time.perf_counter()-start)


if __name__=='__main__': run()
