"""W466 harness. Import the original two arms and share proposal once per pair."""
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from random import Random
from time import process_time
from unittest.mock import patch
import os, sys, subprocess
import experiment as old
import worker as w
import packets, verify as audit
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from pl1988_model import Sheets, seed
from run import utc, gauged_move
from sz1996_practice import digest
from jl1966_cases import pattern

G = ROOT/'generated/work_W466'
R = ROOT/'results/work/W466'
S = Path(__file__).resolve().parent
NS = 'W466/20261211/hybrid-v1'
ARMS = (*w.MODES, 'hybrid')
w.WORK = old.WORK = G
w.RESULTS = old.RESULTS = R
# W431 tape() launches worker.py by its own absolute path. Its proposal action
# initializes tmp under W431, so route that subprocess here instead.
w.__file__ = str(S/'bench.py')


class Hybrid(w.ShortFirst):
    def run(self, moves):
        judged = []
        selected = None
        with patch.object(w.baseline, 'BUILD', G/'build'):
            for move in moves:
                if self.left() <= 7.15 or awake() >= self.end:
                    break
                short = self.repair('short', move, move['deck'], 7., 'starter')
                if short is None:
                    continue
                judged.append((move, short))
                if short['depth'] == 1027 and self.left() > 3.:
                    selected = self.name('name-short', move, short, 'short')
                    if selected is not None:
                        break
            ranking = sorted(judged, key=lambda x: -x[1]['depth'])
            finalists = ranking[:w.chain.TOP]
            for i, (move, short) in enumerate(finalists):
                left = self.left()
                if selected is not None or left <= 64. or awake() >= self.end:
                    break
                cap = (left-63.) / (len(finalists)-i)
                repaired = self.repair('long', move, short['deck'], cap, 'short')
                if repaired is not None and repaired['depth'] == 1027 and self.left() > 3.:
                    selected = self.name('name-long', move, repaired, 'long')
        host = process_time()-self.started
        native = sum(row['cpu_s'] for row in self.native)
        return dict(steps=self.steps, native=self.native, selected=selected,
                    ranked=[m['index'] for m,_ in ranking], finalists=[m['index'] for m,_ in finalists],
                    host_cpu_s=host, native_cpu_s=native, cpu_s=host+native)


def admission(frame, end):
    prev = ROOT/'results/work/W431'
    reservations = read(prev/'reservations.json')
    used = sum(reservations['prior'].values(), []) + reservations['fresh']
    used += read(prev/'conversion_inputs.json')['fresh_windows']
    runos = packets.runos()
    book = dict(runos)
    factory = Sheets(frame, [digest(list(book[r][a:b])) for r,a,b in used])
    assert len(factory.known_fragments) == len(used) == 322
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
    assert len(factory.known_fragments)==len(used+fresh)==378
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(sorted(used+fresh)))
    write(R/'inputs.json',dict(tickets=pins,fresh=fresh))
    return answers


def solve(folder,end):
    packet=read(folder/'packet.json')
    build,moves=read(folder/'offers.json')
    shift=int(folder.name,16)%3
    for arm in ARMS[shift:]+ARMS[:shift]:
        box=folder/arm
        box.mkdir()
        if arm=='first_offer':
            result=w.first_offer(packet,box,end,build,moves)
        elif arm=='short_first':
            result=w.ShortFirst(packet,box,end,328.).run(moves,7.,True)
        else:
            result=Hybrid(packet,box,end,328.).run(moves)
        write(box/'summary.json',result)
        print(utc(),arm,result['cpu_s'],flush=True)


def execute(action,folders,end):
    # Reuse W431's two-worker supervisor, changing only the entry point.
    old.HERE=S/'launch'
    failures=old.execute(action,folders,end)
    seal=old.seal(action,folders,failures)
    assert not failures,failures
    return pin(seal)


def main():
    start='2026-12-11T22:39:43Z'
    end=awake()+9900-(datetime.fromisoformat(utc())-datetime.fromisoformat(start)).total_seconds()
    assert w.chain.JUDGE_CPU==7 and w.chain.TOP==3
    frame=read(packets.FRAME)['geometry']['frame']
    build=read(R/'native_build.json')
    for row in build['compiled'].values():
        assert verify(row)['sha256']==row['frozen_sha256']
    for row,prior in zip(build['models'],read(old.OLD/'native_build.json')['models'],strict=True):
        assert verify(row)['sha256']==prior['sha256']
    protocol=R/'protocol.md'
    protocol.write_bytes((ROOT/'notes/work/WORK_W466.md').read_bytes())
    files=[S/n for n in ('build.py','launch/worker.py','bench.py')]
    files += [ROOT/'scripts/work/W431'/n for n in ('worker.py','experiment.py','verify.py')]
    files += [ROOT/p['path'] for p in read(ROOT/'results/work/W431/freeze.json')['scripts'] if 'W431/' not in p['path']]
    files += [ROOT/'results/work/W431'/n for n in ('reservations.json','conversion_inputs.json')]
    write(R/'freeze.json',dict(utc=utc(),namespace=NS,protocol=pin(protocol),files=list(map(pin,files)),
          frame=digest(frame),book=pin(packets.BOOK),build=pin(R/'native_build.json'),python=sys.version))
    write(R/'toys.json',old.check_toys())
    answers=admission(frame,end)
    print(utc(),'admitted',flush=True)
    tapes=sorted((G/'tapes').iterdir())
    seals={'tapes':execute('tapes',tapes,end)}
    delayed=[]
    primary=[]
    for ticket,answer in sorted(answers.items()):
        folder=G/'main'/ticket
        packet=read(folder/'packet.json')
        tape=G/'tapes'/answer['pair']
        events=w.json_lines(tape/'events.jsonl')
        moves=[r for r in events if r['kind']=='move']
        for m in moves:
            audit.check_arcs(packet,m)
        write(folder/'offers.json',[events[0],moves])
        primary.append(folder)
        key=next(a['key'] for a in answers.values() if a['pair']==answer['pair'] and a['role']=='plant')
        real=next((m for m in moves if m['move']==gauged_move(key)),None)
        if len(moves)>=10 and real is not None:
            box=G/'delay'/ticket
            box.mkdir(parents=True)
            os.link(folder/'packet.json',box/'packet.json')
            write(box/'offers.json',[events[0],[m for m in moves if m!=real][:9]+[real]])
            delayed.append(box)
    write(R/'offers.json',{str(b.relative_to(G)):pin(b/'offers.json') for b in primary+delayed})
    for action,boxes in [('main',primary),('delay',delayed)]:
        seals[action]=execute(action,boxes,end)
    write(G/'reveal.json',dict(utc=utc(),answers=answers,seals=seals))
    print(utc(),'sealed and revealed',flush=True)


def entry():
    environment(G/'tmp')
    if len(sys.argv)==1:
        return main()
    action,path,limit=sys.argv[1:]
    box,end=Path(path),float(limit)
    if action=='proposal':
        with patch.object(w.schedule,'LIMIT',16):
            w.schedule.proposal_process(box,end,178.)
    elif action=='tapes':
        w.tape(box,end)
    else:
        solve(box,end)


if __name__=='__main__':
    entry()
