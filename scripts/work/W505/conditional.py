"""Prefix feasibility with the visible part of one anonymous SAT witness fixed."""
from itertools import permutations, combinations, zip_longest
from random import Random
from time import process_time
from screen import audit, w, read, write, pin, verify, digest, utc, G, R, S, ROOT
from audit import shape_legal, apply_key


def prepare(packet,event):
    row=event['move']
    n=len(row)
    sites=event['witness_sites']
    bank={0}
    origins=[-1]*n
    boards=[]
    for head,body in zip(packet['crib'],packet['glyphs'],strict=True):
        board=list(range(n))
        for token,g in zip(head,body):
            s=sites[token]
            bank.add(s)
            assert origins[g] in (-1,board[s])
            origins[g]=board[s]
            board=board[1:]+board[:1]
            if s==0:
                board=[board[x] for x in row]
        boards.append(tuple(board.index(i) for i in range(n)))
    assert len(set(origins)-{-1})==sum(x>=0 for x in origins)
    return origins,boards,bank


def order(packet):
    length=len(packet['crib'][0])
    return [(i,g) for column in zip_longest(*(x[length:] for x in packet['glyphs']))
            for i,g in enumerate(column) if g is not None]


def search(packet,event):
    start=process_time()
    row=event['move']
    n=len(row)
    readers=len(event['witness_sites'])
    banned=row.index(n-1)
    push=[row.index((s-1)%n) for s in range(n)]
    rotate=[(s-1)%n for s in range(n)]
    origins,boards,initial=prepare(packet,event)
    stream=order(packet)
    opened=sum(map(len,packet['crib']))
    free=tuple(i for i in range(n) if i not in origins)
    best=0
    best_origins=origins[:]
    best_bank=initial
    nodes=0
    capped=False

    def visit(d,available,bank):
        nonlocal nodes,best,best_origins,best_bank,capped
        if d>best:
            best=d
            best_origins=origins[:]
            best_bank=bank
        if d==len(stream):
            return True
        i,g=stream[d]
        board=boards[i]
        fixed=origins[g]
        for x in available if fixed<0 else (fixed,):
            if nodes>=100000 or process_time()-start>=2.:
                capped=True
                return True
            nodes+=1
            s=board[x]
            extended=bank
            if s not in bank:
                if s==banned or len(bank)==readers or (s+1)%n in bank or (s-1)%n in bank:
                    continue
                extended=bank|{s}
                if audit.max_bank(n,extended,banned)<readers:
                    continue
            origins[g]=x
            step=rotate if s else push
            boards[i]=tuple(map(step.__getitem__,board))
            remaining=tuple(z for z in available if z!=x) if fixed<0 else available
            if visit(d+1,remaining,extended):
                return True
            boards[i]=board
            origins[g]=fixed
        return False

    visit(0,free,initial)
    return dict(depth=opened+best,capped=capped,nodes=nodes,cpu=process_time()-start,
                origins=best_origins,bank=sorted(best_bank))


def replay(packet,event,result):
    row=event['move']
    n=len(row)
    deck=[None]*n
    for glyph,origin in enumerate(result['origins']):
        if origin>=0:
            assert deck[origin] is None
            deck[origin]=glyph
    unused=iter(sorted(set(range(n))-set(deck)))
    deck=[next(unused) if x is None else x for x in deck]
    # Greedy completion is maximum on each remaining path, since 0 is occupied.
    bank=set(result['bank'])
    k=len(event['witness_sites'])
    for s in range(1,n):
        if len(bank)==k:
            break
        if s not in bank and row[s]!=n-1 and s-1 not in bank and (s+1)%n not in bank:
            bank.add(s)
    labels={k-1:0}
    for head in packet['crib']:
        for token in head:
            labels[token]=event['witness_sites'][token]
    spare=iter(sorted(bank-set(labels.values())))
    sites=[labels[t] if t in labels else next(spare) for t in range(k)]
    assert len(bank)==k and sites[-1]==0 and shape_legal(n,row,sites,range(n+1))
    extent=list(map(len,packet['crib']))
    for i,_ in order(packet)[:result['depth']-sum(extent)]:
        extent[i]+=1
    text=[]
    wire=[]
    for count,head,body in zip(extent,packet['crib'],packet['glyphs'],strict=True):
        target=body[:count]
        board=deck[:]
        tokens=[]
        for g in target:
            token=sites.index(board.index(g))
            tokens.append(token)
            board=board[1:]+board[:1]
            if token==k-1:
                board=[board[x] for x in row]
        assert tokens[:len(head)]==head
        text.append(tokens)
        wire.append(target)
    assert sum(map(len,text))==result['depth']
    assert apply_key(deck,row,sites,text)==wire
    return dict(deck=deck,sites=sites,lengths=extent)


