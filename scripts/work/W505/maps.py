"""Enumerate visible maps for a fixed move by transport on the opening graph."""
from collections import defaultdict
from itertools import permutations
from time import process_time
from random import Random
import signal
from conditional import exhaustive
from deferred import decide
from audit import apply_key,shape_legal
from screen import G,R,S,read,write,pin,utc,audit,verify,ROOT


def components(packet,event):
    row=event['move']
    n=len(row)
    k=len(event['witness_sites'])
    graph=defaultdict(list)
    graph[k-1]=[]
    for head,body in zip(packet['crib'],packet['glyphs'],strict=True):
        board=list(range(n))
        for t,g in zip(head,body):
            graph[t].append((k+g,board))
            graph[k+g].append((t,[board.index(i) for i in range(n)]))
            board=board[1:]+board[:1]
            if t==k-1:
                board=[board[x] for x in row]
    unseen=set(t for t in graph if t<k)
    while unseen:
        root=k-1 if k-1 in unseen else min(unseen)
        order=[root]
        visited={root}
        for t in order:
            for other,_ in graph[t]:
                if other not in visited:
                    visited.add(other)
                    order.append(other)
        unseen-=visited
        options=[]
        first=event['witness_sites'][root]
        for s in ([0] if root==k-1 else [first]+[p for p in range(n) if p!=first]):
            values={root:s}
            consistent=True
            for t in order:
                for other,perm in graph[t]:
                    y=perm[values[t]]
                    if values.setdefault(other,y)!=y:
                        consistent=False
                        break
                if not consistent:
                    break
            if not consistent:
                continue
            labels={t:values[t] for t in order if t<k}
            origins={values[t] for t in order if t>=k}
            sites=set(labels.values())
            if (len(sites)!=len(labels) or len(origins)+len(labels)!=len(order) or
                any((p+1)%n in sites or row[p]==n-1 for p in sites)):
                continue
            options.append((labels,sites,origins))
        yield options


def maps(packet,event):
    row=event['move']
    n=len(row)
    k=len(event['witness_sites'])
    banned=row.index(n-1)
    groups=sorted(components(packet,event),key=len)

    def visit(i,names,bank,used):
        if i==len(groups):
            sites=event['witness_sites'][:]
            for t,s in names.items():
                sites[t]=s
            # Unseen entries are irrelevant. Give them a legal canonical completion.
            fill=[]
            occupied=set(bank)
            for s in range(1,n):
                if s!=banned and s not in occupied and s-1 not in occupied and (s+1)%n not in occupied:
                    occupied.add(s)
                    fill.append(s)
            for t in range(k):
                if t not in names:
                    sites[t]=fill.pop(0)
            assert shape_legal(n,row,sites,range(n+1))
            yield sites
            return
        for labels,sites,origins in groups[i]:
            if used & origins or bank & sites or any((p-1)%n in bank or (p+1)%n in bank for p in sites):
                continue
            extended=bank|sites
            if 0 in extended and audit.max_bank(n,extended,banned)<k:
                continue
            yield from visit(i+1,names|labels,extended,used|origins)

    yield from visit(0,{},set(),set())


class Expired(Exception):
    pass


def expire(*args):
    raise Expired


def test(packet,event):
    start=process_time()
    count=unknown=0
    status='UNSAT'
    witness=None
    prior=signal.signal(signal.SIGPROF,expire)
    signal.setitimer(signal.ITIMER_PROF,2.)
    try:
        for sites in maps(packet,event):
            if process_time()-start>=2.:
                raise Expired
            count+=1
            r=decide(packet,event|dict(witness_sites=sites))
            if process_time()-start>=2.:
                raise Expired
            if r['status']=='SAT':
                witness=r['witness']
                status='SAT'
                break
            if r['status']=='UNKNOWN':
                unknown+=1
                status='UNKNOWN'
        if process_time()-start>=2.:
            raise Expired
    except Expired:
        status='UNKNOWN'
        witness=None
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
        signal.signal(signal.SIGPROF,prior)
    return dict(status=status,witness=witness,maps=count,unknown=unknown,cpu=process_time()-start)


def tiny():
    rng=Random(50513)
    checked=total=full=0
    for i in range(120):
        n=7+i%2
        while True:
            sites=rng.sample(range(1,n),2)+[0]
            row=rng.sample(range(n),n)
            if shape_legal(n,row,sites,range(n+1)):
                break
        plain=[[rng.randrange(3) for _ in range(7)] for _ in range(2)]
        wire=apply_key(rng.sample(range(n),n),row,sites,plain)
        if i%4==1:
            wire[0][4:]=rng.choices(range(n),k=3)
        if i%4==3:
            wire[1][1]=rng.randrange(n)
        packet=dict(crib=[x[:3] for x in plain],glyphs=wire)
        event=dict(move=row,witness_sites=sites)
        visible=sorted(set(sum(packet['crib'],[]))|{2})
        expected=set()
        found=False
        for x,y in permutations(range(1,n),2):
            loc=[x,y,0]
            if not shape_legal(n,row,loc,range(n+1)):
                continue
            paths=apply_key(list(range(n)),row,loc,packet['crib'])
            pairs={(s,g) for path,body in zip(paths,wire) for s,g in zip(path,body)}
            if len({s for s,g in pairs})!=len(pairs) or len({g for s,g in pairs})!=len(pairs):
                continue
            key=tuple(loc[t] for t in visible)
            if key not in expected:
                exact,trials=exhaustive(packet,event|dict(witness_sites=loc))
                found|=exact==14
                total+=trials
                expected.add(key)
        actual=[tuple(loc[t] for t in visible) for loc in maps(packet,event)]
        assert set(actual)==expected and len(actual)==len(expected)
        assert test(packet,event)['status']==('SAT' if found else 'UNSAT')
        full+=int(found)
        checked+=len(actual)
    return dict(cases=120,maps=checked,completions=total,full=full)


def solve(root,out,stage):
    cases={}
    for folder in sorted((root/stage).iterdir()):
        packet=read(folder/'packet.json')
        moves=read(folder/'offers.json')[1]
        cases[folder.name]=[test(packet,m) for m in moves]
    write(root/'map_results.json',cases)
    write(out/'map_seal.json',dict(utc=utc(),results=pin(root/'map_results.json')))


if __name__=='__main__':
    write(R/'maps_tiny.json',tiny())
    solve(G,R,'probe')
    solve(G/'holdout',R/'holdout','main')
