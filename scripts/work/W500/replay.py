"""Independent edge-set replay. Run after screen.py."""
import hashlib, itertools, json, random, time
from pathlib import Path
from collections import Counter, defaultdict

OUT = Path('results/work/W500')
K = Path('data/reference_texts/kalevala_finnish_pg7000.txt')


def lines():
    # Separate transcription against file lines, punctuation omitted.
    text = """Isännältä silmä kaiva
emännältä pää murota
sormet koukkuhun koverra
väännä päätä väärällehen
Jos siitä vähän tulisi
lennä kukkona kujalle
kanan lasna kartanolle
rinnoin rikkatunkiolle
Sorra soimelta hevonen
navetasta sarvinauta
sarvet sontahan sovita
häntä laske lattialle
silmät käännä kellellehen
niskat ruttohon rutaise"""
    words = [l.upper().split() for l in text.splitlines()]
    source = K.read_text().splitlines()[7268:7282]
    assert [[w.strip('",!').upper() for w in l.split()] for l in source] == words
    return words


def spell(words, arm):
    raw = ''
    cuts = [0]
    for line in words:
        for w in line:
            raw += w[:arm]+''.join(c for c in w[arm:] if c in 'BCDFGHJKLMNPQRSTVWXZ')
        s = ''.join(c for c,g in itertools.groupby(raw))
        cuts.append(len(s))
    return [s,cuts]


def physical():
    data = json.loads(Path('data/derived/messages.json').read_text())['messages']
    bodies, starts = {}, {}
    for name in sorted(data,key=lambda x:(x[-1],x[0])):
        stream = data[name]['rendered_stream']
        rows = stream.rstrip('5').split('5')
        triplets = []
        starts[name] = [0,1]
        for j in range(0,len(rows),2):
            if j:
                starts[name].append(len(triplets)-1)
            a,b = rows[j:j+2]
            for k in range(0,len(a),3):
                triplets.append(a[k:k+2]+b[k])
                if k+2 < len(a):
                    triplets.append(b[k+1:k+3][::-1]+a[k+2])
        vals = [int(x,5) for x in triplets]
        assert vals == data[name]['values']
        bodies[name] = vals[1:]
    return bodies,starts


def edges(seq):
    seen = defaultdict(list)
    for i,x in enumerate(seq):
        seen[x].append(i)
    return {ij for indices in seen.values() for ij in itertools.combinations(indices,2)}


def online(s,x,hom=False):
    a,b = {},{}
    for j,(c,v) in enumerate(zip(s,x)):
        if v in b and s[b[v]] != c:
            return [b[v],j]
        if not hom and c in a and x[a[c]] != v:
            return [a[c],j]
        a.setdefault(c,j)
        b.setdefault(v,j)
    return None


def perm(items, rand):
    p = list(items)
    for i in range(len(p),1,-1):
        j = rand.randrange(i)
        p[i-1],p[j] = p[j],p[i-1]
    return p


def randomizer(label,i):
    return random.Random(int(hashlib.sha256(('W500|%s|%d'%(label,i)).encode()).hexdigest(),16))


def replay():
    d = json.loads((OUT/'screen.json').read_text())
    w = lines()
    assert w == d['words']
    ps = [spell(w,k) for k in (0,1)]
    assert ps == d['projections']
    bodies,starts = physical()
    witnesses = []
    actual = []
    for arm,(s,cuts) in enumerate(ps):
        u,v,n = cuts[-3:]
        x = [ord(c) for c in s]
        assert online(s,x) is None
        for (lo,hi),rec in zip([(u,v),(v,n)],d['plants'][arm]):
            pred = [i for i in range(lo,hi) if s.index(s[i]) < u]
            bad = x[:]
            bad[pred[0]] = 0
            assert online(s,bad) == [s.index(s[pred[0]]),pred[0]]
            assert rec == [len(pred),pred[0],len(edges(bad)^edges(s))]
        for name,b in bodies.items():
            for j in starts[name]:
                y = b[j:j+n]
                ds = [None if len(y)<k else len(edges(s[:k])^edges(y[:k])) for k in (u,v,n)]
                conflict = online(s,y)
                actual.append([arm,name,j,len(b)-j,*ds,len(y)==n and conflict is None])
                if len(y)>=v:
                    witnesses.append([arm,name,j,conflict,[s[i] for i in conflict],[y[i] for i in conflict]])
    assert actual == d['cells']

    def score(p, bs):
        vals = []
        for s,cuts in p:
            k = cuts[-2]
            e = edges(s[:k])
            vals.extend(len(e^edges(b[j:j+k])) for name,b in bs.items()
                        for j in starts[name] if j+k<=len(b))
        return min(vals,default='inf')
    assert score(ps,bodies)==d['observed']
    for i,row in enumerate(d['null']):
        r = randomizer('N',i)
        bs = {}
        for name,b in bodies.items():
            while True:
                x = [b[0]]+perm(b[1:],r)
                if len(list(itertools.groupby(x))) == len(b):
                    bs[name] = x
                    break
        ww = perm(list(itertools.chain(*w[1:12])),randomizer('words',i))
        p = [spell([w[0],ww,w[12],w[13]],k) for k in (0,1)]
        assert [score(ps,bs),score(p,bodies),p[0][1][-2],p[1][1][-2]] == row
    return witnesses


def errors(s,x):
    table = defaultdict(Counter)
    for c,v in zip(s,x):
        table[v][c]+=1
    e = sum(sum(t.values())-max(t.values()) for t in table.values())
    groups = [[s[i] for i in range(len(x)) if x[i]==v] for v in set(x)]
    assert e == sum(min(sum(c!=d for c in g) for d in set(s)) for g in groups)
    assert (e==0) == (online(s,x,True) is None)
    return e


def relax():
    bodies,_ = physical()
    out = []
    for a in range(2):
        s,cuts = spell(lines(),a)
        plant = [2*sorted(set(s)).index(c)+(i==a) for i,c in enumerate(s)]
        assert online(s,plant) and errors(s,plant)==0
        plant[1] = plant[0]
        assert errors(s,plant)==1
        for n in cuts[-2:]:
            for name,b in bodies.items():
                for j in range(len(b)-n+1):
                    for step in (1,-1):
                        x=b[j:j+n][::step]
                        out.append([a,n,name,j,step,online(s[:n],x),online(s[:n],x,True),
                                    errors(s[:n],x),len(set(x))])
    return out


if __name__ == '__main__':
    t = time.monotonic()
    wins = replay()
    print(wins)
    rows = relax()
    for n in sorted(set(r[1] for r in rows)):
        g = [r for r in rows if r[1]==n]
        print(n,len(g),sum(r[5] is None for r in g),sum(r[6] is None for r in g),
              min(r[7] for r in g),max(r[7] for r in g),min(r[8] for r in g))
    (OUT/'replay.json').write_text(json.dumps(dict(witnesses=wins,windows=rows))+'\n')
    print(time.monotonic()-t)
