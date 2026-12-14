"""Swap-to-top order obstruction. No inverse problem or deck fit.

The input to the union checker contains sets of ranks only, with no reset
slots or card labels. It checks a relaxation of the necessary support test.
"""
from collections import Counter
import csv
from functools import lru_cache
import itertools as it
import random
import subprocess
import time
import trial as t
import scatter

BIN = t.ROOT / 'generated/work_W693/unions'
I = t.I


def origins(wire, z, k, n=83):
    src = list(range(n))
    last = z
    if k.init == 'frame':
        last = wire[k.start-1]
        src[z], src[last] = src[last], src[z]
    trace = []
    for g in wire[k.start:]:
        if g == last:
            return None
        trace.append(src[g])
        src[last], src[g] = src[g], src[last]
        last = g
    return bytes(trace)


def returns(wire, z, k):
    # At the first event after a card leaves the top it takes that
    # event's source slot. It retains this source through its next read.
    top = wire[k.start-1] if k.init == 'frame' else z
    exit_at = {top: 0}
    out = bytearray()
    for j, g in enumerate(wire[k.start:]):
        if g in exit_at:
            u = exit_at[g]
            if j == u:
                return None
            out.append(out[u])
        else:
            out.append(top if g == z else g)
        exit_at[g] = j+1
    return bytes(out)


def partitions(packet, other, k, n=83):
    for z in range(n):
        original = [origins(a, z, k, n) for a in packet]
        alt = [returns(b, z, k) for b in other]
        assert original == alt
        if None in original:
            yield z, None
            continue
        token = b''.join(original)
        assert z not in token
        groups = [[] for _ in range(n)]
        for j, x in enumerate(token):
            groups[x].append(j)
        # Python sort is stable, initial group order is numerical.
        yield z, tuple(tuple(g) for g in sorted(groups, key=len, reverse=True) if g)


def cumulative(wire, k, custom=None):
    """Gather: walk a deck of slots, then invert it at each event."""
    base, rows = t.materials(k.stop) if custom is None else custom
    index = base if k.order == 'deck' else range(len(base))
    bank = {g: t.orient(q, k.direction) for g, q in zip(index, rows)}
    gathered = bytes(range(len(base)))
    maps = []
    for g in wire[k.start:]:
        maps.append(t.orient(gathered, 'inverse'))
        row = bank[g]
        gathered = bytes(gathered[i] for i in row)
        if k.evolve == 'square':
            bank[g] = bytes(row[i] for i in row)
    return maps


def forwarded(wire, k, custom=None):
    pos, dest = scatter.materials(k.stop) if custom is None else custom
    slot = bytes(range(len(pos)))
    visits = Counter()
    maps = []
    for g in wire[k.start:]:
        maps.append(slot)
        h = pos[g] if k.order == 'deck' else g
        step = scatter.powered(dest[h], visits[g], k.direction == 'inverse')
        slot = slot.translate(step.ljust(256, b'\xff'))
        if k.evolve == 'square':
            visits[g] += 1
    return maps


def masks(maps, group):
    # Discard starting slot, allow all 82 choices independently per source.
    out = set()
    for column in it.islice(zip(*(maps[j] for j in group)), 1, None):
        out.add(sum(1 << r for r in set(column)))
    return tuple(sorted(out))


def case(k, packet, other, n=83):
    tracks = [cumulative(w, k) for w in packet]
    assert tracks == [forwarded(w, k) for w in other]
    for w, maps in zip(packet, tracks):
        d = t.materials(k.stop)[0]
        names = origins(w, d[0], k, n)
        pred = bytes(action[d.index(x)] for x, action in zip(names, maps))
        assert pred == t.physical(k, w[:k.start], w[k.start:], False)[0]
    flat = list(it.chain.from_iterable(tracks))
    cache = lru_cache(None)(lambda block: masks(flat, block))
    for z, blocks in partitions(packet, other, k, n):
        if blocks is None:
            yield z, (), ()
        else:
            yield z, tuple(map(len, blocks[:12])), tuple(map(cache, blocks[:12]))


