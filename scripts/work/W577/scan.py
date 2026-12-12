"""W577. All starts use body clocks. No binding crosses a copy boundary."""
import hashlib
import itertools as it
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W117'))
from screen import read_eyes, PANELS

OUT = ROOT / 'results/work/W577'
WORDS = ('LEARN', 'THEIR', 'LANGUAGE', 'WELL')
MODES = list(it.product(range(2), repeat=2))
CELLS = list(it.product(range(2), range(2), range(2), range(3)))


def rng(arm, r):
    seed = hashlib.sha256(f'W577|{arm}|{r}'.encode()).digest()
    return random.Random(int.from_bytes(seed, 'big'))


def legal(x):
    return all(a != b for a,b in zip(x,x[1:]))


def eyes():
    p, q, hashes = read_eyes()
    assert p == q and list(p) == list(PANELS)
    assert list(map(len,p.values())) == [98,102,117,101,136,123,118,119,113]
    ranks = sorted(set(it.chain(*p.values())))
    assert len(ranks) == 83 and all(x[0] == 66 and legal(x) for x in p.values())
    return [bytes(map(ranks.index,x)) for x in p.values()], hashes


def tokens(words, mode, sp):
    result = []
    prev = None
    for j,w in enumerate(words):
        if j and sp:
            result.append((' ',False,0))
            prev = None
        for i,c in enumerate(w):
            t = (c,bool(mode and not i))
            parity = 1-parity if t == prev else 0
            result.append((*t,parity))
            prev = t
    return result


def code(x):
    d = {}
    return bytes(d.setdefault(y,len(d)) for y in x)


def book(packet):
    table = defaultdict(list)
    for j,x in enumerate(packet):
        for n in (22,25):
            for i in range(1,len(x)-n+1):
                table[code(x[i:i+n])].append((j,i))
    return table


def scan(packet, table, words=WORDS):
    singles = {k:set(table.get(code(tokens(words,*k)),())) for k in MODES}
    hits = []
    for m,a,b,g in CELLS:
        for j,i in sorted(singles[m,a]):
            end = i+22+3*a
            if g == 2:
                if end != len(packet[j]):
                    continue
                target = j+1,1
            else:
                target = j,end+g
            if target in singles[m,b]:
                hits.append((m,a,b,g,j,i))
    return singles,hits


def shuffled(packet, gen):
    ans = []
    for x in packet:
        y = list(x[1:])
        while True:
            gen.shuffle(y)
            z = x[:1]+bytes(y)
            if legal(z):
                ans.append(z)
                break
    return ans


def text(gen):
    seq = list(''.join(WORDS))
    gen.shuffle(seq)
    s = ''.join(seq)
    return (s[:5],s[5:10],s[10:18],s[18:])


def nulls(packet, arm, n):
    table = book(packet)
    single,hits = scan(packet,table)
    result = {'hits':hits, 'single':{f'{m}{a}': sorted(v) for (m,a),v in single.items()}}
    for label in ('N1','text'):
        counts = Counter()
        for r in range(n):
            gen = rng(label+arm,r)
            if label == 'text':
                s,h = scan(packet,table,text(gen))
            else:
                y = shuffled(packet,gen)
                s,h = scan(y,book(y))
            counts[len(h),sum(map(len,s.values()))] += 1
        tail = 1+sum(v for (k,_),v in counts.items() if k >= len(hits))
        result[label] = {'pair_single_freq':sorted([i,j,k] for (i,j),k in counts.items()),
                         'p':tail/(n+1)}
    result['call'] = bool(hits) and max(result[k]['p'] for k in ('N1','text')) <= .05
    return result


def location(r,packet):
    m,a,b,g = CELLS[r]
    j = r//3 if g == 2 else (r//3+g)%9
    i = len(packet[j])-22-3*a if g == 2 else (
        1 if (r//3+g)%2 == 0 else len(packet[j])-44-3*(a+b)-g)
    return m,a,b,g,j,i


def spans(key):
    m,a,b,g,j,i = key
    return [(j,i,tokens(WORDS,m,a)),(j+1 if g==2 else j,
             1 if g==2 else i+22+3*a+g,tokens(WORDS,m,b))]


def plant(packet,r):
    gen = rng('plant',r)
    key = location(r,packet)
    y = shuffled(packet,gen)
    targets = spans(key)
    for j in sorted({s[0] for s in targets}):
        x = y[j]
        for trial in range(10000):
            free = Counter(x[1:])
            fixed = {0:x[0]}
            for panel,i,t in targets:
                if panel != j:
                    continue
                chart = {}
                for c,k in Counter(t).most_common():
                    choices = [z for z,v in free.items() if v>=k and z not in chart.values()]
                    if not choices:
                        break
                    chart[c] = gen.choice(choices)
                    free[chart[c]] -= k
                else:
                    fixed.update(enumerate(map(chart.get,t),i))
                    continue
                break
            else:
                rest = list(free.elements())
                gen.shuffle(rest)
                z = bytes(fixed[k] if k in fixed else rest.pop() for k in range(len(x)))
                if legal(z):
                    y[j] = z
                    break
        else:
            raise RuntimeError(key)
    bad = y.copy()
    j,i,t = targets[(r//3+r%3)%2]
    choices = [(i+k,l) for k,c in enumerate(t) if t.count(c)>1
               for l in range(1,len(y[j])) if y[j][l] not in y[j][i:i+len(t)]
               and not any(p==j and a<=l<a+len(b) for p,a,b in targets)]
    gen.shuffle(choices)
    for k,l in choices:
        z = bytearray(y[j])
        z[k],z[l] = z[l],z[k]
        if legal(z):
            bad[j] = bytes(z)
            break
    else:
        raise RuntimeError(key)
    for s in (y,bad):
        assert all(legal(v) and v[0]==x[0] and Counter(x)==Counter(v) for x,v in zip(packet,s))
    return key,y,bad,(j,k,l)


def main():
    start = time.perf_counter()
    packet, hashes = eyes()
    tests = []
    for r in range(24):
        key,y,bad,swap = plant(packet,r)
        pos = nulls(y,f'-pos-{r}',199)
        neg = nulls(bad,f'-neg-{r}',199)
        assert key in pos['hits'] and key not in neg['hits']
        tests.append(dict(key=key,swap=swap,pos=pos,neg=neg))
    calls = [sum(t[k]['call'] for t in tests) for k in ('pos','neg')]
    print('calibration',calls,flush=True)
    actual = nulls(packet,'',999)
    result = dict(hashes=hashes,calibration=tests,calls=calls,eye=actual,
                  seconds=time.perf_counter()-start)
    print(actual,result['seconds'])
    (OUT/'scan.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    main()
