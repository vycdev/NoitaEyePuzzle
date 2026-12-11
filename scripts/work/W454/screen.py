"""Run from the repository root with python3 scripts/work/W454/screen.py."""
import csv
import json
import random
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W454'
DATA = ROOT / 'data/derived'
LABEL = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
ORDER = [('east' if n[0]=='E' else 'west') + n[1] for n in LABEL]
E = (0, 2, 4, 6, 8)
SPLITS = list(combinations(range(9), 5))
PROBES = ((7, 1), (7, 17))


def read():
    raw = json.loads((DATA/'messages.json').read_text())['messages']
    boards = []
    for name in ORDER:
        cells = raw[name]['glyphs']
        board = {(g['row'], g['col']): g['orientation'] for g in cells}
        assert len(board) == len(cells) and set(board.values()) <= set(range(5))
        boards.append(board)
    return boards


def common(boards):
    return {p: tuple(b[p] for b in boards) for p in sorted(set.intersection(*map(set, boards)))}


def fixture(boards, separate):
    rng = random.Random(45401 + separate)
    def draw(i, p):
        if not separate:
            return rng.randrange(5)
        return (0 if i in E else 2) + (0 if p in PROBES else rng.randrange(2))
    return [{p: draw(i, p) for p in sorted(b)} for i, b in enumerate(boards)]


def masks(x, east, h):
    a = b = 0
    for i, v in enumerate(x):
        if i != h:
            if i in east:
                a |= 1 << v
            else:
                b |= 1 << v
    return a, b


def predict(x, east, h):
    a, b = masks(x, east, h)
    if a & b:
        return '.'
    own, other = (a,b) if h in east else (b,a)
    bit = 1 << x[h]
    return '+' if own & bit else '-' if other & bit else '?'


def run(cells):
    return {east: [''.join(predict(x,east,h) for x in cells.values())
                   for h in range(9)] for east in SPLITS}


def summary(cells, result):
    scores = {s: ''.join(v).count('+') - ''.join(v).count('-') for s,v in result.items()}
    keys = list(cells)
    hits = [v.count('+') for v in result[E]]
    rank = sum(t >= scores[E] for t in scores.values())
    probes = [result[E][8][keys.index(p)] for p in PROBES]
    return dict(probes=probes, score=scores[E], rank=rank, ties=list(scores.values()).count(scores[E]),
                passed=rank<=6 and probes==['+','+'] and any(hits[::2]) and any(hits[1::2]),
                folds={k:dict(Counter(v)) for k,v in zip(LABEL,result[E])},
                histogram=dict(sorted(Counter(scores.values()).items())))


def report(cells, result):
    with (OUT/'partitions.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['east','score','hits','errors','unseen']+LABEL)
        for s,v in result.items():
            n=Counter(''.join(v))
            writer.writerow([' '.join(LABEL[i] for i in s),n['+']-n['-'],n['+'],n['-'],n['?']]
                            + [z.count('+')-z.count('-') for z in v])
    with (OUT/'physical.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['row','col','held','train_E','train_W','value','call'])
        for h,z in enumerate(result[E]):
            for (p,x),call in zip(cells.items(),z):
                if call!='.':
                    a,b=masks(x,E,h)
                    sets=[' '.join(str(j) for j in range(5) if m>>j&1) for m in (a,b)]
                    writer.writerow([*p,LABEL[h],*sets,x[h],call])


if __name__ == '__main__':
    from replay import reconstruct, check
    start=perf_counter()
    boards=read()
    other=reconstruct()
    assert boards==other
    cells=common(boards)
    def sets(x):
        return set(x[::2]),set(x[1::2])
    disjoint={str(p):list(map(sorted,sets(x))) for p,x in cells.items() if not set.intersection(*sets(x))}
    headers={}
    for p in [(0,0),(0,1),(1,0)]:
        a,b=sets(cells[p])
        headers[str(p)]=[len(a&b),len(a|b)]
    receipt=dict(complete=len(cells),pupils=sum(map(len,boards)),headers=headers,disjoint=disjoint,
                 identical=sum(a==b for a,b in map(sets,cells.values())))
    for tag,bs in [('shared',fixture(boards,False)),('separate',fixture(boards,True)),('physical',boards)]:
        data=common(bs)
        outputs=run(data)
        receipt[tag]=summary(data,outputs)
        check(other if tag=='physical' else bs,outputs,receipt[tag])
        if tag=='physical':
            report(data,outputs)
    receipt['elapsed']=perf_counter()-start
    print(receipt)
    (OUT/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
