"""Fresh W505 controller. Only the parent draws cases or holds answers."""
from pathlib import Path
from random import Random
from itertools import pairwise
from unittest.mock import patch
import subprocess, sys
import bench as b
from bench import old, w, audit, packets, read, write, pin, verify, seed, digest, ROOT, awake, environment, Sheets
S = Path(__file__).resolve().parent
G = ROOT/'generated/work_W505'
R = ROOT/'results/work/W505'
NS = 'W505/20261212/rank-v1'
b.S = S
w.WORK = old.WORK = b.G = G
w.RESULTS = old.RESULTS = b.R = R
w.__file__ = str(S/'screen.py')


def utc():
    return subprocess.check_output(['date','-u','+%FT%TZ'],text=True).strip()


old.utc = utc
pattern = b.pattern

# Admission adapted from W466, adding its public reservations.


def admission(frame, end):
    prev = ROOT/'results/work/W431'
    reservations = read(prev/'reservations.json')
    used = sum(reservations['prior'].values(), []) + reservations['fresh']
    used += read(prev/'conversion_inputs.json')['fresh_windows']
    used += read(ROOT/'results/work/W466/inputs.json')['fresh']
    runos = packets.runos()
    book = dict(runos)
    factory = Sheets(frame, [digest(list(book[r][a:b])) for r,a,b in used])
    assert len(factory.known_fragments) == len(used) == 378
    answers, pins, fresh = {}, {}, []
    def check():
        if awake() >= end:
            raise TimeoutError
    for i,(lo,hi) in enumerate(old.STRATA,1):
        group = runos[lo:hi]
        label = f'{NS}/cohort/{i}'
        occupied = old.occupied_offsets(group, used)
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
    assert len(factory.known_fragments)==len(used+fresh)==434
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(sorted(used+fresh)))
    write(R/'inputs.json',dict(tickets=pins,fresh=fresh))
    return answers


def solve(action, box, end):
    packet = read(box/'packet.json')
    _, moves = read(box/'offers.json')
    if action == 'probe':
        result = w.ShortFirst(packet,box,end,20.).run(moves,2.,False)
        order = [m['index'] for m in moves]
        Random(seed(NS+'/random/'+packet['ticket'])).shuffle(order)
        result['random'] = order
        assert len(result['native']) == len(moves)
    else:
        rank = read(G/'probe'/box.name/'summary.json')['ranked']
        finalist = [m for m in moves if m['index'] in rank[:1]]
        result = b.Hybrid(packet,box,end,178.).run(finalist)
        assert result['cpu_s'] <= 180.
    write(box/'summary.json',result)


def main():
    end = awake()+5000
    frame = read(packets.FRAME)['geometry']['frame']
    build = read(R/'native_build.json')
    for row in build['compiled'].values():
        assert verify(row)['sha256']==row['frozen_sha256']
    for row,prior in zip(build['models'],read(old.OLD/'native_build.json')['models'],strict=True):
        assert verify(row)['sha256']==prior['sha256']
    protocol = R/'protocol.md'
    protocol.write_bytes((ROOT/'notes/work/WORK_W505.md').read_bytes())
    files = [S/n for n in ('build.py','launch/worker.py','screen.py')]
    files += [ROOT/'scripts/work/W466'/n for n in ('bench.py','grade.py')]
    files += [ROOT/p['path'] for p in read(ROOT/'results/work/W431/freeze.json')['scripts']]
    files += [ROOT/'results/work'/n for n in ('W431/reservations.json','W431/conversion_inputs.json','W466/inputs.json')]
    write(R/'freeze.json',dict(utc=utc(),namespace=NS,protocol=pin(protocol),files=list(map(pin,files)),
          frame=digest(frame),book=pin(packets.BOOK),build=pin(R/'native_build.json'),python=sys.version))
    write(R/'toys.json',old.check_toys())
    answers = admission(frame,end)
    print(utc(),'admitted',flush=True)
    tapes = sorted((G/'tapes').iterdir())
    seals = {'tapes':b.execute('tapes',tapes,end)}
    for stage in ['probe','main']:
        boxes = []
        for ticket in sorted(answers):
            folder = G/stage/ticket
            folder.mkdir(parents=True,exist_ok=True)
            packet = read(G/'main'/ticket/'packet.json')
            if stage=='probe':
                write(folder/'packet.json',packet)
            tape = G/'tapes'/packet['ticket']
            events = w.json_lines(tape/'events.jsonl')
            moves = [r for r in events if r['kind']=='move']
            assert len(moves)==len({tuple(m['move']) for m in moves})<=8
            for m in moves:
                audit.check_arcs(packet,m)
            write(folder/'offers.json',[events[0] if events else None,moves])
            boxes.append(folder)
        seals[stage] = b.execute(stage,boxes,end)
    write(G/'reveal.json',dict(utc=utc(),answers=answers,seals=seals))
    print(utc(),'sealed and revealed',flush=True)


def entry():
    environment(G/'tmp')
    if len(sys.argv)==1:
        return main()
    action,path,limit=sys.argv[1:]
    box,end=Path(path),float(limit)
    if action=='proposal':
        with patch.object(w.schedule,'LIMIT',8):
            w.schedule.proposal_process(box,end,178.)
    elif action=='tapes':
        _,moves,result=w.tape(box,end)
        if result['status']=='COVERED_16':
            assert len(moves)==8
            result['status']='COVERED_8'
            write(box/'proposal.json',result)
        assert result['total_cpu_s']<=180 and result['status'] in ('CPU_CAP','COVERED_8','EXHAUSTED')
    else:
        solve(action,box,end)


if __name__=='__main__':
    entry()
