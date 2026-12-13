"""W605 literal trials. Run with python3 -B from repo root."""
import csv, hashlib, itertools, json, random, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path
import replay

sys.path[:0] = ['scripts/work/W372', 'scripts/work/W060', 'scripts']
from solver import ALPHABET as A, LENGTHS
from samples import SOURCES, ROMAN
from work.W214.source import RUNE_EN, RUNE_FI
import corpus

OUT = Path('results/work/W605')
WORDS = ('BUILDINGALTARALWAYS', 'PERMANENCEALTAR')
MENU = list(itertools.product(WORDS, (1,-1), (1,-1), 'xy'))
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']


def eyes():
    raw = corpus.load()
    with open('data/derived/trigrams.csv') as f:
        rows = list(csv.DictReader(f))
    panels = []
    for name in NAMES:
        msg = raw[name]
        tri = corpus.triangles(msg['rows'])
        values = []
        for c, d in zip([r for r in rows if r['message']==name], tri):
            assert c == dict(message=name, index=str(d['index']), type=d['type'],
                             row_pair=str(d['row_pair']), digits_base5=''.join(map(str,d['digits'])),
                             value=str(d['value']))
            values.append(int(c['digits_base5'], 5))
        assert values == msg['values'] and len(values)==len(tri) and values[1]==66
        panels.append(values)
    assert sum(map(len,panels))==len(rows)
    chart = sorted({v for p in panels for v in p[1:]})
    assert len(chart)==83 and tuple(len(p)-1 for p in panels)==LENGTHS
    return panels, chart, [[chart.index(v) for v in p[2:]] for p in panels]


def books():
    for lang, path in SOURCES.items():
        s = path.read_text(encoding='utf-8-sig')
        if lang=='EN':
            parts = RUNE_EN.split(s.split('\nEPILOGUE\n')[0])
            assert parts[1::2]==ROMAN
            parts = [p.lstrip().split('\n',1)[1] for p in parts[2::2]]
        else:
            parts = RUNE_FI.split(s.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
        assert len(parts)==50
        yield lang, [' '.join(re.findall('[A-ZÅÄÖ]+',unicodedata.normalize('NFC',p).upper())) for p in parts]


def decode(setting, wire):
    word, direction, sign, driver = setting
    key = word[::direction]
    path, text = [0], []
    for t,y in enumerate(wire):
        i = path[-1]
        x = (y-sign*(ord(key[i])-64)-t)%83
        text.append(x)
        path.append((i+1+(y if driver=='y' else x))%len(key))
    return text, path


def plants():
    for lang, texts in books():
        for j, setting in enumerate(MENU):
            records, visits, counts, rejoins = [], Counter(), [], 0
            for length, s in zip(LENGTHS, texts):
                src = list(map(A.index,s[:length-1]))
                assert len(src)==length-1
                y = replay.forward(setting, src)
                x, path = decode(setting,y)
                assert x==src and replay.inverse(setting,y)==(x,path)
                visits.update(path[:-1])
                effects = []
                for t in range(len(y)):
                    z = y.copy()
                    z[t] = (z[t]+1)%83
                    u, q = decode(setting,z)
                    assert (u,q)==replay.inverse(setting,z) and replay.forward(setting,u)==z
                    diff = [k for k in range(len(y)) if u[k]!=x[k]]
                    assert diff[0]==t and u[t]==(x[t]+1)%83
                    join = next((k for k in range(t+1,len(q)) if q[k]==path[k]),None)
                    if join is not None:
                        assert diff[-1]<join and q[join:]==path[join:]
                        rejoins += 1
                    counts.append(len(diff))
                    effects.append([hex(sum(1<<(k-t) for k in diff)),join])
                records.append([path,effects])
            assert len(visits)==len(setting[0])
            save(f'{lang}{j:02}.json',records)
            yield [lang,j,min(visits.values()),max(visits.values()),sum(counts),max(counts),rejoins]


def save(name, value):
    (OUT/name).write_text(json.dumps(value,separators=(',',':'))+'\n')


def shuffled(packet, r, arm='N', keep=0):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W605|{arm}|{r}'.encode()).digest(),'big'))
    result = []
    for p in packet:
        while True:
            z = p[keep:]
            rng.shuffle(z)
            row = p[:keep]+z
            if all(a!=b for a,b in zip([66]+row,row)):
                break
        assert sorted(row)==sorted(p)
        result.append(row)
    return result


def score(text, pattern='[A-ZÅÄÖ ]+'):
    return max((len(run) for s in text for run in re.findall(pattern,s)),default=0)


def screen(packet, physical=None):
    results = []
    for setting in MENU:
        rows = []
        for b,y in enumerate(packet):
            x,path = decode(setting,y)
            assert replay.inverse(setting,y)==(x,path)
            if physical:
                panels, chart = physical
                assert [panels[b][0],66]+[chart[v] for v in replay.forward(setting,x)]==panels[b]
            rows.append(''.join(A[v] for v in x))
        results.append([score(rows),score(rows,'[A-Za-zÅÄÖ ]+'),rows])
    return results


def main():
    start = time.perf_counter()
    controls = list(plants())
    print(controls,flush=True)
    panels,chart,packet = eyes()
    actual = screen(packet,(panels,chart))
    save('actual.json',actual)
    nulls = []
    best = [None,None]
    for r in range(1,200):
        scores = screen(shuffled(packet,r))
        nulls.append([s[:2] for s in scores])
        for j in range(2):
            for m,s in enumerate(scores):
                if best[j] is None or s[j]>best[j][0]:
                    best[j] = [s[j],r,m,s[2]]
    save('best.json',best)
    save('receipt.json',dict(menu=MENU,controls=controls,chart=chart,frame=[p[0] for p in panels],
                             scores=[v[:2] for v in actual],nulls=nulls))
    print([a[:2] for a in actual])
    for j in range(2):
        peak = max(a[j] for a in actual)
        hist = Counter(max(a[j] for a in n) for n in nulls)
        print(peak,hist,(1+sum(v for k,v in hist.items() if k>=peak))/200,best[j][:3])
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
