"""Fresh W537 controller. Only the parent draws cases or holds answers."""
from pathlib import Path
from random import Random
from itertools import pairwise
from unittest.mock import patch
import subprocess, sys
import bench as b
from bench import old, w, audit, packets, read, write, pin, verify, seed, digest, ROOT, awake, environment, Sheets
S = Path(__file__).resolve().parent
G = ROOT/'generated/work_W537'
R = ROOT/'results/work/W537'
NS = 'W537/20261212/rank-v1'
b.S = S
w.WORK = old.WORK = b.G = G
w.RESULTS = old.RESULTS = b.R = R
w.__file__ = str(S/'screen.py')


def utc():
    return subprocess.check_output(['date','-u','+%FT%TZ'],text=True).strip()


old.utc = utc
pattern = b.pattern

def prior_windows():
    return sum((read(ROOT/'results/work/W505'/f)['fresh'] for f in
                ('inputs.json','switch/bases.json','holdout/inputs.json')), [])

def clipped(plain,wire,pair):
    return dict(ticket=pair,glyphs=[r[:24] for r in wire],
                crib=pattern([row[:24] for row in plain],26)[0])


def draw_source(factory, runes, occupied, label, wanted, end):
    body = list(b''.join(fragment for _, fragment in runes))
    endpoints = []
    for rune, fragment in runes:
        start = endpoints[-1][2] if endpoints else 0
        endpoints.append((rune, start, start + len(fragment)))
    width = factory.width
    blocked = {i for x in occupied for i in range(x-width+1,x+width)}
    allowed = [i for _,a,z in endpoints for i in range(a,min(z-width+1,len(body)-width)) if i not in blocked]
    # The P recipe draws starts via rng.randrange(len(corpus)-m) and
    # resolves sibling-label collisions via rng.choice, never randrange.
    class LegalRandom(Random):
        def randrange(self, bound):
            assert bound == len(body)-width
            return self.choice(allowed)
    import types
    recipe = factory.tree_source
    draw = types.FunctionType(recipe.__code__,recipe.__globals__ | dict(random=types.SimpleNamespace(Random=LegalRandom)))
    for attempt in range(16384):
        if awake() >= end:
            raise TimeoutError('Source admission ended at the task deadline')
        rows, offsets = draw(body, seed(f'{label}/source/{attempt}'), 'P')
        first = rows[0][0]
        if first == 26 or (first == ord('t') - ord('a')) != wanted:
            continue
        # Previous studies may overlap one another. Only new collisions matter.
        ordered = sorted(offsets)
        if any(abs(x-y)<width for x in offsets for y in occupied):
            continue
        if any(b - a < width for a, b in pairwise(ordered)):
            continue
        windows = [[rune, offset - start, offset - start + width]
                   for offset in offsets for rune, start, end_pos in endpoints
                   if start <= offset and offset + width <= end_pos]
        if len(windows) != len(offsets):
            continue
        fragments = {digest(list(body[o:o + width])) for o in offsets}
        if len(fragments) != len(offsets) or not fragments.isdisjoint(factory.known_fragments):
            continue
        factory.known_fragments.update(fragments)
        occupied.extend(offsets)
        rows = list(map(list, rows))
        for (i, t), (j, s) in factory.copies:
            rows[i][t] = rows[j][s]
        assert old.prefix_lengths(rows) == factory.forks
        assert all(row[0] == first for row in rows)
        return rows, dict(windows=windows, source_attempt=attempt + 1, start=chr(first + ord('a')))
    raise RuntimeError(f'{label}: exhausted the fixed source admission menu')


