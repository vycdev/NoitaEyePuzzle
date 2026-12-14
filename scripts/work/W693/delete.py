"""Top-independent swap obstruction, using virtual sources instead of top cases."""
from collections import Counter
import csv
import itertools as it
import random
import subprocess
import time
import order as o
import trial as t

BIN = t.ROOT / 'generated/work_W693/delete'


def families(packet, other, k, n=83):
    # The spare name n is never emitted. It represents the unconstrained top.
    token = b''.join(o.origins(w, n, k, n+1) for w in packet)
    path = b''.join(o.returns(w, n, k) for w in other)
    assert token == path and n not in token
    groups = [[] for _ in range(n)]
    for j,x in enumerate(token):
        groups[x].append(j)
    # Check the transfer to every possible initial top on actual trajectories.
    for z in range(n):
        actual = [o.origins(w,z,k,n) for w in packet]
        alt = [o.returns(w,z,k) for w in other]
        assert actual == alt
        if None not in actual:
            flat = b''.join(actual)
            assert all(x==z or x==y for x,y in zip(token,flat))
    return groups


def candidates(maps,check,groups):
    # Score the total distinct-rank requirement before coalescing any equal masks.
    records = []
    for x,group in enumerate(groups):
        if not group:
            continue
        per_slot = [set(col) for col in list(zip(*(maps[j] for j in group)))[1:]]
        total = sum(len(s) for s in per_slot)
        records.append((-total,x,group))
    answer = []
    for negscore,x,group in sorted(records)[:13]:
        a,b = o.paired(maps,check,group)
        answer.append((x, -negscore, (a,b)))
    return answer


def compare(proc, picked, target):
    lines = [str(len(picked))+' '+str(target)]
    for x,total,(a,b) in picked:
        lines.extend([o.pack(a),o.pack(b)])
    proc.stdin.write('\n'.join(lines)+'\n')
    proc.stdin.flush()
    row = list(map(int, proc.stdout.readline().split()))
    x,n,d,y,m,e,peak = row
    if x==y==1:
        assert n==m and d==e
        return 'reject',row
    if 2 in (x,y):
        return 'cap',row
    assert x==y==0
    return 'open',row


def toys(proc, rng):
    n = 5
    k0 = o.swaps()[0]
    totals = Counter()
    for init in ('frame','reserved'):
        k = k0._replace(init=init,evolve='square')
        d = bytes(range(n))
        rows = [bytes([0]+rng.sample(range(1,n), n-1)) for _ in range(n)]
        dest = list(map(o.scatter.inverse,rows))
        for word in it.product(range(n),repeat=3):
            wire = bytes([1, *word])
            if len(set(word[:2]))<2 or word[1]==word[2] or (init=='frame' and word[0]==1):
                continue
            groups = families([wire],[wire],k,n)
            maps = o.cumulative(wire, k, (d,rows))
            rev = o.forwarded(wire, k, (d,dest))
            options = candidates(maps,rev,groups)
            for z in range(n):
                subset = [item for item in options if item[0]!=z]
                slots = it.product(range(1,n),repeat=len(subset))
                lower = min(len({rev[j][s] for (x,_,_),s in zip(subset,choice)
                                 for j in groups[x]}) for choice in slots)
                assert compare(proc,subset,lower)[0]=='open'
                if lower:
                    assert compare(proc,subset,lower-1)[0]=='reject'
                totals['toy_deletions'] += 1
                for tail in it.permutations(j for j in range(n) if j!=z):
                    deck = bytes((z,)+tail)
                    r = t.physical(k,wire[:1],wire[1:],False,(deck,rows))[0]
                    if len(r)==len(word):
                        assert lower<=len(set(r))
                        totals['toy_legal_resets'] += 1
                    else:
                        totals['toy_illegal_resets'] += 1
    return totals


def plants(rng):
    for k in o.swaps():
        d, rows = t.materials(k.stop)
        deck = bytes(rng.sample(range(83),83))
        z = deck[0]
        sites = rng.sample(range(1,83),37)
        attached = [rows[d.index(g) if k.order=='deck' else g] for g in t.I]
        packet = []
        supplied = b''
        for i in range(9):
            frame = bytes([d[74+i],66,5][:k.start])
            ranks = bytes(sites+rng.choices(sites,k=72))
            wire = t.physical(k._replace(order='number'), frame, ranks, True,
                              (deck,attached))[0]
            packet.append(frame+wire)
            supplied += ranks
        # The transfer for each possible top is checked on the actual inputs.
        # Check the planted top here and all 82 held-out rank positions per group.
        groups = [[] for _ in t.I]
        names = b''.join(o.returns(w,83,k) for w in packet)
        for j,x in enumerate(names):
            groups[x].append(j)
        maps = sum([o.cumulative(w,k) for w in packet],[])
        rev = sum([o.forwarded(w,k) for w in packet],[])
        assert maps==rev and len(set(supplied))==37
        for j,x in enumerate(names):
            assert x==z or maps[j][deck.index(x)]==supplied[j]
        for x,_,(a,b) in candidates(maps,rev,groups):
            if x!=z:
                witness = sum(1<<r for r in {supplied[j] for j in groups[x]})
                assert witness in a and witness & sum(1<<r for r in sites)==witness
    return len(o.swaps())


def run(proc):
    start = time.monotonic()
    rng = random.Random(693)
    checks=toys(proc,rng)
    checks['width37_packets']=plants(rng)
    print(checks,flush=True)
    mid = time.monotonic()
    counts = Counter()
    packet, other, _ = t.packet()
    # Sources depend on frame and wire only, never on a shuffle.
    groups = {}
    rows = []
    for k in o.swaps():
        pair = k.start, k.init
        if pair not in groups:
            groups[pair] = families(packet,other,k)
        maps = sum([o.cumulative(w,k) for w in packet],[])
        rev = sum([o.forwarded(w,k) for w in other],[])
        assert maps==rev
        options = candidates(maps,rev,groups[pair])
        assert len(options)==13
        def test(z):
            picked = [item for item in options if item[0]!=z][:12]
            status,v = compare(proc,picked,37)
            counts[status] += 1
            rows.append([k.tag(),z,status,*v,' '.join(str(x) for x,_,_ in picked)])
            return status,v[2]
        status,d = test(-1)
        if status=='reject':
            deleted = {x for x,_,_ in options[:d]}
            certified = set(t.I)-deleted
            for z in sorted(deleted):
                if test(z)[0]=='reject':
                    certified.add(z)
        else:
            certified = set()
        counts['programs'] += 1
        counts['all_tops'] += len(certified)==83
        counts['covered_tops'] += len(certified)
        print(k.tag(),len(certified),d,round(time.monotonic()-mid,2),flush=True)
    with (t.OUT/'delete.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','deleted','status','union_status','attempts','depth',
                         'complement_status','attempts2','layers','peak','groups'])
        writer.writerows(rows)
    answer=dict(checks=checks,counts=counts,seconds=dict(checks=mid-start,eyes=time.monotonic()-mid))
    t.save('delete.json',answer)
    print(answer)


if __name__ == '__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        try:
            run(proc)
        finally:
            proc.stdin.close()
    assert proc.returncode==0
