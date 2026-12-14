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


A = tuple(range(1,9))
PAIRS = [(a,b) for a in A for b in range(1,9)]


def order(bits,lo=0,hi=82):
    if hi-lo==1:
        return bytes([lo])
    mid=(lo+hi)//2
    left,right=order(bits,lo,mid),order(bits,mid,hi)
    return right+left if bits>>mid&1 else left+right


def stream(row,pair,inverse,trace=None):
    a,b=pair
    bits=0  # one switch per boundary between consecutive leaves
    output=[]
    for t,v in enumerate(row,1):
        lo,hi,z=0,82,0
        path=[]
        while hi-lo>1:
            mid=(lo+hi)//2
            path.append(mid)
            flip=bits>>mid&1
            first=hi-mid if flip else mid-lo
            second=(v>=z+first) if inverse else ((v>=mid)^flip)
            if second:
                z+=first
            if second^flip:
                lo=mid
            else:
                hi=mid
        output.append(lo if inverse else z)
        for d,m in enumerate(path):
            if (lo+a*d+t)%(b+1)==0:
                bits ^= 1<<m
        if trace is not None:
            trace.append(order(bits))
    return output


def mix(row,pair):
    return stream(row,pair,False)


def restore(row,pair):
    return stream(row,pair,True)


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
