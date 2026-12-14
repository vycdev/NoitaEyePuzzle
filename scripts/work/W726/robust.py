"""Follow-up 19. Cover omissions under arbitrary heads with no literal runs."""
from collections import Counter
import csv
from itertools import combinations_with_replacement
import random
import time
from inputs726 import eye, atlas, DROP, dump, OUT, w
from trim import union
from universal import tokens,backwards,other_rows,dense,exact,equations
from omissions import choices,propose
from verify_cover import inputs,check
from verify_bounds import machine,slots,passages


def main():
    start = time.monotonic()
    stop = start+480
    rng = random.Random(726)
    m = eye()
    at = atlas()
    pairs = sorted(union(at))
    classes = w.classes(pairs)
    ids = tokens(m)
    rev = backwards(m)
    board,tail,raw,_ = inputs()
    orig = slots(board)
    assert ids==rev==orig and set(pairs)==raw
    points = sorted({x for p in raw for x in p})
    stats = Counter()
    table = []
    solved = {}
    frequency = Counter(other_rows(pairs,4))

    def test(name,edges,how):
        rows = tuple(sorted(other_rows(edges,4)))
        if rows in solved:
            stats['aliases'] += 1
            return solved[rows]
        if time.monotonic()>stop:
            return False
        for rotate in (False,True):
            why = exact(list(equations(rows,ids,'T',rotate,True)))
            assert why==dense(edges,4,rev,'T',rotate,True)
            if why=='-':
                stats['M_unresolved'] += 1
                return False
        cert = None
        deadline = min(stop,time.monotonic()+30)
        for sub in choices(m,rows,frequency,rng):
            stats['proposals'] += 1
            try:
                cert = propose(m,edges,sub,4,deadline)
            except TimeoutError:
                stats['timed_out'] += 1
                break
            if cert:
                break
        if not cert:
            stats['SD_unresolved'] += 1
            return False
        # Verify on the original raw panel coordinates of the reduced premise.
        n,lifts,proofs = check(cert,board,tail,edges)
        for rot in (0,1):
            machine(tail,orig,edges,4,rot)
        table.append((name,how,len(edges),len(rows),n,lifts,proofs))
        solved[rows] = True
        if len(table)%50==0:
            print(len(table),stats,round(time.monotonic()-start,1),flush=True)
        return True

    t = passages()
    covered_drops = set()
    for drop in DROP:
        reduced = set().union(*(t[k] for k in range(1,19) if k not in drop))
        if test('rows',sorted(reduced),','.join(map(str,drop))):
            covered_drops.add(drop)
    print('drops',len(covered_drops),stats,round(time.monotonic()-start,1),flush=True)
    by = [[e for e in points if e[0]==i] for i in range(9)]
    chunks = [row[i:i+18] for row in by for i in range(0,len(row),18)]
    covered = set()

    def visit(a,b):
        if time.monotonic()>stop:
            return
        excluded = set(a+b)
        edges = []
        for g in classes:
            left = [e for e in g if e not in excluded]
            edges.extend(zip(left,left[1:]))
        how = ','.join(str(points.index(e)) for e in sorted(excluded))
        if test('sites',edges,how):
            # Each proper subset of the released union is covered as well.
            covered.update(combinations_with_replacement(sorted(excluded),2))
            return
        if len(a)==len(b)==1:
            return
        if len(a)<len(b):
            a,b = b,a
        h = len(a)//2
        if a==b:
            visit(a[:h],a[:h])
            visit(a[:h],a[h:])
            visit(a[h:],a[h:])
        else:
            visit(a[:h],b)
            visit(a[h:],b)

    for a,b in combinations_with_replacement(chunks,2):
        visit(a,b)
    universe = set(combinations_with_replacement(points,2))
    assert covered<=universe
    # Independently recompute coverage from the compressed rows and chunk IDs.
    separate = set()
    for kind,how,*_ in table:
        if kind=='sites':
            released = [points[int(i)] for i in how.split(',')]
            separate.update(combinations_with_replacement(released,2))
    # This direct count deliberately omits aliases. verify_support.py
    # recovers their coverage from the stored systems.
    assert separate<=covered
    with (OUT/'robust.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('kind dropped pairs rows liftsUsed cases separators'.split())
        wr.writerows(table)
    dump('robust.json',dict(stats=stats,verified=len(table),chunks=len(chunks),
          covered_drops=len(covered_drops),missing_drops=sorted(set(DROP)-covered_drops),
          direct_single=sum(a==b for a,b in separate),direct_double=sum(a!=b for a,b in separate),
          outside_direct_chunks=len(universe-separate),including_aliases=len(covered),
          seconds=round(time.monotonic()-start,3)))


if __name__=='__main__':
    main()