def swaps():
    return [k for k in t.programs() if k.move == 'swap' and k.selector == 'label']


def complements(maps, group):
    # Independent negative representation using the card-to-slot path.
    universe = set(range(1, 83))
    answers = set()
    for slot in range(1, len(maps[0])):
        left = universe.copy()
        for j in group:
            left.discard(maps[j][slot])
        answers.add(sum(2**j for j in left))
    return tuple(sorted(answers))


def pack(masks):
    return str(len(masks))+' '+' '.join(f'{m % 2**64} {m >> 64}' for m in masks)


def prove(proc, both, limit):
    body = [f'{len(both)} {limit}']
    for pos, neg in both:
        body.extend([pack(pos), pack(neg)])
    proc.stdin.write('\n'.join(body)+'\n')
    proc.stdin.flush()
    a, n, d, b, m, e = map(int, proc.stdout.readline().split())
    if a == 1 and b == 1:
        assert d == e
        return 'reject', n, d, m, e
    if 2 in (a,b):
        return 'cap', n, d, m, e
    assert a == b == 0
    return 'open', n, d, m, e


def paired(maps, second, block):
    a = masks(maps, block)
    b = complements(second, block)
    assert a == tuple((2**83-2) ^ x for x in reversed(b))
    return a, b


def tiny(proc, rng):
    n = 5
    k0 = swaps()[0]
    totals = Counter()
    # Enumerate payloads of length three and every reset, both frame rules.
    for init, evo in it.product(('frame','reserved'), ('static','square')):
        k = k0._replace(init=init, evolve=evo)
        d = bytes(range(n))
        rows = [bytes([0]+rng.sample(range(1,n), n-1)) for _ in range(n)]
        dest = list(map(scatter.inverse, rows))
        for word in it.product(range(n),repeat=3):
            wire = bytes([1, *word])
            maps = cumulative(wire, k, (d,rows))
            rev = forwarded(wire, k, (d,dest))
            assert maps == rev
            for z, blocks in partitions([wire], [wire], k, n):
                true_min = n
                for tail in it.permutations(j for j in range(n) if j != z):
                    deck = bytes((z,)+tail)
                    r = t.physical(k, wire[:1], wire[1:], False, (deck,rows))[0]
                    totals['tiny_decks'] += 1
                    if blocks is None:
                        assert len(r)<3
                    else:
                        src = origins(wire,z,k,n)
                        assert bytes(m[deck.index(x)] for x,m in zip(src,maps)) == r
                        true_min = min(true_min,len(set(r)))
                if blocks is None:
                    totals['tiny_illegal'] += 1
                    continue
                choices = [paired(maps,rev,block) for block in blocks]
                # Independent Cartesian product over source slots, with replacement.
                relaxed = min(len({maps[j][v] for block,v in zip(blocks,assignment)
                                   for j in block})
                              for assignment in it.product(range(1,n),repeat=len(blocks)))
                assert relaxed <= true_min
                for limit in (relaxed-1, relaxed):
                    verdict = prove(proc, choices, limit)[0]
                    assert verdict == ('reject' if limit < relaxed else 'open')
                    totals['tiny_'+verdict] += 1
                totals['tiny_strict_relaxation'] += relaxed < true_min
    return totals


