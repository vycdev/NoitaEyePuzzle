"""Blocked, same-runo remix test with the full coverage filter on both arrangements."""
import hashlib
import json
import sys
import time
from collections import Counter
from itertools import product
from packets import ARMS, OUT, LANG, L, bins, design, emit, parameters, rng, save
from profiles import profile
from strata import budgets
from audit import allocate

UNIT = 10**12
CENTER = UNIT//400
SOURCES = ('natural','projected')


def proposal(text,par,source,arm,r):
    if source=='projected':
        words,banks = design(r,[text],arm,par)
    else:
        words = []
        for n in L:
            start = r.randrange(len(text)-n+1)
            words.append(text[start:start+n])
        ref = 'expected' if arm=='packet' else 'scaled'
        freq = Counter(''.join(words))
        banks = [budgets(w,ref,freq,par[1]) for w in words]
        assert banks==[allocate(w,ref,freq,par[1],None) for w in words]
    return [emit(r,w,b) for w,b in zip(words,banks)]


def entry(wire):
    freq = Counter(min(5,k) for k in Counter(wire).values())
    row = bins(wire)
    assert row==tuple(freq[k] for k in range(1,6))
    return wire,row,sum(1<<x for x in set(wire))


def measure(p):
    wires,rows,masks = zip(*p)
    mask = 0
    for m in masks:
        mask |= m
    ok = len(set(b''.join(wires)))==83
    assert ok==(mask==2**83-1)
    trace = sum(profile(rows)[45:50])
    # Sum_i<j ||x_i-x_j||² = n * sum_i ||x_i-mean||².
    frac = [[y/n for y in row] for row,n in zip(rows,L)]
    alt = sum(sum((x-y)**2 for x,y in zip(row,prev)) for i,row in enumerate(frac)
              for prev in frac[:i])/72
    assert abs(trace-alt)<1e-14
    return ok,CENTER-round(UNIT*trace)


def block(packets):
    mix = [[packets[(j-i)%9][j] for j in range(9)] for i in range(9)]
    assert all(mix[(j-i)%9][j] is packets[i][j] for i in range(9) for j in range(9))
    out = []
    for group in (packets,mix):
        vals = [measure(p) for p in group]
        out.extend([sum(ok for ok,_ in vals),sum(x for ok,x in vals if ok),sum(x for _,x in vals)])
    return out


def flips(diff,tag):
    """Chunk signs into bytes. Each table lists all 256 signed sums of eight blocks."""
    assert len(diff)%8==0
    tables = []
    for i in range(0,len(diff),8):
        tab = [0]
        for x in diff[i:i+8]:
            tab = [v-x for v in tab]+[v+x for v in tab]
        tables.append(tab)
    ref = sum(diff)
    exceed = 0
    for i in range(9999):
        bits = rng(tag,i).getrandbits(len(diff)).to_bytes(len(tables),'little')
        val = sum(t[b] for t,b in zip(tables,bits))
        if i<10:
            assert val==sum(x if bits[j//8] & (1<<(j%8)) else -x for j,x in enumerate(diff))
        exceed += val>=ref
    return (exceed+1)/10000


def run(lang):
    start = time.perf_counter()
    texts,par = parameters(lang)
    results = {}
    for source,arm in product(SOURCES,ARMS):
        tag = f'{lang}-association-{source}-{arm}'
        path = OUT/(tag+'.json')
        raw = []
        h = hashlib.sha256()
        for chapter,text in enumerate(texts[14:],31):
            for b in range(300):
                group = []
                for i in range(9):
                    wires = proposal(text,par,source,arm,rng(tag+'-'+str(chapter),9*b+i))
                    h.update(b''.join(wires))
                    group.append(list(map(entry,wires)))
                raw.append(block(group))
            print(tag,chapter,round(time.perf_counter()-start,2),flush=True)
        path.write_text(json.dumps(raw,separators=(',',':'))+'\n')
        n,s,a,m,t,b = map(sum,zip(*raw))
        p = flips([r[1]-r[4] for r in raw],tag+'-flips')
        results[tag] = dict(sha256=h.hexdigest(),accepted=[n,m],trace=[(CENTER-s/n)/UNIT,(CENTER-t/m)/UNIT],
                            delta=(s-t)/54000/UNIT,unfiltered=(a-b)/54000/UNIT,p=p)
        print(tag,results[tag],flush=True)
    save('association-'+lang,dict(results=results,seconds=time.perf_counter()-start))


def combine():
    rows = {}
    for lang in LANG:
        rows.update(json.loads((OUT/('association-'+lang+'.json')).read_text())['results'])
    assert len(rows)==8
    adj = 0.
    for i,k in enumerate(sorted(rows,key=lambda key:rows[key]['p'])):
        adj = min(1.,max(adj,(8-i)*rows[k]['p']))
        rows[k]['holm'] = adj
        print(k,rows[k]['p'],adj)
    save('association',rows)


if __name__=='__main__':
    if sys.argv[1]=='combine':
        combine()
    else:
        run(sys.argv[1])
