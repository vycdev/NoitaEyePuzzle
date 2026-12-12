"""Generator switch: use clipped proposals to build matched legal full packets."""
from itertools import combinations, pairwise
from random import Random
from unittest.mock import patch
import screen as p
from screen import G,R,ROOT,S,old,w,b,audit,packets,read,write,pin,verify,digest,seed,utc,awake,environment,Sheets
from audit import shape_legal,inverse_origins

D=G/'switch'
O=R/'switch'
NS='W505/20261212/switch-v1'


def configure():
    # Keep W505's shared native binaries, change only packet, launch and seal paths.
    p.NS=NS
    p.G=old.WORK=D
    old.RESULTS=O
    b.S=S/'switch_launch'
    old.HERE=b.S


def execute(stage,boxes,end):
    failures=old.execute(stage,boxes,end)
    ref=pin(old.seal(stage,boxes,failures))
    assert not failures,failures
    return ref


def untouched(plain,key):
    space=key['sites'][26]
    row=b.gauged_move(key)
    sites=[(s-space)%83 for s in key['sites']]
    free={i for i in range(82) if row[i]==i}
    for text in plain:
        for i in range(30):
            slot=sites[text[i]]
            for earlier in reversed(text[:i]):
                if earlier==26:
                    free.discard(slot)
                    slot=row[slot]
                slot=(slot+1)%83
    return sorted(free)


def check_six(key,plain,wire,free):
    space=key['sites'][26]
    row=b.gauged_move(key)
    sites=[(s-space)%83 for s in key['sites']]
    deck=key['physical'][space:]+key['physical'][:space]
    for i,j in combinations(free[:4],2):
        move=row[:]
        move[i],move[j]=move[j],move[i]
        assert shape_legal(83,move,sites,[12])
        assert w.schedule.forward_wire(deck,move,sites,[x[:30] for x in plain])==[x[:30] for x in wire]


def base_cases(end):
    used=read(R/'inputs.json')['fresh']
    runos=packets.runos()
    book=dict(runos)
    factory=Sheets(read(packets.FRAME)['geometry']['frame'],[digest(list(book[r][a:b])) for r,a,b in used])
    fresh=[]
    bases={}
    def check():
        if awake()>=end:
            raise TimeoutError
    for i,(lo,hi) in enumerate(old.STRATA,1):
        group=runos[lo:hi]
        label=f'{NS}/cohort/{i}'
        occupied=old.occupied_offsets(group,used+fresh)
        for block in range(16):
            suffix=f'/block/{block}' if block else ''
            try:
                plain,source=packets.draw_source(factory,group,occupied,label+'/plant'+suffix,True,end)
                break
            except RuntimeError as err:
                if not str(err).endswith('exhausted the fixed source admission menu'):
                    raise
        else:
            raise RuntimeError('source menu')
        fresh.extend(source['windows'])
        pair=f'{seed(label+"/ticket"):064x}'[:16]
        for attempt in range(1,1025):
            with patch('cd2089_run.check',check):
                key,raw,_=packets.draw_cipher(plain,NS,f'{label}/key/{attempt}',10,align_glyph=False)
            wire,key,_=packets.rename_wire(raw,key)
            free=untouched(plain,key)
            if len(free)>=4 and packets.frame_ok(wire):
                break
        else:
            bases[pair]=dict(group=i,rejected=True,source=source)
            continue
        check_six(key,plain,wire,free)
        box=D/'tapes'/pair
        box.mkdir(parents=True)
        crib=p.pattern([x[:30] for x in plain],26)[0]
        write(box/'packet.json',dict(ticket=pair,glyphs=[x[:30] for x in wire],crib=crib))
        bases[pair]=dict(group=i,key=key,plain=plain,attempt=attempt,free=free,source=source,block=block)
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(sorted(used+fresh)))
    assert len(factory.known_fragments)==len(used+fresh)==112
    write(O/'bases.json',dict(fresh=fresh,commitments={k:digest(x) for k,x in bases.items()}))
    return bases


