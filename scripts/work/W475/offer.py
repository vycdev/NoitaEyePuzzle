"""Fixed W475 test. Run with python3 -B scripts/work/W475/offer.py."""
import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W475'
sys.path[:0] = [str(ROOT/'scripts'), str(HERE.parent/'W099')]
import corpus
import model

LEFT = 'YOU NOW HAVE ACCESS TO ALL OUR SECRETS'.split()
RIGHT = 'AND WHILE WE CANNOT STOP YOU MAYBE WE CAN MAKE A LITTLE DEAL'.split()
TEXT = ''.join(LEFT+RIGHT)
CUT = len(''.join(LEFT))
L = len(TEXT)
ORDER = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def rng(arm, case):
    return random.Random(int(hashlib.sha256(f'W475|{arm}|{case}'.encode()).hexdigest(), 16))


def read():
    data = corpus.load()
    flat = []
    panels, starts = {}, {}
    for key in ORDER:
        m = data[key]
        tri = corpus.triangles(m['rows'])
        assert tri == m['trigrams'] and m['values'] == [t['value'] for t in tri]
        offsets = {0, 1, 2}
        for i, t in enumerate(tri):
            flat.append([key, str(i), str(t['row_pair']), t['type'],
                         ''.join(map(str, t['digits'])), str(t['value'])])
            if i and t['row_pair'] != tri[i-1]['row_pair']:
                offsets.add(i-1)
        p = m['values'][1:]
        assert p[0] == 66 and all(a != b for a,b in zip(p,p[1:]))
        panels[key] = p
        starts[key] = sorted(i for i in offsets if i+L <= len(p))
    with open(ROOT/'data/derived/trigrams.csv') as f:
        rows = list(csv.reader(f))[1:]
    assert sorted(rows) == sorted(flat)
    assert sum(map(len, panels.values())) == 1027
    return panels, starts


def anchors(x):
    first = {}
    return bytes(first.setdefault(v, i) for i, v in enumerate(x))


def forms(s):
    history = 'AA'+s
    for name, tokens in [('plain',s), ('tag',model.tagged(s))]:
        alt = [ord(c)-65 for c in s]
        if name == 'tag':
            alt = [3*x+(ord(history[i+1])-ord(history[i]))%3 for i,x in enumerate(alt)]
        pattern = bytes(alt.index(v) for v in alt)
        assert anchors(tokens) == pattern
        yield name, tokens, pattern


def conflict(x, y):
    forward, reverse = {}, {}
    for i, (a,b) in enumerate(zip(x,y)):
        j = forward.setdefault(a,i)
        k = reverse.setdefault(b,i)
        if y[j] != b:
            return i,j,'split'
        if x[k] != a:
            return i,k,'merge'
    return len(x),None,None


def score(panels, starts, s=TEXT, log=None):
    windows = [(k,i,p[i:i+L],anchors(p[i:i+L]))
               for k,p in panels.items() for i in starts[k]]
    best = 0
    for name,tokens,pat in forms(s):
        credit = sum(t in tokens[:CUT] for t in tokens[CUT:])
        assert credit == sum(j<CUT for j in pat[CUT:])
        ok, replay = set(),set()
        for k,i,y,q in windows:
            n,j,kind = conflict(tokens,y)
            assert n == next((a for a,(b,c) in enumerate(zip(pat,q)) if b!=c),L)
            if n==L:
                ok.add(k)
            if pat==q:
                replay.add(k)
            if log is not None:
                log.append([name,k,i,n,j,kind])
        assert ok == replay
        if len(ok)>=2:
            best = max(best,credit)
    return best


def plants():
    result = {}
    for case,(name,tokens,pat) in enumerate(forms(TEXT),1):
        r = rng('plant',case)
        panels = {}
        for k in ('a','b'):
            chart = dict(zip(dict.fromkeys(tokens),r.sample(range(83),len(set(tokens)))))
            panels[k] = [chart[t] for t in tokens]
        starts = dict(a=[0], b=[0])
        indices = [i for i in range(CUT,L) if pat[i]<CUT]
        before = score(panels,starts)
        assert before == len(indices) >= 8
        y = panels['b']
        y[indices[-1]] = min(set(range(83))-set(y))
        assert conflict(tokens,y)[0] == indices[-1] and score(panels,starts)==0
        result[name] = dict(credit=before,corrupt_at=indices[-1],after=0,
                            doubles=[i for i in range(1,L) if tokens[i]==tokens[i-1]])
    return result


def shuffled(panels,r):
    packet = {}
    for k,p in panels.items():
        tail = p[1:]
        while True:
            r.shuffle(tail)
            if tail[0]!=66 and all(a!=b for a,b in zip(tail,tail[1:])):
                break
        packet[k] = [66]+tail
        assert sorted(packet[k])==sorted(p)
    return packet


def main():
    start = time.monotonic()
    report = dict(controls=plants(),length=L,cut=CUT)
    panels,starts = read()
    log = []
    eye = score(panels, starts, log=log)
    report.update(starts=starts,eye=eye,fields='arm panel start matched earlier cause',rows=log)
    for arm in ['N','words']:
        dist = Counter()
        for case in range(1,1000):
            r = rng(arm,case)
            if arm=='N':
                v = score(shuffled(panels,r),starts)
            else:
                a,b = LEFT[:],RIGHT[:]
                r.shuffle(a)
                r.shuffle(b)
                v = score(panels,starts,''.join(a+b))
            dist[v]+=1
        report[arm] = dict(hist=dist,p=(1+sum(n for v,n in dist.items() if v>=eye))/1000)
    report['seconds'] = time.monotonic()-start
    (OUT/'primary.json').write_text(json.dumps(report,indent=2)+'\n')
    del report['rows']
    print(report)
    for name in ('plain','tag'):
        print(name,Counter(row[3] for row in log if row[0]==name),
              Counter(row[-1] for row in log if row[0]==name))

if __name__=='__main__':
    main()
