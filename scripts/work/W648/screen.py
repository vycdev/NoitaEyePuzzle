"""W648. Run at repository root with python3 -B scripts/work/W648/screen.py."""
from collections import Counter
import hashlib, itertools, json, re, sys, time, unicodedata
from pathlib import Path

sys.path.insert(0, 'scripts')
from work.W625.screen import physical

OUT = Path('results/work/W648')
K = Path('data/reference_texts/kalevala_finnish_pg7000.txt')
PANELS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
V = 'AEIOUYÄÖÅ'
ANCHOR = 'LUKI SYNNYT SYITÄ MYÖTEN'


def verse():
    rows = []
    section = 0
    for i, line in enumerate(K.read_text(encoding='utf-8-sig').splitlines(), 1):
        if (len(line)-len(line.lstrip(' ')) in (2,3,4) and line.strip().endswith(' runo')
                and len(line.split())==2 and line.split()[0].istitle()):
            section += 1
        elif section == 8:
            words = re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC',line).upper())
            if words:
                rows.append((i,words))
    assert section == 50
    assert [i for i,w in rows if ' '.join(w)==ANCHOR] == [2985]
    return rows


def encode(words, compact):
    lines = [''.join(c for w in line for j,c in enumerate(w)
                     if not compact or j in (0,len(w)-1) or c not in V) for line in words]
    seq = tuple(c.lower() if j%2 else c for c,g in itertools.groupby(''.join(lines))
                for j,_ in enumerate(g))
    return lines,seq


def code(x):
    first = {}
    return bytes(first.setdefault(c,i) for i,c in enumerate(x))


def pair(x,y):
    # Return length before the earliest inconsistent pair, and its earlier cell.
    for j in range(1,len(x)):
        for i in range(j):
            if (x[i]==x[j]) != (y[i]==y[j]):
                return j,i
    return len(x),None


def compare(x, xc, y, yc):
    k = next((i for i,(a,b) in enumerate(zip(xc,yc)) if a!=b),len(x))
    j,i = pair(x,y)
    assert k==j
    return j,i


def plants(seq):
    result = []
    for r in range(6):
        w = bytes(10+i for i in code(seq))
        j = next(j for j in reversed(range(len(w))) if w[j] in w[:j])
        a = (0,7,14)[r%3]
        pad = bytes(range(14))
        for bad in (False,True):
            t = w[:j]+bytes([81])+w[j+1:] if bad else w
            row = pad[:a]+t+pad[a:]
            if r>=3:
                row = bytes(82-b for b in row)
            assert all(u!=v for u,v in zip(bytes([66])+row,row))
            p = row[a:a+len(w)]
            k,i = compare(seq,code(seq),p,code(p))
            assert k==(j if bad else len(seq))
        result.append([a+1,j])
    return result


def source():
    rows = verse()
    for pos,(n,_) in enumerate(rows[:-2]):
        for compact in (False,True):
            words = [w for _,w in rows[pos:pos+3]]
            lines,x = encode(words,compact)
            bound = set(x[:len(lines[0])])
            later = [j for j in range(len(lines[0]),len(x)) if x[j] in bound]
            yield dict(file=n,verse=pos+1,form='short' if compact else 'full',
                       lines=lines,tokens=''.join(x),forecast=later,
                       distinct=len({x[j] for j in later}))


def run():
    start = time.perf_counter()
    templates = list(source())
    targets = [t for t in templates if t['file'] in (2984,2985)]
    for t in targets:
        t['plants'] = plants(t['tokens'])
    rows,chart,raw,_ = physical()
    assert sum(map(len,rows))==1018
    cache = {}
    hits = []
    rival = []
    for t in templates:
        x = t['tokens']
        n = len(x)
        xc = code(x)
        if n not in cache:
            cache[n] = [(name,a+1,y[a:a+n],code(y[a:a+n]))
                        for name,y in zip(PANELS,rows) for a in range(len(y)-n+1)]
        h = Counter()
        best = -1
        witnesses = []
        for name,a,y,yc in cache[n]:
            k,i = compare(x,xc,y,yc)
            h[k] += 1
            if k>best:
                best = k
                witnesses = []
            if best==k and t in targets:
                witnesses.append([name,a,i,k,None if i is None else [x[i],x[k],y[i],y[k]]])
            if k==n:
                hits.append(dict(file=t['file'],form=t['form'],panel=name,start=a,
                                 length=n,eligible=len(t['forecast'])>=4))
        t.update(length=n,trials=sum(h.values()),best=best,prefix_counts=dict(sorted(h.items())),
                 ties=witnesses)
        if t not in targets:
            rival.append([t['file'],t['form'],n,len(t['forecast']),sum(h.values()),best,h[n]])
    for hit in hits:
        other = [r for r in hits if r['eligible'] and r['file']!=hit['file']
                 and (r['panel'],r['start'])==(hit['panel'],hit['start'])]
        hit.update(rivals=len(set(r['file'] for r in other)),
                   same_span=len(set(r['file'] for r in other if r['length']==hit['length'])))
    assert not any(h['eligible'] and h['file'] in (2984,2985) for h in hits), 'run nulls'
    inputs = [K,Path('data/derived/messages.json'),Path('data/derived/trigrams.csv')]
    report = dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
                  heads=raw,chart=chart,payload_lengths=list(map(len,rows)),targets=targets,
                  hits=hits,rival_columns='file form length forecasts trials best hits',rivals=rival,
                  elapsed=time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')
    print(len(templates),len(hits),report['elapsed'])
    for t in targets:
        print(t['file'],t['form'],t['lines'],t['tokens'],len(t['forecast']),t['distinct'],
              t['prefix_counts'],len(t['ties']),t['ties'][:2])
    for f in ('full','short'):
        r = [a for a in rival if a[1]==f and a[3]>=4]
        print(f,len(r),sum(a[4] for a in r),Counter(a[5] for a in r),sum(a[6] for a in r))


if __name__=='__main__':
    run()