def plants(proc, rng):
    counts = Counter()
    src = dict(t.texts())
    for k in swaps():
        d, rows = t.materials(k.stop)
        dest_order = scatter.materials(k.stop)[0]
        for kind in ('EN','FI','holes'):
            # Fixed row directory even when the live reset changes.
            deck = bytes(rng.sample(range(83),83))
            attached = [rows[dest_order[g] if k.order=='deck' else g] for g in I]
            supplied = k._replace(order='number')
            packet, ranks = [], []
            sites = rng.sample(range(1,83),37)
            for i in range(9):
                frame = bytes([d[74+i],66,5][:k.start])
                if kind in src:
                    book = t.BOOKS[kind+'last']
                    a = rng.randrange(len(src[kind])-120)
                    pt = bytes(book.index(c)+1 for c in src[kind][a:a+120])
                else:
                    pt = bytes(sites + rng.choices(sites,k=83))
                w = t.physical(supplied,frame,pt,True,(deck,attached))[0]
                packet.append(frame+w)
                ranks.append(pt)
            maps = [cumulative(w,k) for w in packet]
            second = [forwarded(w,k) for w in packet]
            for i,w in enumerate(packet):
                names = origins(w,deck[0],k)
                assert names == returns(w,deck[0],k)
                assert bytes(m[deck.index(x)] for x,m in zip(names,maps[i])) == ranks[i]
            tracks = sum(maps,[])
            rev = sum(second,[])
            blocks = next(b for z,b in partitions(packet,packet,k) if z==deck[0])
            assert blocks
            # Verify compatibility by the actual supplied ranks as a witness,
            # independent of the order in which the checker would visit branches.
            union = set()
            flat = b''.join(ranks)
            for block in blocks:
                a,b = paired(tracks,rev,block)
                used = {flat[j] for j in block}
                assert sum(1 << x for x in used) in a
                union |= used
            assert len(union) <= (37 if kind=='holes' else len(book))
            counts[kind] += 1
    return counts


def audit(proc):
    before = time.monotonic()
    rng = random.Random(693)
    checks = tiny(proc,rng)
    checks.update(plants(proc,rng))
    print('checks',checks,flush=True)
    mid = time.monotonic()
    packet, other, _ = t.packet()
    rows = []
    summary = Counter()
    programs = Counter()
    runs = Counter()
    for k in swaps():
        cached = {}
        second = sum([forwarded(w,k) for w in other],[])
        tracks = sum([cumulative(w,k) for w in packet],[])
        assert second == tracks
        # Supplied deck check including emitted labels on the real wires.
        for w in packet:
            d = t.materials(k.stop)[0]
            names = origins(w, d[0], k)
            pred = bytes(action[d.index(x)] for x, action in zip(names,cumulative(w,k)))
            assert pred == t.physical(k, w[:k.start], w[k.start:], False)[0]
        options = lru_cache(None)(lambda b: paired(tracks,second,b))
        status = Counter()
        for z, blocks in partitions(packet,other,k):
            if blocks is None:
                rows.append([k.tag(),z,'top',None,0,0,0,0,''])
                status['top'] += 1
                continue
            blocks = blocks[:12]
            # Reuse an identical rejected prefix only. Counts are per proof.
            for lim in (37,30,27):
                result = None
                for j in range(1,len(blocks)+1):
                    prefix = (lim,blocks[:j])
                    if prefix in cached:
                        result = cached[prefix]
                        break
                if result is None:
                    result = prove(proc,[options(b) for b in blocks],lim)
                    runs['proofs'] += 1
                    runs['dfs'] += result[1]
                    runs['bfs'] += result[3]
                    if result[0]=='reject':
                        cached[lim,blocks[:result[2]]] = result
                verdict,n,d,m,e = result
                summary[verdict+str(lim)] += 1
                rows.append([k.tag(),z,verdict,lim,n,d,m,e,
                             ' '.join(str(len(b)) for b in blocks[:max(d,e)])])
                if verdict == 'reject':
                    status[lim] += 1
                    break
            else:
                status[0] += 1
        assert sum(status.values()) == 83
        programs[min(x for x in status if x!='top')] += 1
        summary['top'] += status['top']
        print(k.tag(),status,flush=True)
    with (t.OUT/'order.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','initial_top','verdict','limit','dfs','depth','bfs',
                         'levels','group_sizes'])
        writer.writerows(rows)
    answer=dict(checks=checks,by_top=summary,all_tops=programs,work=runs,
                seconds=dict(checks=mid-before,eyes=time.monotonic()-mid))
    t.save('order.json',answer)
    print(answer)


if __name__ == '__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          text=True) as proc:
        try:
            audit(proc)
        finally:
            proc.stdin.close()
    assert proc.returncode == 0
