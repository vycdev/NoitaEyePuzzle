"""Run from repository root with python3 -B."""
import csv, hashlib, json, random, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0, 'scripts')
import corpus

K = Path('data/reference_texts/kalevala_finnish_pg7000.txt')
OUT = Path('results/work/W500')
V = 'AEIOUYÄÖ'


def source():
    runs = []
    for i, line in enumerate(unicodedata.normalize('NFC', K.read_text()).upper().splitlines(), 1):
        if line.startswith('*** END'):
            break
        if line.strip().endswith(' RUNO'):
            runs.append([])
        elif runs and line.strip():
            runs[-1].append((i, re.findall('[A-ZÅÄÖ]+', line)))
    hits = []
    for r, lines in enumerate(runs, 1):
        for i, (_, w) in enumerate(lines):
            if ''.join(w) == 'ISÄNNÄLTÄSILMÄKAIVA':
                for j in range(i+1, min(i+16, len(lines))):
                    if ''.join(lines[j][1]) == 'SILMÄTKÄÄNNÄKELLELLEHEN':
                        hits.append((r, lines[i:j+2]))
    assert len(runs) == 50 and len(hits) == 1 and hits[0][0] == 17
    assert [i for i, w in hits[0][1]] == list(range(7269, 7283))
    return [w for i, w in hits[0][1]]


def project(lines, initial):
    s, cuts = '', [0]
    for line in lines:
        for word in line:
            for j, c in enumerate(word):
                if (c not in V or (initial and j == 0)) and not s.endswith(c):
                    s += c
        cuts.append(len(s))
    return s, cuts


def choose2(x):
    return sum(v*(v-1)//2 for v in Counter(x).values())


def dist(s, x):
    assert len(s) == len(x)
    return choose2(s) + choose2(x) - 2*choose2(zip(s, x))


def check(s, cuts, x):
    a, b, n = cuts[-3:]
    return (len(x) == n and sum(c in s[:a] for c in s[a:b]) >= 5
            and any(c in s[:a] for c in s[b:]) and dist(s, x) == 0)


def plant(s, cuts):
    a, b, n = cuts[-3:]
    cipher = {c: (7*i+3) % 83 for i, c in enumerate(sorted(set(s)))}
    x = list(map(cipher.get, s))
    assert check(s, cuts, x)
    out = []
    for lo, hi in [(a, b), (b, n)]:
        predicted = [i for i in range(lo, hi) if s[i] in s[:a]]
        y = x.copy()
        y[predicted[0]] = next(i for i in range(83) if i not in x)
        assert not check(s, cuts, y)
        out.append([len(predicted), predicted[0], dist(s, y)])
    return out


def eyes():
    messages = corpus.load()
    layout = json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        rows = list(csv.DictReader(f))
    bodies, starts = {}, {}
    for name in corpus.NAMES:
        m = messages[name]
        tri = corpus.triangles(m['rows'])
        assert tri == m['trigrams']
        csvrows = [x for x in rows if x['message'] == name]
        assert len(tri) == len(csvrows)
        for t, x in zip(tri, csvrows):
            assert all(str(t[k]) == x[k] for k in ['index', 'value', 'type', 'row_pair'])
            assert ''.join(map(str, t['digits'])) == x['digits_base5']
        vals = [int(x['value']) for x in csvrows]
        assert vals == m['values']
        b = vals[1:]
        assert b[0] == 66 and all(u != v for u,v in zip(b, b[1:]))
        bodies[name] = b
        intervals = []
        for j, p in enumerate(layout[name]['pairs']):
            inds = [i for i,t in enumerate(tri[1:]) if t['row_pair'] == j]
            assert inds == list(range(*p['body_interval']))
            intervals.append(inds[0])
        starts[name] = sorted(set(intervals + [1]))
    assert len(set(sum(bodies.values(), []))) == 83
    assert list(map(len,bodies.values())) == [98,102,117,101,136,123,118,119,113]
    return bodies, starts


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W500|{arm}|{i}'.encode()).digest(),'big'))


def shuffle(bodies, i):
    rand = rng('N', i)
    out = {}
    for name,b in bodies.items():
        while True:
            tail = b[1:]
            rand.shuffle(tail)
            x = [66]+tail
            if all(a != c for a,c in zip(x,x[1:])):
                assert Counter(b) == Counter(x)
                out[name] = x
                break
    return out


def scan(projs, bodies, starts):
    cells = []
    for arm, (s,cuts) in enumerate(projs):
        for name,b in bodies.items():
            for j in starts[name]:
                x = b[j:j+len(s)]
                ds = [dist(s[:k],x[:k]) if len(x)>=k else None for k in cuts[-3:]]
                cells.append([arm,name,j,len(b)-j,*ds,check(s,cuts,x)])
    return cells


def minimum(cells):
    return min((c[5] for c in cells if c[5] is not None),default='inf')


def main():
    t = time.monotonic()
    lines = source()
    projs = [project(lines,i) for i in range(2)]
    report = dict(sha256=hashlib.sha256(K.read_bytes()).hexdigest(), words=lines,
                  projections=projs, plants=[plant(*p) for p in projs])
    print(report, flush=True)
    bodies,starts = eyes()
    cells = scan(projs,bodies,starts)
    print(starts, [c for c in cells if c[5] is not None],flush=True)
    obs = minimum(cells)
    report.update(cells=cells, observed=obs)
    null = []
    for i in range(999):
        shuffled = shuffle(bodies,i)
        words = sum(lines[1:-2],[])
        rng('words',i).shuffle(words)
        perms = [project([lines[0],words,*lines[-2:]],a) for a in range(2)]
        null.append([minimum(scan(projs,shuffled,starts)),minimum(scan(perms,bodies,starts)),
                     *[cuts[-2] for s,cuts in perms]])
    p = [(1+sum(obs=='inf' or (row[j]!='inf' and row[j]<=obs) for row in null))/1000 for j in range(2)]
    adj = [min(1,2*min(p)) if x==min(p) else min(1,max(2*min(p),x)) for x in p]
    report.update(null=null,p=p,holm=adj)
    (OUT/'screen.json').write_text(json.dumps(report)+'\n')
    print(obs,p,adj,[Counter(x).most_common(5) for x in zip(*null)],time.monotonic()-t)


if __name__ == '__main__':
    main()