def complete(pair,plain,event,packet):
    # Rebuild forced origins from the anonymous openings, completely independently
    # of the solver's seeded fill. Pair-wide shuffles hold the nuisance draws fixed.
    crib,names=p.pattern([x[:30] for x in plain],26)
    assert crib==packet['crib']
    free_names=sorted(set(range(27))-set(names.values()))
    Random(seed(NS+'/names/'+pair)).shuffle(free_names)
    names.update(zip(sorted(set(range(27))-set(names)),free_names,strict=True))
    row=event['move']
    sites=[event['witness_sites'][names[i]] for i in range(27)]
    assert shape_legal(83,row,sites,w.WIDTHS)
    deck=[None]*83
    for body,wire in zip(plain,packet['glyphs'],strict=True):
        for slot,glyph in zip(inverse_origins(83,body[:30],sites,row),wire,strict=True):
            assert deck[slot] in (None,glyph)
            deck[slot]=glyph
    remaining=sorted(set(range(83))-set(deck))
    Random(seed(NS+'/unused/'+pair)).shuffle(remaining)
    it=iter(remaining)
    deck=[next(it) if v is None else v for v in deck]
    assert sorted(deck)==list(range(83))
    key=dict(advance=1,physical=deck,row=row,sites=sites)
    wire=w.schedule.forward_wire(deck,row,sites,plain)
    assert [x[:30] for x in wire]==packet['glyphs']
    return key,wire,len(remaining)


def variants(bases):
    tickets,answers,excluded={},{},{}
    for pair,base in bases.items():
        if base.get('rejected'):
            continue
        tape=D/'tapes'/pair
        packet=read(tape/'packet.json')
        events=w.json_lines(tape/'events.jsonl')
        moves=[m for m in events if m['kind']=='move']
        excluded[pair]=[]
        if len(moves)<2:
            continue
        for m in moves:
            audit.check_arcs(packet,m)
            key,wire,unused=complete(pair,base['plain'],m,packet)
            index=m['index']
            if not packets.frame_ok(wire):
                excluded[pair].append(index)
                continue
            label=f'{NS}/{pair}/variant/{index}'
            twin,_=packets.euler_sheet(wire,label)
            endpoint=index in (1,len(moves))
            for role,body in [('plant',wire),('euler',twin)]:
                ticket=f'{seed(label+"/"+role):064x}'[:16]
                info=dict(group=base['group'],pair=pair,width=m['width'],block=base['block'],
                          source=base['source'],role=role,index=index,endpoint=endpoint,unused=unused)
                if role=='plant':
                    info.update(key=key,plain=base['plain'])
                answers[ticket]=info
                for stage in (['main','probe'] if endpoint else ['probe']):
                    folder=D/stage/ticket
                    folder.mkdir(parents=True)
                    write(folder/'packet.json',packet|dict(glyphs=body))
                    write(folder/'offers.json',[events[0],moves])
                tickets[ticket]=dict(packet=pin(folder/'packet.json'),commitment=digest(info))
    write(O/'inputs.json',dict(tickets=tickets,excluded=excluded))
    return answers


def main():
    configure()
    environment(D/'tmp')
    O.mkdir(parents=True)
    end=awake()+4300
    protocol=O/'protocol.md'
    protocol.write_bytes((ROOT/'notes/work/WORK_W505.md').read_bytes())
    for ref in read(R/'freeze.json')['files']:
        verify(ref)
    write(O/'freeze.json',dict(utc=utc(),namespace=NS,files=[pin(f) for f in
        (S/'switch.py',S/'switch_launch/worker.py',R/'freeze.json',R/'inputs.json',protocol)]))
    bases=base_cases(end)
    seals={}
    for stage in ['tapes','probe','main']:
        boxes=sorted((D/stage).iterdir()) if (D/stage).exists() else []
        print(utc(),stage,len(boxes),flush=True)
        seals[stage]=execute(stage,boxes,end)
        if stage=='tapes':
            answers=variants(bases)
    write(D/'reveal.json',dict(utc=utc(),answers=answers,bases=bases,seals=seals))
    print(utc(),'switch sealed and revealed',flush=True)


if __name__=='__main__':
    main()
