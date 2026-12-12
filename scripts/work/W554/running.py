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


ORDERS = range(1,33)


def pop_index(pool, cursor, step, prev):
    cursor = (cursor+step-1+prev) % len(pool)
    return cursor, pool.pop(cursor)


def emit(text, key):
    step,h = key
    assert step in ORDERS and h in range(29)
    packet = []
    for b in text:
        assert b[0]==h and 0<=min(b)<=max(b)<82
        pool = list(range(1,len(b)))
        cursor = 0
        row = [66]
        for t in range(1,len(b)):
            cursor,j = pop_index(pool,cursor,step,row[-1])
            r = (b[j]+17*t)%82
            row.append(r+(r>=row[-1]))
        packet.append(row)
    return packet


def ranks(wire):
    return [[(y-(y>x)-17*t)%82 for t,(x,y) in enumerate(zip(b,b[1:]),1)]
            for b in wire]


def route(body, step):
    pool = list(range(len(body)-1))
    cursor = 0
    for prev in body[:-1]:
        cursor,j = pop_index(pool,cursor,step,prev)
        yield j


def restore(row, body, step):
    out = [None]*len(row)
    for j,x in zip(route(body,step),row):
        out[j] = x
    return out


def term(q, size, table):
    values, absent = table
    if max(q) >= size:
        return PENALTY
    return values.get(q, values.get(q[:3], absent))


def decide(rows, wire, tables):
    low = math.inf
    best = -math.inf
    winners = []
    by_text = {}
    runner = -math.inf
    for order in ORDERS:
        tails = [restore(row,b,order) for row,b in zip(rows,wire)]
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
                runner = best if not winners or winners[0][0]!=order else runner
                best = score
                winners = []
                by_text = {}
            if score == best:
                key = [order,h]
                winners.append(key)
                by_text.setdefault((h,*(bytes(b) for b in tails)),
                                   dict(key=key,language=language,scores=scores,
                                        text=[[h]+b for b in tails]))
        if winners[0][0]!=order:
            runner = max(runner,local)
    return dict(minimum=low, shortlisted=928, searched=928,
                best=best,runner_order=runner,winners=winners,distinct=len(by_text),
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
        result = decide(rows, wire, tables)
    except TimeoutError:
        result = dict(cap=True,offer=None)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result['cpu'] = time.process_time()-start
    return result


if __name__ == '__main__':
    data = json.load(sys.stdin)
    sys.stdout.buffer.write(dumps(solve(data['wire'], tables_for(data['counts']))))
