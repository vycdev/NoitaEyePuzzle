"""Generate and validate finite conflict families, independently of SAT."""
import json
import math
import subprocess
import sys
from collections import defaultdict
from time import perf_counter as clock
from circle import positions, crt, eyes, names, out, partitions, sizes
from erase import conflicts, as_clause
from homophones import optimize


def invoke(t,d,k,clauses,verify=False):
    global audit, nodes
    tick = clock()
    remaining = 900-audit if verify else 1200-(tick-start-audit)
    if remaining<=0:
        raise TimeoutError
    parts = [int(verify),len(t),d,k,remaining,len(clauses),*t]
    for c in clauses:
        parts.extend([len(c),*c])
    proc.stdin.write(' '.join(map(str,parts))+'\n')
    proc.stdin.flush()
    it = iter(map(int,proc.stdout.readline().split()))
    result = next(it)
    nodes[int(verify)] += next(it)
    drop = [next(it) for _ in range(next(it))]
    for _ in range(next(it)):
        clauses.append([next(it) for _ in range(next(it))])
    assert next(it,None) is None
    if verify:
        audit += clock()-tick
    if result<0:
        raise TimeoutError
    return drop if result else None


def legal(t,d,sites):
    if links:
        # Only signs incident to a retained link can be part of a collision.
        # All other sign types have two unconstrained endpoints.
        n = len(t)
        keep = set(sites)
        indices = sorted(keep | {(i+d)%n for i in keep})
        idx = {i:j for j,i in enumerate(indices)}
        routes = [idx[(i+d)%n] if i in keep else n+i for i in indices]
        return positions([([t[i] for i in indices],routes)])[1]

    # Color explicit positions including the second endpoint of every retained sign.
    first,colors = {},{}
    for i in sites:
        j = first.setdefault(t[i],i)
        for k in (0,d):
            a,b = (i+k)%len(t),(j+k)%len(t)
            ca = colors.setdefault(a,{a})
            cb = colors.setdefault(b,{b})
            if ca is not cb:
                ca.update(cb)
                for x in cb:
                    colors[x] = ca
    return len(first)==len({(min(colors[i]),min(colors[(i+d)%len(t)])) for i in first.values()})


def certify(t,d,k,clauses,drop):
    global audit
    tick = clock()
    if drop is not None:
        assert len(drop)==k and legal(t,d,set(range(len(t)))-set(drop))
    offset = verified.get((d,len(t)),0) if links and len(t)>5 else 0
    assert all(not legal(t,d,c) for c in clauses[offset:])
    if links and len(t)>5:
        verified[d,len(t)] = len(clauses)
    audit += clock()-tick
    if k:
        assert invoke(t,d,k-1,clauses,True) is None


def small():
    total = 0
    for n in range(2,6):
        patterns = list(partitions(n))
        for t in patterns:
            for d in range(1,n):
                clauses = []
                for k in range(n):
                    drop = invoke(t,d,k,clauses)
                    if drop is not None:
                        break
                certify(t,d,k,clauses,drop)
                exact = min(mask.bit_count() for mask in range(1<<n)
                            if legal(t,d,[i for i in range(n) if not mask>>i&1]))
                assert k==exact
                total += 1
    return total


def main():
    report = dict(tiny=small(),panels={})
    print(report,flush=True)
    tapes = eyes()
    pending,proofs = {},{}
    tables = [{} for _ in tapes]
    for i,t in enumerate(tapes):
        n = len(t)
        h = math.lcm(*(math.gcd(n,m) for m in sizes if m!=n))
        groups = defaultdict(list)
        for d in range(1,n//2+1):
            if math.gcd(n,d)==1:
                groups[min(d%h,-d%h)].append(d)
                proofs[i,d] = [[v-1 for v in as_clause(mask)] for mask in conflicts(t,d,set(),links)]
        for key,ds in groups.items():
            pending[i,key] = sorted(ds,key=lambda r:len(proofs[i,r]))
        report['panels'][names[i]] = {}
    for k in range(max(sizes)):
        for (i,key),ds in list(pending.items()):
            t = tapes[i]
            n = len(t)
            for d in ds:
                drop = invoke(t,d,k,proofs[i,d])
                if drop is not None:
                    break
            if drop is not None:
                for r in ds:
                    certify(t,r,k,proofs[i,r],drop if r==d else None)
                tables[i][d] = tables[i][n-d] = (k,)
                report['panels'][names[i]][key] = dict(d=d,cost=k,erase=drop,
                                         verified={r:len(proofs[i,r]) for r in ds})
                del pending[i,key]
                print(k,names[i],key,d,nodes,clock()-start,audit,flush=True)
        lower = [row.copy() for row in tables]
        for (i,key),ds in pending.items():
            for d in ds:
                certify(tapes[i],d,k+1,proofs[i,d],None)
            lower[i][ds[0]] = lower[i][sizes[i]-ds[0]] = (k+1,)
        report['open_groups'] = [[names[i],key,ds] for (i,key),ds in pending.items()]
        report['joint_lower'] = optimize(lower,0)
        report['nodes'] = nodes
        report['completed_budget'] = k
        if all(tables) and next(crt([(n,list(tab)) for n,tab in zip(sizes,tables)]),None) is not None:
            report['joint_upper'] = optimize(tables,0)
        (out/('breaks.json' if links else 'branch.json')).write_text(json.dumps(report)+'\n')
        print('checked budget',k,report['joint_lower'],nodes,clock()-start,audit,flush=True)
        if report['joint_lower']['bound']==report.get('joint_upper',{}).get('bound'):
            return


if __name__=='__main__':
    if sys.argv[1:] not in ([],['links']):
        raise SystemExit('use branch.py [links]')
    links = sys.argv[1:]==['links']
    assert len(set(sizes))==len(sizes)  # cache keys include panel length
    verified = {}
    start = clock()
    audit = 0
    nodes = [0,0]
    with subprocess.Popen(['generated/work_W598/branch']+sys.argv[1:],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True) as proc:
        main()
