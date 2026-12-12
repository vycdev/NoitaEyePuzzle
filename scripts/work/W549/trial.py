"""Printed decimal pair trial. Run from repository root with python3 -B."""
import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from corpus import NAMES, load, triangles
from work.W279.replay import pupil_sites, read_pupils, render_pupils

OUT = ROOT / 'results/work/W549'
BULK = ROOT / 'generated/work_W549'
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ABC = (HEAD + ''.join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
MENU = [(f, k*s, rev) for f,k,s,rev in itertools.product('DC',(5555,4649,9194),(1,-1),(False, True))]
def tag(m):
    f,k,r = m
    return f'{f}{k:+}{"R" if r else "N"}'


def step(x,f,k):
    if f == 'C':
        return (x+k) % 10000
    return sum((x//d + (1 if k>0 else -1)*(abs(k)//d))%10*d for d in (1,10,100,1000))


def cycles(f,k):
    unseen = set(range(10000))
    while unseen:
        x = unseen.pop()
        orbit = [x]
        y = step(x,f,k)
        while y != x:
            unseen.remove(y)
            orbit.append(y)
            y = step(y,f,k)
        yield orbit


def swap(x):
    return x%83*83+x//83


def table(m,n):
    f,k,rev = m
    layout = swap if rev and n>83 else lambda x:x
    out = [-1]*n
    sizes, kept, waits = Counter(), Counter(), Counter()
    for orbit in cycles(f,k):
        sizes[len(orbit)] += 1
        at = [i for i,x in enumerate(orbit) if x<n]
        kept[len(at)] += 1
        for i,j in zip(at,at[1:]+at[:1]):
            out[layout(orbit[i])] = layout(orbit[j])
            waits[(j-i)%len(orbit) or len(orbit)] += 1
    assert sorted(out)==list(range(n)) and sum(waits.values())==n
    return tuple(out),dict(orbits=sizes, restricted=kept, steps=waits)


def walk(x, family, amount, n):
    """Independent literal decimal walk with grade-school signed carries."""
    a = [int(c) for c in f'{abs(amount):04d}'][::-1]
    digits = [int(c) for c in f'{x:04d}'][::-1]
    for _ in range(10000):
        carry = 0
        for i,d in enumerate(a):
            carry,digits[i] = divmod(digits[i]+(d if amount>0 else -d)+carry,10)
            if family=='D':
                carry = 0
        y = int(''.join(map(str,digits[::-1])))
        if y<n:
            return y
    raise AssertionError('no return')


def independent(m):
    f,k,rev = m
    # index by physical ordered input tuple, values are physical output tuples
    out = {}
    for x in range(6889):
        a,b = divmod(x,83)
        u,v = divmod(walk(x,f,k,6889),83)
        out[(b,a) if rev else (a,b)] = (v,u) if rev else (u,v)
    for x in range(83):
        out[x,] = (walk(x,f,k,83),)
    return out


def operation(seq, tables):
    p,t = tables
    out = []
    for i in range(1,len(seq),2):
        out.extend(divmod(p[83*seq[i-1]+seq[i]],83))
    if len(seq)%2:
        out.append(t[seq[-1]])
    return out


def literal(seq, mapping):
    return [v for j in range(0,len(seq),2) for v in mapping[tuple(seq[j:j+2])]]


def verse():
    for book,start,end in [('english_pg5186',1242,1511),('finnish_pg7000',98,443)]:
        lines = (ROOT/f'data/reference_texts/kalevala_{book}.txt').read_text().splitlines()
        clean = re.sub('[^A-ZÅÄÖ]+',' ',' '.join(lines[start-1:end]).upper()).strip()
        yield [ABC.index(c) for c in clean]


def qualify():
    assert step(4649,'D',5555)==walk(4649,'D',5555,10000)==9194
    assert step(4649,'C',5555)==walk(4649,'C',5555,10000)==204
    checks, tables, other, groups = {},{},{},{}
    plants = [v[:n] for v in verse() for n in (128,129)] + [list(range(83))]
    for m in MENU:
        f,k,r = m
        pair,ps = table(m,6889)
        tail,ts = table(m,83)
        tables[m] = pair,tail
        checks[tag(m)] = dict(pair=ps,tail=ts)
        groups.setdefault((pair,tail),[]).append(tag(m))
        other[m] = independent(m)
    for m in MENU:
        f,k,r = m
        inv = f,-k,r
        for block, decoded in other[m].items():
            assert tuple(operation(block,tables[m]))==decoded
            assert other[inv][decoded]==block and tuple(operation(decoded,tables[inv]))==block
        for plain in plants:
            cipher = literal(plain,other[inv])
            assert operation(cipher,tables[m])==plain==literal(cipher,other[m])
            assert operation(plain,tables[inv])==cipher
    return checks,tables,other,list(groups.values())


def eye():
    data = load()
    records = {name:[] for name in NAMES}
    with (ROOT/'data/derived/trigrams.csv').open() as fp:
        for cell in csv.DictReader(fp):
            records[cell['message']].append(cell)
    raw, physical = [],[]
    for name in NAMES:
        rec = data[name]
        rows = rec['rows']
        sites = pupil_sites(rows)
        tr = triangles(rows)
        cells = records[name]
        assert tr==rec['trigrams'] and len(cells)==len(tr)
        for a,b in zip(tr,cells):
            assert (a['index'],a['row_pair'],a['type'],a['digits']) == (
                int(b['index']),int(b['row_pair']),b['type'],list(map(int,b['digits_base5'])))
        vals = [int(c['value']) for c in cells]
        assert vals==read_pupils(rows,sites)==rec['values']==[x['value'] for x in tr]
        assert vals[1]==66 and all(a!=b for a,b in zip(vals[1:],vals[2:]))
        raw.append(vals)
        physical.append((sites,rows))
    chart = sorted({x for row in raw for x in row[1:]})
    assert len(chart)==len(ABC)==83
    return raw,physical,chart


def admit(row,chart):
    if row[1]!=66:
        raise ValueError('indicator')
    return [chart.index(x) for x in row[2:]]


def shuffled(packet,arm,i,marker,keep=0):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W549|{arm}|{i}'.encode()).digest(),'big'))
    out,counts = [],[]
    for row in packet:
        attempts = 0
        while True:
            attempts += 1
            rest = row[keep:]
            rng.shuffle(rest)
            candidate = row[:keep]+rest
            if all(x!=y for x,y in zip([marker]+candidate,candidate)):
                break
        assert sorted(row)==sorted(candidate)
        out.append(candidate)
        counts.append(attempts)
    return out,counts


def perturb(packet,tables,other,marker):
    counts = Counter([marker]*9+sum(packet,[]))
    footprints = {tag(m):Counter() for m in MENU}
    for seq in packet:
        for i,x in enumerate(seq):
            assert counts[x]>1
            avoid = {seq[i-1] if i else marker,*seq[i+1:i+2]}
            y = next((x+d)%83 for d in range(1,83) if (x+d)%83 not in avoid)
            alt = seq[:i]+[y]+seq[i+1:]
            j = i-i%2
            for m in MENU:
                a,b = operation(seq,tables[m]),operation(alt,tables[m])
                changed = {k for k,(u,v) in enumerate(zip(a,b)) if u!=v}
                left,right = [other[m][tuple(s[j:j+2])] for s in (seq,alt)]
                assert changed and changed=={j+t for t in range(len(left)) if left[t]!=right[t]}
                footprints[tag(m)]['tail' if len(left)==1 else
                    ('both' if len(changed)==2 else 'self' if i in changed else 'mate')] += 1
    return footprints


def score(text):
    return max((len(t) for row in text for t in re.findall('[A-ZÅÄÖ ]+',row)),default=0)


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
    return [path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest()]


def main():
    start = time.perf_counter()
    checks,tables,other,groups = qualify()
    raw,physical,chart = eye()
    packet = [admit(row,chart) for row in raw]
    for row,seq in zip(raw,packet):
        assert admit([(row[0]+1)%125]+row[1:],chart)==seq
        try:
            admit([row[0],67]+row[2:],chart)
        except ValueError:
            continue
        raise AssertionError('marker accepted')
    marker = chart.index(66)
    footprints = perturb(packet,tables,other,marker)
    scores, attempts, outputs, best = [],[],{},-1
    for i in range(100):
        test = packet
        if i:
            test,draws = shuffled(packet,'N',i,marker)
            attempts.append(draws)
        row = {}
        for m in MENU:
            f,k,r = m
            text = []
            for j,seq in enumerate(test):
                dec = operation(seq,tables[m])
                assert dec==literal(seq,other[m])
                msg = ''.join(ABC[x] for x in dec)
                text.append(msg)
                back = literal([ABC.index(c) for c in msg],other[f,-k,r])
                assert back==seq
                if not i:
                    frame = [raw[j][0],66]+[chart[x] for x in back]
                    sites,rows = physical[j]
                    assert frame==raw[j] and render_pupils(frame,list(map(len,rows)),sites)==rows
            row[tag(m)] = score(text)
            if not i:
                outputs.setdefault(tuple(text),[]).append(tag(m))
            elif row[tag(m)]>best:
                best = row[tag(m)]
                winner = [i,tag(m),text]
        scores.append(row)
    transcripts = [{'settings':labels,'text':body} for body,labels in outputs.items()]
    digest = save(BULK/'read.json',dict(eye=transcripts,null=winner))
    maxima = [max(row.values()) for row in scores]
    result = dict(chart=chart,frames=[s[:2] for s in raw],lengths=list(map(len,packet)),
                  groups=groups,checks=checks,influence=footprints,attempts=attempts,scores=scores,
                  maxima=maxima,tail=sum(v>=maxima[0] for v in maxima)/100,
                  null=winner[:2],transcript_bytes_sha256=digest,seconds=time.perf_counter()-start)
    save(OUT/'trial.json',result)
    print(groups,len(outputs),scores[0],Counter(maxima[1:]),result['tail'],winner[:2],result['seconds'])


if __name__=='__main__':
    main()
