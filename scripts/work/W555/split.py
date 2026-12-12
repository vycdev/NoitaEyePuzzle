"""Paired proposal arms. Read only the released filter inputs, never the reveal."""
import sys
from trial import (G,R,S,ROOT,read,write,pin,utc,environment,awake,execute,sc,old,w)
from ft1578_runtime import verify


def clip(packet,h):
    return dict(crib=sc.pattern([r[:h] for r in packet['crib']],26)[0],
                glyphs=[r[:h] for r in packet['glyphs']])


def run(h):
    environment(G/'tmp')
    end=awake()+3500
    base=old.WORK=G/str(h)
    out=old.RESULTS=R/str(h)
    out.mkdir()
    (out/'protocol.md').write_bytes((ROOT/'notes/work/WORK_W555.md').read_bytes())
    for item in read(R/'freeze.json')['files']:
        verify(item)
    write(out/'freeze.json',dict(utc=utc(),h=h,files=list(map(pin,[out/'protocol.md',S/'split.py',
                                                 R/'freeze.json',R/'filter_seal.json']))))
    tapes=[]
    packets={}
    for pair in sorted(read(R/'filter_seal.json')['tickets']):
        packet,_=read(G/'filter'/pair/'in.json')
        packets[pair]=packet
        tape=base/'tapes'/pair
        tape.mkdir(parents=True)
        write(tape/'packet.json',clip(packet,h)|dict(ticket=pair))
        tapes.append(tape)
    assert len(tapes)==12
    execute('tapes',tapes,end)
    boxes=[]
    for tape in tapes:
        box=base/'filter'/tape.name
        box.mkdir(parents=True)
        moves=[m for m in w.json_lines(tape/'events.jsonl') if m['kind']=='move']
        assert len(moves)==len({tuple(m['move']) for m in moves})<=8
        for m in moves:
            sc.audit.check_arcs(read(tape/'packet.json'),m)
        write(box/'in.json',[packets[tape.name],moves])
        boxes.append(box)
    execute('filter',boxes,end)
    print(utc(),'sealed',h,flush=True)


if __name__=='__main__':
    run(int(sys.argv[1]))