def admission(frame, end):
    prev = ROOT/'results/work/W431'
    reservations = read(prev/'reservations.json')
    used = sum(reservations['prior'].values(), []) + reservations['fresh']
    used += read(prev/'conversion_inputs.json')['fresh_windows']
    used += read(ROOT/'results/work/W466/inputs.json')['fresh']
    used += prior_windows()
    runos = packets.runos()
    book = dict(runos)
    factory = Sheets(frame, [digest(list(book[r][a:b])) for r,a,b in used])
    assert len(factory.known_fragments) == len(set(digest(list(book[r][a:b])) for r,a,b in used))
    answers, pins, fresh, hidden = {}, {}, [], {}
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
                plain, source = draw_source(factory,group,occupied,label+'/plant'+suffix,True,end)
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
            hidden[ticket]=dict(ticket=pair,glyphs=body,crib=crib)
            if role=='plant':
                write(box/'packet.json',clipped(plain,body,pair))
            answer = dict(role=role,group=i,pair=pair,width=width,block=block,source=source,
                          attempt=attempt,draws=draws,first=first,euler_counts=counts)
            if role=='plant':
                answer.update(key=key,plain=plain)
            answers[ticket]=answer
            pins[ticket]=dict(packet_digest=digest(hidden[ticket]),commitment=digest(answer))
    assert len(used)==602 and len(fresh)==56
    assert all(r!=s or b<=c or d<=a for r,a,b in fresh for s,c,d in used)
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(sorted(fresh)))
    write(R/'inputs.json',dict(tickets=pins,fresh=fresh))
    return answers,hidden


def solve(action, box, end):
    packet = read(box/'packet.json')
    _, moves = read(box/'offers.json')
    if action == 'probe':
        assert all(len(row)==24 for row in packet['glyphs']+packet['crib'])
        with patch.object(w,'WORK',G/'probe_root'), patch.object(w.baseline,'LENGTHS',[24]*9):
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
    (G/'probe_root').mkdir(exist_ok=True)
    if not (G/'probe_root/build').exists():
        (G/'probe_root/build').symlink_to('../short')
    protocol = R/'protocol.md'
    protocol.write_bytes((ROOT/'notes/work/WORK_W537.md').read_bytes())
    files = [S/n for n in ('build.py','launch/worker.py','screen.py')]
    files += [S/'probe_build.py',R/'short_build.json',G/'short/br2061-v1']
    files += [ROOT/'results/work/W505'/f for f in ('inputs.json','switch/bases.json','holdout/inputs.json')]
    files += [ROOT/'scripts/work/W466'/n for n in ('bench.py','grade.py')]
    files += [ROOT/p['path'] for p in read(ROOT/'results/work/W431/freeze.json')['scripts']]
    files += [ROOT/'results/work'/n for n in ('W431/reservations.json','W431/conversion_inputs.json','W466/inputs.json')]
    write(R/'freeze.json',dict(utc=utc(),namespace=NS,protocol=pin(protocol),files=list(map(pin,files)),
          frame=digest(frame),book=pin(packets.BOOK),build=pin(R/'native_build.json'),python=sys.version))
    write(R/'toys.json',old.check_toys())
    answers,hidden = admission(frame,end)
    print(utc(),'admitted',flush=True)
    tapes = sorted((G/'tapes').iterdir())
    seals = {'tapes':b.execute('tapes',tapes,end)}
    for stage in ['probe','main']:
        boxes = []
        for ticket in sorted(answers):
            folder = G/stage/ticket
            folder.mkdir(parents=True,exist_ok=True)
            tape = G/'tapes'/answers[ticket]['pair']
            packet = read(tape/'packet.json')
            write(folder/'packet.json',packet if stage=='probe' else hidden[ticket])
            events = w.json_lines(tape/'events.jsonl')
            moves = [r for r in events if r['kind']=='move']
            assert len(moves)==len({tuple(m['move']) for m in moves})<=8
            for m in moves:
                audit.check_arcs(packet,m)
            if stage=='main':
                win=read(G/'probe'/ticket/'summary.json')['ranked'][:1]
                moves=[m for m in moves if m['index'] in win]
            write(folder/'offers.json',[events[0] if events else None,moves])
            boxes.append(folder)
        seals[stage] = b.execute(stage,boxes,end)
    inputs=read(R/'inputs.json')
    for t,row in inputs['tickets'].items():
        row['packet']=pin(G/'main'/t/'packet.json')
    write(R/'released.json',inputs)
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
