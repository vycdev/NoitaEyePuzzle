"""Reproduce W482 one-exchange menus. Only synthetic inputs."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W482'))
import tree as t
from plant import generate
from local import neighbors

OUT = ROOT/'results/work/W496'
CELLS = range(225)
PANELS = t.load(t.w.REGISTRATION)['panel_order']
count = getattr(int,'bit_count',lambda n:bin(n).count('1'))


def coord(i):
    return [PANELS[i//25],1+i%25]


def packet(index):
    lengths,trie,depths,_ = t.w.load_inputs()
    rune,text = t.w.book_runes('XLVIII')[24+(index if index<12 else index-1400+12)]
    return generate(index,rune,text,lengths,trie,depths)


def physical(base,p):
    rows = []
    for wire in p['wires']:
        deck = p['reset']
        readers = []
        for glyph in wire:
            deck = [deck[j] for j in base]
            x = deck.index(glyph)
            deck[x],deck[0] = deck[0],deck[x]
            assert deck[0] == glyph
            readers.append(x)
        rows.append(readers)
    return rows


def body(rows):
    return bytes(t.flatten(row[1:] for row in rows))


def cohort(index):
    p,key = packet(index)
    base = list(p['menu'][key['index']])
    orig = physical(base,p)
    src = bytes(p['classes'])
    assert t.canonical(body(orig)) == src and t.pairwise(orig,p['depths'])
    assert all(t.legal(base,orig,27))
    assert orig == t.decode(base,p['reset'],p['wires'])
    rows = []
    stages = Counter()
    for b in neighbors(base):
        r = physical(b,p)
        if not t.pair_check(r,p['depths']):
            continue
        stages['pair'] += 1
        size,sites = t.legal(b,r,27)
        if not size:
            continue
        stages['pair_size'] += 1
        if not sites:
            continue
        stages['pair_legal'] += 1
        independent = t.decode(b,p['reset'],p['wires'])
        assert independent == r and t.pairwise(independent,p['depths'])
        value = body(r)
        if t.canonical(value)==src:
            stages['legal'] += 1
        else:
            rows.append(value)
    if index < 12:
        old = t.load(t.OUT/'local.json')['records'][index]
        assert old['rune']==p['rune']
        for name in ('pair','pair_size','pair_legal','legal'):
            assert stages[name]==old['stages'][name]
    print(p['rune'],stages,flush=True)
    return dict(rune=p['rune'],offsets=key['offsets'],stages=stages,D=len(rows),
                index=index),src,body(orig),rows


def masks(src,rows):
    # Seven bit planes encode 83 sites across candidates at each cell.
    full = (1<<len(rows))-1
    cols = [[sum(1<<j for j,x in enumerate(col) if (x>>b)&1)
             for b in range(7)] for col in zip(*rows)]
    out = {}
    for i,j in combinations(CELLS,2):
        neq = 0
        if rows:
            for a,b in zip(cols[i],cols[j]):
                neq |= a^b
        out[i,j] = neq if src[i]==src[j] else full^neq
    assert union(out.values())==full
    return out


def union(values):
    result = 0
    for v in values:
        result |= v
    return result


def killed(m,s):
    return union(m[ij] for ij in combinations(sorted(s),2))


def greedy(m,cells,n):
    remaining = sorted(cells)
    chosen = list(max(combinations(remaining,2),key=lambda ij:count(m[ij])))
    trace = [0,0,count(killed(m,chosen))]
    while len(chosen)<n:
        x = max((x for x in remaining if x not in chosen),
                key=lambda x:count(killed(m,chosen+[x])))
        chosen.append(x)
        trace.append(count(killed(m,chosen)))
    return chosen,trace


def chart(row,s):
    return t.canonical(row[i] for i in s)


def checks(data,s,m):
    r,src,truth,rows = data
    target = chart(src,s)
    assert chart(truth,s)==target
    signature = tuple(truth[i]==truth[j] for i,j in combinations(s,2))
    wrong = Counter()
    for k,(i,j) in enumerate(combinations(range(len(s)),2)):
        flip = list(signature)
        flip[k] = not flip[k]
        assert tuple(flip)!=signature
        a = list(target)
        a[i],a[j] = a[j],a[i]
        alt = t.canonical(a)
        if alt!=target:
            assert alt!=chart(truth,s)
            wrong[alt]+=1
    observed = Counter(chart(row,s) for row in rows)
    hit = len(rows)-observed[target]
    assert hit==count(killed(m,s))
    r.update(kills=hit,chart=list(target),flips=len(signature),changed=len(wrong),
             wrong_hits=sum(observed[key] for key in wrong))
    small = sorted(Random(496000+48200+r['index']).sample(CELLS,8))
    _,g = greedy(m,small,8)
    opt = []
    # Collapse identical projected partitions before direct exhaustive scoring.
    patterns = Counter(chart(row,small) for row in rows)
    for k in range(9):
        best = -1
        for js in combinations(range(8),k):
            sub = [small[i] for i in js]
            want = chart(src,sub)
            score = sum(n for pat,n in patterns.items() if chart(pat,js)!=want)
            assert score==count(killed(m,sub))
            best = max(best,score)
        assert best>=g[k]
        opt.append(best)
    r.update(reduction=small,optimal=opt,greedy=g)


def main(train):
    start = perf_counter()
    freeze = OUT/'train.json'
    if train:
        indices = range(12)
    else:
        s = t.load(freeze)['selected']
        # Fresh W447 ids 49600..49611, chapter number is set separately.
        indices = range(1400,1412)
    combined = Counter()
    data = []
    for index in indices:
        sample = cohort(index)
        r,src,truth,rows = sample
        m = masks(src,rows)
        for key,mask in m.items():
            combined[key] = (combined[key]<<len(rows))|mask
        data.append(sample)
        if not train:
            checks(sample,s,m)
    out = {}
    if train:
        s,trace = greedy(combined,CELLS,12)
        out.update(trace=trace)
        for sample in data:
            checks(sample,s,masks(sample[1],sample[3]))
    else:
        rng = Random(496)
        sizes = Counter(i//25 for i in s)
        nulls = []
        for _ in range(999):
            alt = sum((rng.sample(range(25*j,25*j+25),sizes[j]) for j in range(9)),[])
            nulls.append(count(killed(combined,alt)))
        out.update(nulls=nulls,train_digest=t.digest(freeze))
    records = [d[0] for d in data]
    total = sum(r['D'] for r in records)
    hit = sum(r['kills'] for r in records)
    assert hit==count(killed(combined,s))
    out.update(selected=s,coordinates=list(map(coord,s)),records=records,D=total,kills=hit,
               seconds=perf_counter()-start,utc=t.w.utc())
    if not train:
        good = sum(r['D']>0 and 10*r['kills']>=9*r['D'] for r in records)
        p = (1+sum(x>=hit for x in nulls))/1000
        out.update(good=good,p=p,qualified=good>=9 and 10*hit>=9*total and p<=.05)
    t.save(freeze if train else OUT/'test.json',out)
    print({k:v for k,v in out.items() if k not in ('records','nulls')})


if __name__=='__main__':
    assert sys.argv[1] in ('train','test')
    main(sys.argv[1]=='train')
