"""Upper bounds from binary circular runs. No character reconstruction."""
from itertools import product, groupby
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import once as o
import check


def cuts(b):
    return {b[i:]+b[:i] for i in range(len(b))}


def longest(b):
    return max((len(list(g)) for v,g in groupby(b) if v),default=0)


def circle_limit(groups):
    # A stretch can touch two partially valid blocks and all good ones between.
    best = suffix = 0
    for b in groups:
        r = min(len(b),longest(b+b))
        best = max(best,suffix+r)
        suffix = suffix+r if r==len(b) else r
    return best


def forward(groups):
    # Key is current good suffix. Value is the largest possible number of
    # completely good tetragrams. Track the longest attainable run separately.
    d = {0:0}
    best = 0
    for group in groups:
        nxt = {}
        for b in cuts(group):
            for k,score in d.items():
                run = k
                total = score
                for bit in b:
                    run = run+1 if bit else 0
                    total += run>=4
                    best = max(best,run)
                nxt[run] = max(nxt.get(run,0),total)
        d = nxt
    return best,max(d.values())


def reverse(groups):
    # Track right neighbor's first three bits. Count crossing windows by
    # explicit inspection of their bits rather than by a run automaton.
    d = {():0}
    for group in reversed(groups):
        nxt = {}
        for i in range(len(group)):
            b = tuple(group[(j-i)%len(group)] for j in range(len(group)))
            for following,score in d.items():
                combined = b+following
                valid = sum(all(combined[j:j+4]) for j in range(len(combined)-3))
                key = combined[:3]
                nxt[key] = max(nxt.get(key,0),score+valid)
        d = nxt
    return max(d.values())


def audit():
    count = 0
    for b in product((0,1),repeat=10):
        groups = [b[:1],b[1:5],b[5:8],b[8:]]
        runs = terms = 0
        for seq in product(*map(cuts,groups)):
            row = sum(seq,())
            runs = max(runs,longest(row))
            terms = max(terms,sum(sum(row[i:i+4])==4 for i in range(7)))
        assert (runs,terms)==forward(groups)==(circle_limit(groups),reverse(groups))
        count += 1
    return count


def main():
    before = time.monotonic()
    _,_,_,wire,out = check.load()
    bound = o.read(o.OUT/'bounds.json')
    replay = o.read(o.OUT/'replay.json')
    data = dict(utc=o.utc(),tiny=audit(),panels={})
    for name,b in zip(o.NAMES,wire):
        ranks = check.rank_stream(b)
        row = data['panels'][name] = {}
        for n in (26,29,30):
            bits = tuple(int(x<n) for x in ranks)
            cells = []
            for w in range(5,13):
                groups = [(1,)]+[bits[i:i+w] for i in range(0,len(bits),w)]
                run,valid = forward(groups)
                assert (run,valid)==(circle_limit(groups),reverse(groups))
                if n==30:
                    assert run<=bound['panels'][name]['run']['ceilings'][w-5]
                    if w==out['offer']['key'][0]:
                        assert run>=bound['panels'][name]['run']['selected']
                elif w==out['offer']['key'][0]:
                    assert len(b)-3-valid<=replay['panels'][name]['penalties'][str(n)]
                cells.append([run,len(b)-3-valid])
            row[str(n)] = cells
        print(name,max(c[0] for c in row['30']))
    for n in ('26','29'):
        print(n,[sum(p[n][j][1] for p in data['panels'].values()) for j in range(8)])
    data['wall'] = time.monotonic()-before
    o.save('circular.json',data)
    print(data['tiny'],data['wall'])


if __name__=='__main__':
    main()
