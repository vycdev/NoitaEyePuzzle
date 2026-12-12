"""Controlled last offer on the second widest observed tape."""
from bench import G,R,S,ROOT,read,write,verify,pin,utc,datetime,awake,environment,execute,gauged_move,audit
from time import sleep
import os

def main():
    environment(G/'tmp')
    start=datetime.fromisoformat('2026-12-11T22:39:43Z')
    end=awake()+9900-(datetime.fromisoformat(utc())-start).total_seconds()
    (R/'follow.md').write_text('### Follow-up A'+(ROOT/'notes/work/WORK_W466.md').read_text().split('### Follow-up A')[1])
    write(R/'follow_freeze.json',dict(utc=utc(),protocol=pin(R/'follow.md'),script=pin(S/'follow.py'),
                                      primary=pin(R/'freeze.json'),grader=pin(S/'grade.py')))
    while not (G/'reveal.json').exists():
        assert awake()<end-1100
        sleep(5)
    reveal=read(G/'reveal.json')
    for stage,ref in reveal['seals'].items():
        audit.validate_seal({stage+'_seal':ref},stage)
    answers=reveal['answers']
    folders=[]
    for ticket,answer in sorted(answers.items()):
        root=G/'main'/ticket
        build,moves=read(root/'offers.json')
        if len(moves)!=8:
            continue
        key=next(a['key'] for a in answers.values() if a['pair']==answer['pair'] and a['role']=='plant')
        real=next((m for m in moves if m['move']==gauged_move(key)),None)
        if not real:
            continue
        box=G/'last'/ticket
        box.mkdir(parents=True)
        os.link(root/'packet.json',box/'packet.json')
        order=[m for m in moves if m!=real]+[real]
        for m in order:
            audit.check_arcs(read(box/'packet.json'),m)
        write(box/'offers.json',[build,order])
        folders.append(box)
    assert len(folders) in (0,2)
    write(R/'last_inputs.json',dict(utc=utc(),offers=[pin(f/'offers.json') for f in folders]))
    execute('last',folders,end)
    print(utc(),'last sealed',flush=True)

if __name__=='__main__':
    main()
