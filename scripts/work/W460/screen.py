"""W460. Run from repository root with python3 -B."""
import csv
import json
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
from random import Random
from time import perf_counter

OUT = Path("results/work/W460")
DATA = Path("data/derived")
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
ORDER = tuple(range(9))
LENS = (98,102,117,101,136,123,118,119,113)
PAIRS = list(permutations(ORDER,2))
ATLAS = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())
LEGS = [[] for _ in ORDER]
for row in ATLAS['rows']:
    for panel,(a,b) in zip(row['bodies'],row['coordinates']):
        LEGS[NAMES.index(panel)].append((a,b,row['id']))
assert sum(len({k for a,b,_ in legs for k in range(a,b)}) for legs in LEGS)==363


def save(name,obj):
    data = json.dumps(obj,sort_keys=True,indent=1)+'\n'
    assert len(data)<1048576
    (OUT/name).write_text(data)


def touched(i,a,b):
    return sorted(tag for u,v,tag in LEGS[i] if a<v and u<b)


def load():
    packet = [[] for _ in ORDER]
    with (DATA/'trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            v = packet[NAMES.index(r['message'][0].upper()+r['message'][-1])]
            assert len(v)==int(r['index'])
            v.append(int(r['value']))
    return [v[1:] for v in packet]


def physical():
    packet, coords = [], []
    raw = json.loads((DATA/'messages.json').read_text())['messages']
    for name in NAMES:
        body = raw[('east' if name[0]=='E' else 'west')+name[1]]
        rows = body['rows']
        points, values = [], []
        for r in range(0,len(rows),2):
            size = len(rows[r])+len(rows[r+1])
            assert size%3==0
            for k in range(size//3):
                c = k//2*3
                tri = ([(r+1,c+2),(r+1,c+1),(r,c+2)] if k%2
                       else [(r,c),(r,c+1),(r+1,c)])
                digits = ''.join(str(rows[y][x]) for y,x in tri)
                values.append(int(digits,5))
                points.append(tri)
        assert len(set(sum(points,[])))==sum(map(len,rows))
        assert values==body['values']
        packet.append(values[1:])
        coords.append(points[1:])
    for row in ATLAS['rows']:
        x,y = [packet[NAMES.index(n)][a:b] for n,(a,b) in zip(row['bodies'],row['coordinates'])]
        assert paircheck(x,y)>=0
    return packet,coords


def score(x,y):
    f,g = {},{}
    m = len(x)//2
    hits = 0
    for k,(a,b) in enumerate(zip(x,y)):
        if k==m:
            known = set(f)
        if a in f:
            if f[a]!=b:
                return -1
            if k>=m and a in known:
                hits+=1
        elif b in g:
            return -1
        else:
            f[a],g[b] = b,a
    return hits


def paircheck(x,y):
    m = len(x)//2
    hits = 0
    for k in range(len(x)):
        seen = False
        for j in range(k):
            if (x[j]==x[k]) != (y[j]==y[k]):
                return -1
            if j<m<=k and y[j]==y[k]:
                seen = True
        hits+=seen
    return hits


def menu(lengths=LENS):
    return [(i,j,w,s,bool(touched(i,lengths[i]-w,lengths[i]) or touched(j,s,s+w)))
            for i,j in PAIRS for w,s in product(range(12,35),(0,2))]


MENU = menu()


def scan(packet,arms=MENU,method=score):
    best = [{},{}]
    exact = [[],[]]
    for i,j,w,s,t in arms:
        h = method(packet[i][-w:],packet[j][s:s+w])
        if h>=0:
            exact[t].append((i,j,w,s,h))
        if h>=4 and best[t].get((i,j),(0,))[0]<w:
            best[t][i,j] = (w,s,h)
    return best,exact


def edges(order):
    return zip(order,order[1:])


def count(best,order=ORDER):
    return sum(e in best for e in edges(order))


def euler(word,rng):
    # Loop-erased walks via overwriting last exits. Parallel arcs are
    # exchangeable. Every value trail has the same labelled multiplicity.
    arcs = defaultdict(list)
    for a,b in edges(word):
        arcs[a].append(b)
    tree = {word[-1]}
    last = {}
    for start in arcs:
        u = start
        while u not in tree:
            last[u] = rng.choice(arcs[u])
            u = last[u]
        u = start
        while u not in tree:
            tree.add(u)
            u = last[u]
    for u,v in arcs.items():
        if u!=word[-1]:
            v.remove(last[u])
            rng.shuffle(v)
            v.insert(0,last[u])
        else:
            rng.shuffle(v)
    out = [word[0]]
    for _ in word[1:]:
        out.append(arcs[out[-1]].pop())
    assert out[-1]==word[-1] and Counter(edges(out))==Counter(edges(word))
    return out


def clean(word):
    return all(a!=b for a,b in edges(word))


def plant(rng,k):
    packet = []
    for n in LENS:
        word = [66,5]
        while len(word)<n:
            x = rng.randrange(83)
            if x!=word[-1]:
                word.append(x)
        packet.append(word)
    truth = {}
    for b in range(2):
        i = k%5+b
        j,s = i+1,2*((k+b)%2)
        w = rng.choice([l for a,d,l,z,t in MENU if (a,d,z)==(i,j,s) and not t])
        while True:
            tmp = packet[j].copy()
            labels = list(dict.fromkeys(tmp[s:s+w//2]))
            if len(labels)<4:
                raise ValueError('insufficient distinct first labels')
            for pos,x in zip(rng.sample(range(s+w//2,s+w),4),rng.sample(labels,4)):
                tmp[pos] = x
            if clean(tmp):
                packet[j] = tmp
                break
        while True:
            perm = rng.sample(range(83),83)
            packet[i][-w:] = [perm[x] for x in tmp[s:s+w]]
            if clean(packet[i]):
                break
        truth[i,j] = (w,s)
    return packet,truth


def controls():
    rng = Random(46002)
    rows = []
    for k in range(24):
        packet,truth = plant(rng,k)
        obs = scan(packet)
        assert obs==scan(packet,method=paircheck)
        sel = obs[0][0]
        ok = all(sel.get(e,())[:2]==a for e,a in truth.items())
        order = list(ORDER)
        if k%2==0:
            while set(edges(order)).intersection(truth):
                rng.shuffle(order)
        else:
            for i,j in truth:
                packet[i].append(rng.choice([x for x in range(83) if x!=packet[i][-1]]))
        arms = menu(list(map(len,packet)))
        neg = scan(packet,arms)
        assert neg==scan(packet,arms,paircheck)
        rows.append(dict(arms=[[i,j,w,s] for (i,j),(w,s) in truth.items()],success=ok,
                         selected=obs[1][0],order=order,negative=count(neg[0][0],order)))
    return rows


def main():
    start = perf_counter()
    cases = controls()
    ok = sum(r['success'] for r in cases)
    fp = sum(r['negative']>=2 for r in cases)
    print('controls',ok,fp,flush=True)
    save('controls.json',cases)
    packet = load()
    alt,coords = physical()
    assert packet==alt and tuple(map(len,packet))==LENS
    assert all(clean(v) for v in packet) and len({tuple(v[:2]) for v in packet})==1
    best,exact = scan(packet)
    assert (best,exact)==scan(alt,method=paircheck)
    perm = Counter(count(best[0],order) for order in permutations(ORDER))
    rng = Random(46001)
    null = Counter()
    summaries = Counter()
    moved = []
    for _ in range(399):
        draw = [euler(v,rng) for v in packet]
        b,x = scan(draw)
        assert (b,x)==scan(draw,method=paircheck)
        moved.append(sum(a!=c for v,d in zip(packet,draw) for a,c in zip(v,d)))
        null[count(b[0])]+=1
        for t in (0,1):
            summaries['pairs'+str(t)]+=len(b[t])
            for i,j,w,s,h in x[t]:
                summaries[f'exact{t}_h{h}']+=1
    obs = count(best[0])
    endpoints = []
    for i,v in enumerate(coords):
        starts = sorted({LENS[i]-w for w in range(12,35)}|{0,2})
        ends = sorted({LENS[i]-1}|set(range(11,36)))
        endpoints.append({p:v[p] for p in set(starts+ends)})
    save('endpoints.json',endpoints)
    report = dict(names=NAMES,eligible=sum(not a[-1] for a in MENU),
        adjacent_eligible=sum(not t and j==i+1 for i,j,w,s,t in MENU),
        exact=exact,selected=[[[*e,*a] for e,a in d.items()] for d in best],
        observed=obs,permutations=perm,euler=null,euler_detail=summaries,
        permutation_p=sum(n for x,n in perm.items() if x>=obs)/362880,
        euler_p=(1+sum(n for x,n in null.items() if x>=obs))/400,
        movement=[min(moved),sum(moved)/399,max(moved)],seconds=perf_counter()-start)
    save('primary.json',report)
    print(report)


if __name__=='__main__':
    main()