def exhaustive(packet,event):
    row=event['move']
    k=len(event['witness_sites'])
    n=len(row)
    known={k-1:0}
    for head in packet['crib']:
        known.update({t:event['witness_sites'][t] for t in head})
    seen=set(sum(packet['crib'],[]))
    # Derive forced cards by inverse paths on an identity deck.
    paths=apply_key(list(range(n)),row,event['witness_sites'],packet['crib'])
    forced={s:g for path,body in zip(paths,packet['glyphs']) for s,g in zip(path,body)}
    unfilled=sorted(set(range(n))-set(forced.values()))
    reachable=0
    visits=0
    for fill in permutations(unfilled):
        it=iter(fill)
        deck=[forced[s] if s in forced else next(it) for s in range(n)]
        where=[]
        for body,head in zip(packet['glyphs'],packet['crib']):
            board=deck[:]
            sites=[]
            for g in body:
                s=board.index(g)
                sites.append(s)
                board=board[1:]+board[:1]
                if not s:
                    board=[board[x] for x in row]
            where.append(sites[len(head):])
        trail=[s for col in zip_longest(*where) for s in col if s is not None]
        for extra in combinations(sorted(set(range(n))-set(known.values())),k-len(known)):
            bank=sorted((set(known.values())|set(extra))-{0})+[0]
            if not shape_legal(n,row,bank,range(n+1)):
                continue
            visits+=1
            reached=next((d for d,s in enumerate(trail) if s not in bank),len(trail))
            reachable=max(reachable,reached)
    return sum(map(len,packet['crib']))+reachable,visits


def tiny():
    rng=Random(505)
    count=perms=full=0
    for n in (7,8,9):
        for i in range(32):
            while True:
                sites=rng.sample(range(1,n),2)+[0]
                row=rng.sample(range(n),n)
                if shape_legal(n,row,sites,range(n+1)):
                    break
            deck=rng.sample(range(n),n)
            plain=[[rng.randrange(3) for _ in range(6+b)] for b in range(2)]
            wire=apply_key(deck,row,sites,plain)
            if i%2:
                for body in wire:
                    body[3:]=rng.choices(range(n),k=len(body)-3)
            packet=dict(crib=[x[:3] for x in plain],glyphs=wire)
            event=dict(move=row,witness_sites=sites)
            result=search(packet,event)
            replay(packet,event,result)
            exact,trials=exhaustive(packet,event)
            assert exact==result['depth'] and not result['capped']
            count+=1
            perms+=trials
            full+=int(exact==13)
    return dict(cases=count,completions=perms,full=full)


def solve(root,out):
    evidence={}
    results={}
    for folder in sorted((root/'probe').iterdir()):
        packet=read(folder/'packet.json')
        moves=read(folder/'offers.json')[1]
        probe=read(folder/'summary.json')
        cases=[]
        witnesses=[]
        for m in moves:
            result=search(packet,m)
            witnesses.append(replay(packet,m,result))
            starter=audit.prefix_depth(packet['glyphs'],m['deck'],m['move'])
            penalty=next(s['result']['score'] for s in probe['steps'] if s['index']==m['index'])
            cases.append(dict(index=m['index'],starter=starter,penalty=penalty,
                              **{k:result[k] for k in ('depth','nodes','cpu','capped')}))
        evidence[folder.name]=witnesses
        ranks={k:[a['index'] for a in sorted(cases,key=lambda a:sign*a[k])]
               for k,sign in [('depth',-1),('starter',-1),('penalty',1)]}
        results[folder.name]=dict(cases=cases,ranks=ranks)
    write(root/'prefix_witnesses.json',evidence)
    write(out/'prefix.json',dict(utc=utc(),tickets=results,witnesses=pin(root/'prefix_witnesses.json')))


if __name__=='__main__':
    import sys
    if sys.argv[1]=='tiny':
        write(R/'prefix_tiny.json',tiny())
    elif sys.argv[1]=='primary':
        solve(G,R)
    elif sys.argv[1]=='switch':
        solve(G/'switch',R/'switch')
