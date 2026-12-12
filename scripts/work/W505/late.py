from pathlib import Path
import sys
import screen
from screen import G,R,S,b,w,old,utc,read,verify,write,ROOT,pin,awake,environment
from grade import hybrid,decode
from check import check_ticket,seals
from screen import audit,NS

D=G/'late'
O=R/'late'


def worker():
    environment(D/'tmp')
    stage,name,end=sys.argv[1:]
    box=Path(name)
    screen.G=D
    if stage=='first':
        packet=read(box/'packet.json')
        moves=read(box/'offers.json')[1]
        result=b.Hybrid(packet,box,float(end),178.).run(moves[:1])
        write(box/'summary.json',result)
    else:
        screen.solve(stage,box,float(end))


def run():
    old.HERE=S/'late_launch'
    old.WORK=D
    old.RESULTS=O
    O.mkdir(parents=True)
    (O/'protocol.md').write_bytes((ROOT/'notes/work/WORK_W505.md').read_bytes())
    write(O/'freeze.json',dict(utc=utc(),files=[pin(f) for f in (S/'late.py',S/'late_launch/worker.py',
               S/'screen.py',O/'protocol.md',R/'evaluation.json',R/'holdout/evaluation.json')]))
    end=awake()+1200
    selected=[]
    for src,out,i in [(G,R,'2'),(G/'holdout',R/'holdout','3')]:
        case=read(out/'evaluation.json')['rows'][i]
        selected.append((src,case['plant']['ticket']))
    hold=read(R/'holdout/evaluation.json')['rows']['3']
    tasks=dict(probe=[(G/'holdout',f.name) for f in sorted((G/'holdout/main').iterdir())],
               first=selected,main=[(G/'holdout',hold[r]['ticket']) for r in ('plant','euler')])
    for stage,tickets in tasks.items():
        boxes=[]
        for src,ticket in tickets:
            box=D/stage/ticket
            box.mkdir(parents=True)
            for name in ('packet.json','offers.json'):
                write(box/name,read(src/'main'/ticket/name))
            boxes.append(box)
        failures=old.execute(stage,boxes,end)
        old.seal(stage,boxes,failures)
        assert not failures


def grade():
    refs={s:pin(O/(s+'_seal.json')) for s in ('probe','main','first')}
    seals(dict(seals=refs))
    results={}
    for src,out in [(G,R),(G/'holdout',R/'holdout')]:
        answers=read(src/'reveal.json')['answers']
        for i,row in read(out/'evaluation.json')['rows'].items():
            if src==G and i!='2':
                continue
            tag=src.name+'-'+i
            results[tag]={}
            target=row['target']
            for role in ('plant','euler'):
                t=row[role]['ticket']
                packet=read(src/'main'/t/'packet.json')
                offers=read(src/'main'/t/'offers.json')
                m=offers[1]
                proposal=read(src/'tapes'/row['pair']/'proposal.json')
                if src!=G:
                    answer=answers[t]|dict(endpoint=i=='3')
                    results[tag][role]=check_ticket(D,t,packet,m,answer,proposal,target,NS)
                if role=='plant' and target and target>1:
                    folder=D/'first'/t
                    assert read(folder/'packet.json')==packet and read(folder/'offers.json')==offers
                    result=read(folder/'summary.json')
                    assert result['cpu_s']<=180. and all(s['cpu_left']<=178 for s in result['steps'])
                    proof=hybrid(packet,m[:1],result)
                    if result['selected']:
                        a=result['selected']
                        assert decode(a['key'],packet['glyphs'])==a['plaintext']
                    results[tag]['first']=dict(proof=proof,grade=audit.grade_selected(result,packet,answers[t],proposal))
    write(O/'grades.json',dict(utc=utc(),seals=refs,results=results))


if __name__=='__main__':
    run()
    grade()
