"""W555 procedural split. Only controller handles keys before decision seal."""
import inspect
import sys
from pathlib import Path
from unittest.mock import patch
import screen as sc
from screen import ROOT, old, w, read, write, pin, digest, packets, awake, utc, environment

S=Path(__file__).resolve().parent
G=ROOT/'generated/work_W555'
R=ROOT/'results/work/W555'
NS='W555/20261212/all-v1'
sc.NS=NS
old.WORK=w.WORK=sc.G=G
old.RESULTS=w.RESULTS=sc.R=R
w.__file__=str(S/'trial.py')
old.STRATA*=3
prior=sc.prior_windows
sc.prior_windows=lambda: prior()+sum((read(ROOT/'results/work/W537'/f)['fresh']
                                     for f in ('inputs.json','repeat/inputs.json')),[])
# As in W537 repeat, block all earlier new starts too.
source=inspect.getsource(sc.admission).replace('occupied_offsets(group, used)',
    'occupied_offsets(group, used+fresh)').replace('==602','==826').replace('==56','==168')
exec(source,sc.__dict__)


def execute(stage,boxes,end):
    with patch.object(old,'HERE',S/'launch'):
        errors=old.execute(stage,boxes,end)
        seal=old.seal(stage,boxes,errors)
        assert not errors,errors
        return pin(seal)


def main():
    end=awake()+5000
    frame=read(packets.FRAME)['geometry']['frame']
    (R/'protocol.md').write_bytes((ROOT/'notes/work/WORK_W555.md').read_bytes())
    files=[R/'protocol.md',S/'trial.py',S/'launch/worker.py',S/'decide.py',packets.BOOK]
    files+=[ROOT/'scripts/work'/p for p in ['W537/screen.py','W537/held.py','W505/maps.py',
            'W431/worker.py','W431/experiment.py','W412/schedule.py','W393/packets.py']]
    write(R/'freeze.json',dict(utc=utc(),namespace=NS,files=list(map(pin,files)),frame=digest(frame),
                               sampler=digest(source),python=sys.version))
    answers,hidden=sc.admission(frame,end)
    print(utc(),'admitted',flush=True)
    tapes=sorted((G/'tapes').iterdir())
    assert len(tapes)==12
    seals={'tapes':execute('tapes',tapes,end)}
    boxes=[]
    for tape in tapes:
        a,b=[p for p in hidden.values() if p['ticket']==tape.name]
        assert a['crib']==b['crib'] and all(x[:30]==y[:30] for x,y in zip(a['glyphs'],b['glyphs']))
        packet=dict(crib=a['crib'],glyphs=[x[:30] for x in a['glyphs']])
        box=G/'filter'/tape.name
        box.mkdir(parents=True)
        moves=[m for m in w.json_lines(tape/'events.jsonl') if m['kind']=='move']
        assert len(moves)==len({tuple(m['move']) for m in moves})<=8
        for m in moves:
            sc.audit.check_arcs(read(tape/'packet.json'),m)
        write(box/'in.json',[packet,moves])
        boxes.append(box)
    seals['filter']=execute('filter',boxes,end)
    write(G/'reveal.json',dict(utc=utc(),answers=answers,hidden=hidden,seals=seals))
    print(utc(),'sealed and revealed',flush=True)


def entry():
    environment(G/'tmp')
    if len(sys.argv)==1:
        main()
    elif sys.argv[1]=='filter':
        from decide import filter_box
        filter_box(Path(sys.argv[2]))
    else:
        sc.entry()


if __name__=='__main__':
    entry()
