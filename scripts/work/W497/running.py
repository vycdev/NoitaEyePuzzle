"""One ticket from stdin. No access to evaluator state."""
import json
import math
import signal
import sys
import time
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W372'))
from model import LENGTHS, PALETTES, packet_shape, dumps
from selector import tables_for

HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ABC = (HEAD + ''.join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:82]
PENALTY = math.log(1e-9)
LIMIT = 180


def clock(u, v):
    z = [u, v]
    while len(z) < max(LENGTHS)-1:
        z.append((z[-2]+z[-1]) % 82)
    return z


def emit(text, key):
    u, v, h = key
    assert 0 <= h < 29 and 0 <= u < 82 and 0 <= v < 82
    z = clock(u, v)
    packet = []
    for body in text:
        assert body[0] == h and max(body) < 82 and min(body) >= 0
        wire = [66]
        for x, term in zip(body[1:], z):
            r = (x+term) % 82
            wire.append(r + (r >= wire[-1]))
        packet.append(wire)
    return packet


def ranks(wire):
    return [[b-(b > a) for a,b in zip(row,row[1:])] for row in wire]


def census(rows):
    # At a given clock, all bodies have the same term.
    cost = [[sum((r[t]-s) % 82 >= 29 for r in rows if t < len(r))
             for s in range(82)] for t in range(max(LENGTHS)-1)]
    return [sum(c[s] for c,s in zip(cost,clock(u,v)))
            for u in range(82) for v in range(82)]


def term(q, size, table):
    values, absent = table
    if max(q) >= size:
        return PENALTY
    return values.get(q, values.get(q[:3], absent))


def decide(rows, counts, tables):
    low = min(counts)
    best = -math.inf
    winners = []
    for i, count in enumerate(counts):
        if count != low:
            continue
        u,v = divmod(i,82)
        z = clock(u,v)
        tails = [[(r-s)%82 for r,s in zip(row,z)] for row in rows]
        fixed = {lang: [term(q,size,tables[lang]) for b in tails
                        for q in zip(b,b[1:],b[2:],b[3:])]
                 for lang,size in PALETTES.items()}
        for h in range(29):
            scores = {}
            for lang,size in PALETTES.items():
                opening = [term((h,*b[:3]),size,tables[lang]) for b in tails]
                assert len(fixed[lang])+len(opening) == 1000
                scores[lang] = math.fsum(fixed[lang]+opening)/1000
            language = max(scores, key=scores.get)
            score = scores[language]
            if score > best:
                best = score
                winners = []
            if score == best:
                winners.append(([u,v,h],language,scores))
    offer = None
    if len(winners) == 1:
        key,lang,scores = winners[0]
        u,v,h = key
        z = clock(u,v)
        text = [[h]+[(r-s)%82 for r,s in zip(row,z)] for row in rows]
        offer = dict(key=key,language=lang,scores=scores,text=text)
    return dict(minimum=low, shortlisted=counts.count(low)*29, searched=len(counts)*29,
                histogram=sorted(Counter(counts).items()), best=best,
                winners=[k for k,_,_ in winners], offer=offer)


def expire(*_):
    raise TimeoutError


def solve(wire, tables):
    start = time.process_time()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, LIMIT)
    try:
        packet_shape(wire)
        rows = ranks(wire)
        result = decide(rows, census(rows), tables)
    except TimeoutError:
        result = dict(cap=True,offer=None)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result['cpu'] = time.process_time()-start
    return result


if __name__ == '__main__':
    data = json.load(sys.stdin)
    sys.stdout.buffer.write(dumps(solve(data['wire'], tables_for(data['counts']))))
