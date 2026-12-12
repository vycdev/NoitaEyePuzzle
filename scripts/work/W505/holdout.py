"""Fresh natural tapes for the conditional full feasibility test."""
from screen import (S,G as primary,R as prior,old,b,w,ROOT,pin,read,verify,write,utc,
                    awake,environment,packets,Sheets,digest,seed,Random,patch,pattern,pairwise,audit)
from deferred import run_ticket
import screen
import sys
from pathlib import Path

NS='W505/20261212/holdout-v1'
G=primary/'holdout'
R=prior/'holdout'
old.WORK=G
old.RESULTS=R
old.HERE=S/'hold_launch'


def admission(frame, end):
    used=read(prior/'inputs.json')['fresh']+read(prior/'switch/inputs.json').get('fresh',[])
    used+=read(prior/'switch/bases.json')['fresh']
    runos = packets.runos()
    book = dict(runos)
    factory = Sheets(frame, [digest(list(book[r][a:b])) for r,a,b in used])
    assert len(factory.known_fragments) == len(used) == 112
    answers, pins, fresh = {}, {}, []
    def check():
        if awake() >= end:
            raise TimeoutError
    for i,(lo,hi) in enumerate(old.STRATA*2,1):
        group = runos[lo:hi]
        label = f'{NS}/cohort/{i}'
        occupied = old.occupied_offsets(group, used+fresh)
        for block in range(16):
            suffix = f'/block/{block}' if block else ''
            try:
                plain, source = packets.draw_source(factory,group,occupied,label+'/plant'+suffix,True,end)
                break
            except RuntimeError as err:
                if not str(err).endswith('exhausted the fixed source admission menu'):
                    raise
        else:
            raise RuntimeError(f'source admission exhausted {i}')
        fresh.extend(source['windows'])
        width = Random(seed(label+'/width')).randint(8,16)
        for attempt in range(1,129):
            with patch('cd2089_run.check',check):
                key, raw, draws = packets.draw_cipher(plain,NS,f'{label}/key/{attempt}',width,align_glyph=False)
            wire,key,first = packets.rename_wire(raw,key)
            if packets.frame_ok(wire):
                break
        else:
            raise RuntimeError('key admission')
        assert old.prefix_lengths(wire)==factory.forks and old.replay(key,plain,wire)==old.LENGTHS
        twin, counts = packets.euler_sheet(wire,label)
        crib = pattern([row[:30] for row in plain],26)[0]
        pair = f'{seed(label+"/ticket"):064x}'[:16]
        box = G/'tapes'/pair
        box.mkdir(parents=True)
        for role,body in [('plant',wire),('euler',twin)]:
            ticket = f'{seed(label+"/ticket/"+role):064x}'[:16]
            path = G/'main'/ticket/'packet.json'
            path.parent.mkdir(parents=True)
            write(path,dict(ticket=pair,glyphs=body,crib=crib))
            if role=='plant':
                write(box/'packet.json',dict(ticket=pair,glyphs=[r[:30] for r in body],crib=crib))
            answer = dict(role=role,group=i,pair=pair,width=width,block=block,source=source,
                          attempt=attempt,draws=draws,first=first,euler_counts=counts)
            if role=='plant':
                answer.update(key=key,plain=plain)
            answers[ticket]=answer
            pins[ticket]=dict(packet=pin(path),commitment=digest(answer))
    assert len(factory.known_fragments)==len(used+fresh)==224
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(sorted(used+fresh)))
    write(R/'inputs.json',dict(tickets=pins,fresh=fresh))
    return answers


def execute(action,folders,end):
    failures=old.execute(action,folders,end)
    ref=pin(old.seal(action,folders,failures))
    assert not failures,failures
    return ref


def main():
    R.mkdir(parents=True)
    end=awake()+2100
    write(R/'freeze.json',dict(utc=utc(),namespace=NS,files=[pin(f) for f in (
        S/'holdout.py',S/'hold_launch/worker.py',S/'conditional.py',S/'deferred.py',
        S/'screen.py',prior/'deferred_protocol.md',prior/'freeze.json',prior/'inputs.json',prior/'switch/bases.json')]))
    answers=admission(read(packets.FRAME)['geometry']['frame'],end)
    print(utc(),'admitted',flush=True)
    seals={'tapes':execute('tapes',sorted((G/'tapes').iterdir()),end)}
    folders=sorted((G/'main').iterdir())
    for folder in folders:
        packet=read(folder/'packet.json')
        events=w.json_lines(G/'tapes'/packet['ticket']/'events.jsonl')
        moves=[m for m in events if m['kind']=='move']
        for m in moves:
            audit.check_arcs(packet,m)
        write(folder/'offers.json',[events[0] if events else None,moves])
    seals['main']=execute('main',folders,end)
    write(G/'reveal.json',dict(utc=utc(),answers=answers,seals=seals))
    print(utc(),'sealed and revealed',flush=True)


def entry():
    environment(G/'tmp')
    if len(sys.argv)==1:
        return main()
    if sys.argv[1]=='tapes':
        return screen.entry()
    folder=Path(sys.argv[2])
    write(folder/'results.json',run_ticket(folder))


if __name__=='__main__':
    entry()
