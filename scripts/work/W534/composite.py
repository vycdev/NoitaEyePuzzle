"""Specificity against three negative laws. Run per language, then with replay."""
import hashlib
import json
import struct
import sys
import time
from collections import Counter
from statistics import fmean
from packets import OUT, BULK, rng, save, parameters, L, bins, design, emit
from balanced import TYPES, apportion
from verify_balanced import seats
from rebuild import draw, read_book, allocate
from gaussian import fit
from profiles import profile
from check import independent, verifier

MODES = ('means','covariance','tail')


def features(wires):
    rows = []
    for wire in wires:
        counts = [0]*83
        for symbol in wire:
            counts[symbol] += 1
        rows.append([counts.count(k)/len(wire) for k in range(1,9)]+[sum(v>8 for v in counts)/len(wire)])
    tail = [sum(col)/9 for col in zip(*rows)]
    means = tail[:4]+[sum(tail[4:])]
    return means,means+profile(list(map(bins,wires)))[45:],tail


def recount(blob):
    wire_rows = []
    long_rows = []
    for n in L:
        w,blob = blob[:n],blob[n:]
        counts = Counter(w).values()
        wire_rows.append([sum(min(5,x)==i for x in counts)/n for i in range(1,6)])
        long_rows.append([sum(min(9,x)==i for x in counts)/n for i in range(1,10)])
    assert not blob
    means = list(map(fmean,zip(*wire_rows)))
    return means,means+independent(wire_rows)[45:],list(map(fmean,zip(*long_rows)))


def sample(tag,texts,par,size,replay):
    arm = tag.split('-')[-1]
    h = hashlib.sha256()
    values = []
    if replay:
        rule = {'apportioned':seats,'matched':lambda w,p,abc:allocate(w,'ranked',p,abc,None)}.get(arm)
    for i in range(10000):
        if replay:
            blob = draw(tag,i,texts,par[0],par[1],rule)
        else:
            r = rng(tag,i)
            words,banks = design(r,texts,'scaled' if arm=='apportioned' else arm,par)
            if arm=='apportioned':
                freq = Counter(''.join(words))
                banks = [apportion(w,freq,sum(b.values())) for w,b in zip(words,banks)]
            wires = [emit(r,w,b) for w,b in zip(words,banks)]
            blob = b''.join(wires)
        h.update(blob)
        if (all(x in blob for x in range(83)) if replay else len(set(blob))==83):
            values.append(recount(blob) if replay else features(wires))
        if len(values)==size:
            print(tag,i+1,flush=True)
            return list(map(list,zip(*values))),dict(attempts=i+1,accepted=size,sha256=h.hexdigest())
    raise RuntimeError(tag+' cap')


def summarize(cal,test,replay):
    if replay:
        cuts = [sorted(g,reverse=True)[102] for g in cal]
        calls = [len(g)-sum(x<=max(cuts) for x in g) for g in test]
    else:
        cuts = [sorted(g)[3993] for g in cal]
        calls = [sum(x>max(cuts) for x in g) for g in test]
    low = max(sorted(g)[-205] for g in test[1:])
    high = sorted(test[0])[-3277]
    detections = sum(x>low for x in test[0])
    errors = max(sum(y>=high for y in g) for g in test[1:])
    assert (detections>=3277)==(errors<=204)==(low<high)
    return dict(cuts=cuts,calls=calls,threshold=max(cuts),interval=[low,high],
                frontier=[detections,errors],gap=min(abs(x-max(cuts)) for g in test for x in g))


def run(lang,replay):
    start = time.perf_counter()
    name = 'composite-'+lang
    if replay:
        texts,freq = read_book(lang)
        par = freq,sorted(set(''.join(texts)) | set(freq))
        expected = json.loads((OUT/(name+'.json')).read_text())
    else:
        texts,par = parameters(lang)
    cells = {}
    groups = {}
    for split in ('fit','cal','test'):
        block = texts[14:] if split=='test' else texts[:14]
        groups[split] = []
        for arm in (TYPES[1:] if split=='cal' else TYPES):
            tag = f'{lang}-composite-{split}-{arm}'
            group,cells[tag] = sample(tag,block,par,2048 if split=='fit' else 4096,replay)
            if replay:
                assert cells[tag]==expected['cells'][tag]
            groups[split].append(group)
    result = {}
    for i,mode in enumerate(MODES):
        train = [g[i] for g in groups['fit']]
        score = verifier(train) if replay else fit(train)[0]
        cal,test = [[[score(x) for x in g[i]] for g in groups[s]] for s in ('cal','test')]
        info = result[mode] = summarize(cal,test,replay)
        values = sum(cal+test,[])
        path = BULK/(name+'-'+mode+'.bin')
        fmt = '<%dd'%len(values)
        if replay:
            a = expected['results'][mode]
            data = path.read_bytes()
            assert hashlib.sha256(data).hexdigest()==a['sha256']
            ref = struct.unpack(fmt,data)
            err = max(abs(x-y) for x,y in zip(values,ref))
            assert err<1e-7 and info['gap']>1e-7
            assert info['calls']==a['calls'] and info['frontier']==a['frontier']
            assert all((x>info['threshold'])==(y>a['threshold']) for x,y in zip(values[3*4096:],ref[3*4096:]))
            info['max_error'] = err
        else:
            data = struct.pack(fmt,*values)
            path.write_bytes(data)
            info.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        print(lang,mode,info,flush=True)
    save(name+('-replay' if replay else ''),dict(cells=cells,results=result,seconds=time.perf_counter()-start))


if __name__=='__main__':
    run(sys.argv[1],'replay' in sys.argv)
