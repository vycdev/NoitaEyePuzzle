"""W572 procedural split. Only controller handles keys before decision seal."""
import inspect
import sys
from pathlib import Path
from unittest.mock import patch
import screen as sc
from screen import ROOT, old, w, read, write, pin, digest, packets, awake, utc, environment

S=Path(__file__).resolve().parent
G=ROOT/'generated/work_W572'
R=ROOT/'results/work/W572'
NS='W572/20261212/all-v1'
sc.NS=NS
old.WORK=w.WORK=sc.G=G
old.RESULTS=w.RESULTS=sc.R=R
w.__file__=str(S/'trial.py')
old.STRATA*=3
prior=sc.prior_windows
sc.prior_windows=lambda: prior()+sum((read(ROOT/'results/work/W537'/f)['fresh']
                                     for f in ('inputs.json','repeat/inputs.json')),[])+read(ROOT/"results/work/W555/inputs.json")["fresh"]
# As in W537 repeat, block all earlier new starts too.
source=inspect.getsource(sc.admission).replace('occupied_offsets(group, used)',
    'occupied_offsets(group, used+fresh)').replace('==602','==994').replace('==56','==168')
exec(source,sc.__dict__)


def execute(stage,boxes,end):
    with patch.object(old,'HERE',S/'launch'):
        errors=old.execute(stage,boxes,end)
        seal=old.seal(stage,boxes,errors)
        assert not errors,errors
        return pin(seal)


exec(source.replace('row[:30]','row[:36]'),sc.__dict__)
def clip(plain,wire,pair):
    return dict(ticket=pair,glyphs=[r[:30] for r in wire],
                crib=sc.pattern([row[:30] for row in plain],26)[0])
sc.clipped=clip

def entry():
    environment(G/'tmp')
    if len(sys.argv)>1:
        return sc.entry()
    assert not (G/'tapes').exists()
    end=awake()+4200
    answers,hidden=sc.admission(read(packets.FRAME)['geometry']['frame'],end)
    tapes=sorted((G/'tapes').iterdir())
    execute('tapes',tapes,end)
    boxes=[]
    for tape in tapes:
        arms={answers[t]['role']:dict(crib=p['crib'],glyphs=[r[:36] for r in p['glyphs']])
              for t,p in hidden.items() if p['ticket']==tape.name}
        moves=[m for m in w.json_lines(tape/'events.jsonl') if m['kind']=='move']
        box=G/'filter'/tape.name
        box.mkdir(parents=True)
        write(box/'in.json',[arms,moves])
        boxes.append(box)
    from checks import decide
    for box in boxes:
        decide(box)
    old.seal('filter',boxes,{})
    write(G/'reveal.json',dict(utc=utc(),answers=answers,hidden=hidden,
        seals=[read(R/f'{stage}_seal.json')['utc'] for stage in ['tapes','filter']]))

if __name__=='__main__':
    entry()
