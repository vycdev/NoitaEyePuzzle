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


from itertools import permutations

ORDERS = tuple(permutations(range(6)))


def emit(text, key):
    order,h = key
    assert sorted(order)==list(range(6)) and h in range(29)
    packet = []
    for b in text:
        assert b[0]==h and 0<=min(b)<=max(b)<82
        row = [66]
        for c in order:
            for x in b[1+c::6]:
                r = (x+17*len(row))%82
                row.append(r+(r>=row[-1]))
        packet.append(row)
    return packet


def ranks(wire):
    return [[(y-(y>x)-17*t)%82 for t,(x,y) in enumerate(zip(b,b[1:]),1)]
            for b in wire]


def restore(row, order):
    n = len(row)
    q,r = divmod(n,6)
    src = [None]*n
    start = 0
    for c in order:
        end = start+q+(c<r)
        src[c::6] = row[start:end]
        start = end
    return src


def term(q, size, table):
    values, absent = table
    if max(q) >= size:
        return PENALTY
    return values.get(q, values.get(q[:3], absent))


def decide(rows, tables):
    low = sum(x>=29 for row in rows for x in row)
    best = -math.inf
    winners = []
    by_text = {}
    runner = -math.inf
    for order in ORDERS:
        tails = [restore(row,order) for row in rows]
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
                runner = best if not winners or winners[0][0]!=list(order) else runner
                best = score
                winners = []
                by_text = {}
            if score == best:
                key = [list(order),h]
                winners.append(key)
                by_text.setdefault((h,*(bytes(b) for b in tails)),
                                   dict(key=key,language=language,scores=scores,
                                        text=[[h]+b for b in tails]))
        if winners[0][0]!=list(order):
            runner = max(runner,local)
    return dict(minimum=low, shortlisted=20880, searched=20880,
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
