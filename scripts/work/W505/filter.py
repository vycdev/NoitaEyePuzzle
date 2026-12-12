"""Necessary per-body prefix filter before deferred full feasibility."""
from time import process_time
from collections import Counter
import signal
import maps
from screen import G,R,S,read,verify,write,pin,utc
from deferred import decide
from evaluate import replay
from unittest.mock import patch


def compile_filter(packet,event):
    row=event['move']
    n=len(row)
    k=len(event['witness_sites'])
    banned=row.index(n-1)
    records=[]
    suffix=[]
    seen=set()
    for head,body in zip(packet['crib'],packet['glyphs'],strict=True):
        board=list(range(n))
        for t,g in zip(head,body):
            if g not in seen:
                records.append((t,g,board))
                seen.add(g)
            board=board[1:]+board[:1]
            if t==k-1:
                board=[board[x] for x in row]
        suffix.append((body[len(head):len(head)+40],tuple(board.index(i) for i in range(n))))
    push=[row.index(s) for s in range(n)]
    neighbors=[(1<<((s-1)%n))|(1<<((s+1)%n)) for s in range(n)]
    tokens=set(sum(packet['crib'],[]))|{k-1}

    def possible(sites):
        origins=[-1]*n
        assigned=[False]*n
        for t,g,board in records:
            x=board[sites[t]]
            origins[g]=x
            assigned[x]=True
        required=sum(1<<sites[t] for t in tokens)

        def path(body,at,pos,shift,bank):
            nonlocal steps
            while at<len(body):
                steps+=1
                if steps>256:
                    return True
                x=origins[body[at]]
                at+=1
                if x<0:
                    if not assigned[pos.index(shift)]:
                        if path(body,at,pos,(shift+1)%n,bank):
                            return True
                        s=0
                    else:
                        s=1
                else:
                    s=(pos[x]-shift)%n
                    if s==banned or neighbors[s]&bank:
                        return False
                    bank|=1<<s
                    if bank.bit_count()>k:
                        return False
                shift=(shift+1)%n
                if s==0:
                    pos=tuple(push[(p-shift)%n] for p in pos)
                    shift=0
            return True

        for body,pos in suffix:
            steps=0
            if not path(body,0,pos,0,required):
                return False
        return True
    return possible


original=maps.maps


def filtered(packet,event,stats):
    possible=compile_filter(packet,event)
    for sites in original(packet,event):
        stats['seen']+=1
        if possible(sites):
            stats['kept']+=1
            yield sites


def tiny():
    # Keep the original enumerator visible to the tiny map oracle. Intercept
    # only the feasibility call, so the exact full-key result must agree.
    test=maps.test
    stats=Counter()
    def trial(packet,event):
        with patch.object(maps,'maps',lambda p,e:filtered(p,e,stats)):
            return test(packet,event)
    with patch.object(maps,'test',trial),patch.object(maps,'R',G):
        maps.tiny()
    write(R/'filter_tiny.json',dict(stats=stats,oracle=read(G/'maps_tiny.json')))


def reference(packet,event):
    start=process_time()
    count=0
    status='UNSAT'
    witness=None
    for sites in original(packet,event):
        if process_time()-start>=60:
            status='UNKNOWN'
            break
        count+=1
        r=decide(packet,event|dict(witness_sites=sites))
        if r['status']=='SAT':
            status='SAT'
            witness=r['witness']
            break
        if r['status']=='UNKNOWN':
            status='UNKNOWN'
    cpu=process_time()-start
    if cpu>60:
        status='UNKNOWN'
    return dict(cpu=cpu,status=status,maps=count,witness=witness)


def main():
    write(R/'filter_freeze.json',dict(utc=utc(),files=[pin(f) for f in (
        S/'filter.py',S/'maps.py',S/'deferred.py',R/'filter_protocol.md')]))
    tiny()
    for root,out,stage in [(G,R,'probe'),(G/'holdout',R/'holdout','main')]:
        cases={}
        for folder in sorted((root/stage).iterdir()):
            packet=read(folder/'packet.json')
            moves=read(folder/'offers.json')[1]
            cases[folder.name]=[]
            for m in moves:
                stats=Counter()
                with patch.object(maps,'maps',lambda p,e:filtered(p,e,stats)):
                    result=maps.test(packet,m)
                cases[folder.name].append(result|dict(stats=stats))
        write(root/'filter_results.json',cases)
        write(out/'filter_seal.json',dict(utc=utc(),results=pin(root/'filter_results.json')))
    primary=read(R/'evaluation.json')['rows']['4']
    for role in ['plant','euler']:
        folder=G/'probe'/primary[role]['ticket']
        packet=read(folder/'packet.json')
        moves=read(folder/'offers.json')[1]
        write(G/f'reference_{role}.json',[reference(packet,m) for m in moves])
    for root,out,stage in [(G,R,'probe'),(G/'holdout',R/'holdout','main')]:
        records=read(out/'evaluation.json')['rows']
        cases=read(ROOT/verify(read(out/'filter_seal.json')['results'])['path'])
        counts=Counter()
        for i,row in records.items():
            for role in ('plant','euler'):
                ticket=row[role]['ticket']
                folder=root/stage/ticket
                packet=read(folder/'packet.json')
                moves=read(folder/'offers.json')[1]
                tested=cases[ticket]
                for m,r,d in zip(moves,tested,row[role]['D'],strict=True):
                    counts[role+'_'+r['status']]+=1
                    counts['cpu']+=r['cpu']
                    counts.update(r['stats'])
                    if d['status']!='UNKNOWN' and r['status']!='UNKNOWN':
                        assert d['status']==r['status']
                    if r['status']=='SAT':
                        replay(packet,m,r['witness'])
                row[role]['E']=[{a:x for a,x in r.items() if a!='witness'} for r in tested]
                if root==G and i=='4':
                    ref=read(G/f'reference_{role}.json')
                    for m,t,r in zip(moves,tested,ref,strict=True):
                        if r['status']=='SAT':
                            replay(packet,m,r['witness'])
                        assert t['status']==r['status'] or 'UNKNOWN' in {t['status'],r['status']}
                    row[role]['reference']=[{a:x for a,x in r.items() if a!='witness'} for r in ref]
                sat=[m['index'] for m,r in zip(moves,tested) if r['status']=='SAT']
                row[role]['pass_E']=sat==([row['target']] if role=='plant' and row['target'] else []) and all(
                    r['status']!='UNKNOWN' for r in tested)
        print(out.name,counts,flush=True)
        write(out/'filter.json',dict(utc=utc(),rows=records,counts=counts))


if __name__=='__main__':
    from screen import ROOT
    main()
