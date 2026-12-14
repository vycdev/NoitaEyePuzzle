"""One ticket from stdin. No access to evaluator state."""
import json
import math
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W372'))
from model import LENGTHS, PALETTES, packet_shape, dumps
from selector import tables_for

HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ABC = (HEAD + ''.join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:82]
PENALTY = math.log(1e-9)
LIMIT = 180


A = range(1,9)
PAIRS = [(a,b) for a in A for b in range(1,9)]


def mix(row, pair, carry=(0,0)):
    a,b = pair
    u,v = carry
    out = []
    for x,y in zip(row[::2], row[1::2]):
        u = (x+u+a*(y+v))%82
        v = (y+v+b*u)%82
        out.extend((u,v))
    if len(row)%2:
        out.append((row[-1]+u+a*v)%82)
    return out


def restore(row, pair, carry=(0,0)):
    a,b = pair
    u,v = carry
    out = []
    for r,s in zip(row[::2], row[1::2]):
        w = (s-b*r)%82
        out.extend(((r-a*w-u)%82,(w-v)%82))
        u,v = r,s
    if len(row)%2:
        out.append((row[-1]-u-a*v)%82)
    return out


def emit(text, key):
    a,b,h = key
    assert (a,b) in PAIRS and h in range(29)
    packet = []
    for body in text:
        assert body[0]==h and 0<=min(body)<=max(body)<82
        row = [66]
        for t,z in enumerate(mix(body[1:],(a,b)),1):
            r = (z+17*t)%82
            row.append(r+(r>=row[-1]))
        packet.append(row)
    return packet


def ranks(wire):
    return [[(y-(y>x)-17*t)%82 for t,(x,y) in enumerate(zip(b,b[1:]),1)]
            for b in wire]


def term(q, size, table):
    values, absent = table
    if max(q) >= size:
        return PENALTY
    return values.get(q, values.get(q[:3], absent))


def decide(rows, tables):
    low = math.inf
    best = -math.inf
    winners = []
    by_text = {}
    runner = -math.inf
    for pair in PAIRS:
        tails = [restore(row,pair) for row in rows]
        low = min(low,sum(x>=29 for b in tails for x in b))
        fixed = {lang: [term(q,size,tables[lang]) for b in tails
                        for q in zip(b,b[1:],b[2:],b[3:])]
                 for lang,size in PALETTES.items()}
        local = -math.inf
        for h in range(29):
            scores = {}
            for lang,size in PALETTES.items():
                opening = [term((h,*b[:3]),size,tables[lang]) for b in tails]
                assert len(fixed[lang])+len(opening) == 1000
                scores[lang] = math.fsum(fixed[lang]+opening)/1000
            language = max(scores, key=scores.get)
            score = scores[language]
            local = max(local,score)
            if score > best:
                runner = best if not winners or tuple(winners[0][:2])!=pair else runner
                best = score
                winners = []
                by_text = {}
            if score == best:
                key = [*pair,h]
                winners.append(key)
                by_text.setdefault((h,*(bytes(b) for b in tails)),
                                   dict(key=key,language=language,scores=scores,
                                        text=[[h]+b for b in tails]))
        if tuple(winners[0][:2])!=pair:
            runner = max(runner,local)
    return dict(minimum=low, shortlisted=1856, searched=1856,
                best=best,runner_pair=runner,winners=winners,distinct=len(by_text),
                offer=next(iter(by_text.values())) if len(by_text)==1 else None)


def expire(*_):
    raise TimeoutError


def solve(wire, tables):
    start = time.process_time()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, LIMIT)
    try:
        packet_shape(wire)
        rows = ranks(wire)
        result = decide(rows, tables)
    except TimeoutError:
        result = dict(cap=True,offer=None)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result['cpu'] = time.process_time()-start
    return result


if __name__ == '__main__':
    data = json.load(sys.stdin)
    sys.stdout.buffer.write(dumps(solve(data['wire'], tables_for(data['counts']))))
