"""Run from root with python3 -B -m scripts.work.W540.screen."""
import hashlib
import json
import random
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path
from scripts.work.W500.screen import eyes, K

OUT = Path('results/work/W540')
TARGET = ('UKKOPOHJOLANSOKEA', 'UNTAMOLANUMPISILMÄ')


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W540|{arm}|{i}'.encode()).digest(), 'big'))


def locate():
    runs = []
    raw = unicodedata.normalize('NFC', K.read_text()).upper().splitlines()
    for n, line in enumerate(raw, 1):
        if line.strip().endswith(' RUNO'):
            runs.append([])
        elif runs and line.strip():
            words = re.findall(r'[^\W\d_]+', line)
            if words:
                runs[-1].append((n, words))
    assert len(runs) == 50
    hits = []
    for r in (14, 15):
        rows = runs[r-1]
        tape = [(c, i) for i, (_, w) in enumerate(rows) for c in ''.join(w)]
        letters = ''.join(c for c, i in tape)
        for t in TARGET:
            for m in re.finditer('(?='+t+')', letters):
                a, b = tape[m.start()][1], tape[m.start()+len(t)-1][1]
                hits.append((r, a+1, b+1, t, rows[a:b+1]))
    hits.sort()
    spans = {'continuous': [], 'quotation': []}
    for i, x in enumerate(hits):
        for y in hits[i+1:]:
            if x[3] == y[3]:
                continue
            if x[0] == y[0] and max(y[2], x[2])-x[1] < 8:
                spans['continuous'].append(runs[x[0]-1][x[1]-1:max(x[2], y[2])])
            spans['quotation'].append(sorted(dict(x[4]+y[4]).items()))
    return hits, spans


def encode(lines, right):
    return [(c, (len(w)-1-i if right else i) % 3)
            for _, words in lines for w in words for i, c in enumerate(w)]


def first(t, w):
    assert len(t) == len(w)
    for j in range(len(t)):
        for i in range(j):
            if (t[i] == t[j]) != (w[i] == w[j]):
                return [i, j, w[i], w[j]]
    return None


def legal(x):
    return x[0] == 66 and all(a != b for a,b in zip(x,x[1:]))


def controls(lines):
    out = []
    for i in range(24):
        r = rng('plant',i)
        s = encode(lines[::-1] if i%4 >= 2 else lines, i%2)
        start = (0,1,25)[(i//4)%3]
        chart = list(range(83))
        r.shuffle(chart)
        if not start:
            j = chart.index(66)
            chart[0], chart[j] = 66, chart[0]
        codes = dict(zip(dict.fromkeys(s), chart))
        block = list(map(codes.get,s))
        while True:
            x = ([66]+r.choices(range(83),k=start-1) if start else [])+block
            x += r.choices(range(83), k=0 if i<12 else 10)
            if legal(x):
                break
        j = r.choice([j for j in range(len(s)) if s[j] in s[:j]])
        y = x.copy()
        y[start+j] = next(a for a in chart if a not in x)
        a,b = (first(s,z[start:start+len(s)]) for z in (x,y))
        assert legal(y) and a is None and b[1] == j
        out.append([i,start,j,x,y[start+j],b])
    return out


def draw(bodies, i):
    r = rng('N1', i)
    packet = {}
    for name,x in bodies.items():
        while True:
            y = x[1:]
            r.shuffle(y)
            if legal([66]+y):
                packet[name] = [66]+y
                break
    return packet


def scan(packet, starts, menu, record=None):
    counts = [set(),set()]
    for name, x in packet.items():
        for a in starts[name]:
            for rev, side, s in menu:
                if a+len(s)>len(x):
                    continue
                fail = first(s,x[a:a+len(s)])
                if fail is None:
                    counts[rev].add((name,a))
                if record is not None:
                    record.append([name,a,rev,side,fail])
    return list(map(len,counts))


def main():
    start = time.perf_counter()
    hits, spans = locate()
    print(hits)
    assert not spans['continuous'] and len(spans['quotation']) == 1
    lines, = spans['quotation']
    checks = controls(lines)
    menu = [(rev, side, encode(lines[::-1] if rev else lines,side=='R'))
            for rev in (0,1) for side in 'LR']
    bodies, starts = eyes()
    records = []
    obs = scan(bodies,starts,menu,records)
    null = [scan(draw(bodies,i),starts,menu) for i in range(999)]
    p = [(1+sum(f-j*r >= obs[0]-j*obs[1] for f,r in null))/1000 for j in (0,1)]
    report = dict(source_sha256=hashlib.sha256(K.read_bytes()).hexdigest(),hits=hits,
                  starts=starts,checks=checks,records=records,obs=obs,null=null,p=p)
    (OUT/'screen.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')
    print(len(records),obs,Counter(map(tuple,null)),p,time.perf_counter()-start)
    for rev,side,s in menu:
        rows = [f for n,a,r,d,f in records if r==rev and d==side]
        print(rev,side,len(set(s)),Counter(tuple(f[:2]) for f in rows))


if __name__ == '__main__':
    main()
