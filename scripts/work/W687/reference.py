"""Fresh empirical source draws and lower reference tails, separate from detection."""
from collections import Counter
import json
from random import Random
import sys
import time
import primary as p
import source as s

SIZES = (8,12,16,24,32)
LANGS = ('EN','FI')


def extra_seeds():
    master = Random(687)
    assert [master.getrandbits(128) for _ in range(129)] == s.seeds()
    return [master.getrandbits(128) for _ in range(4)]


def sources(lang):
    rng = Random(extra_seeds()[2+LANGS.index(lang)])
    records, texts = [], []
    for i in range(64):
        label = f'W687/outer/{lang}/{i}/{rng.getrandbits(128)}'
        text,info = s.draw(lang,label,(0,3)[i%2])
        records.append(dict(label=label,**info))
        texts.append(text)
    assert len({tuple(map(tuple,t)) for t in texts}) == 64
    return rng, records, texts


def build():
    t0 = time.perf_counter()
    for lang in LANGS:
        _, records, texts = sources(lang)
        # Temporary normalized texts only. The compact record stores provenance.
        path = s.TEMP/f'{lang}.json'
        path.write_text(json.dumps(texts,separators=(',',':')))
        p.write('outer_'+lang,dict(records=records,sha256=s.digest(path),bytes=path.stat().st_size,
                                   source=s.digest('scripts/work/W687/source.py')))
        print(lang,max(r['branches'] for r in records),time.perf_counter()-t0,flush=True)
    p.write('build',dict(seconds=time.perf_counter()-t0))


def get_sources(lang):
    rng = Random(extra_seeds()[2+LANGS.index(lang)])
    info = s.read(s.OUT/f'outer_{lang}.json')
    path = s.TEMP/f'{lang}.json'
    assert s.digest(path)==info['sha256']
    assert info['source']==s.digest('scripts/work/W687/source.py')
    for i,r in enumerate(info['records']):
        assert r['label']==f'W687/outer/{lang}/{i}/{rng.getrandbits(128)}'
    return rng,s.read(path)


def reference():
    t0 = time.perf_counter()
    cells = {}
    for lang in LANGS:
        rng,texts = get_sources(lang)
        hist = {size:Counter() for size in SIZES}
        for i in range(1023):
            text = texts[rng.randrange(64)]
            label = f'W687/keys/{lang}/{i}/{rng.getrandbits(128)}'
            advance = rng.randrange(1,83)
            cache = s.TEMP/f'reference-{lang}-{i}.json'
            if cache.exists():
                old=s.read(cache)
                assert old['label']==label
                for size in SIZES:
                    hist[size][old['scores'][str(size)]] += 1
                continue
            readers, scores = None,{}
            for size in SIZES:
                key,_ = s.make_key(f'SEP{size}',label,lambda:None)
                if readers is None:
                    readers=key['readers']
                assert readers==key['readers']
                a = s.packet(p.D,advance,key,size,text)
                score, = p.checked(p.frame(a),[p.D])
                hist[size][score] += 1
                scores[size]=score
                if i < 32:
                    b = s.packet(p.SHORT,advance,key,size,text)
                    rename = dict(zip(p.D,p.SHORT))
                    assert all([rename[c] for c in r]==t for r,t in zip(a,b))
                    assert p.checked(p.frame(b),[p.SHORT])==[score]
            cache.write_text(json.dumps(dict(label=label,scores=scores)))
            if (i+1)%128==0:
                print(lang,i+1,time.perf_counter()-t0,flush=True)
        for size in SIZES:
            cells[lang+str(size)] = dict(sorted(hist[size].items()))
        p.write('reference_'+lang,dict(hist={size:hist[size] for size in SIZES}))
    p.write('reference',dict(hist=cells,seconds=time.perf_counter()-t0))


def evaluate():
    p.require_calibration()
    observed = s.read(s.OUT/'eye.json')['stats']
    ref = s.read(s.OUT/'reference.json')['hist']
    lower = {}
    running = 0
    unions = {}
    for size in SIZES:
        for lang in LANGS:
            name = lang+str(size)
            scores = sorted(int(k) for k,n in ref[name].items() for _ in range(n))
            assert len(scores)==1023
            nums = {k:1+sum(x<=row['score'] for x in scores) for k,row in observed.items()}
            lower[name] = dict(min=scores[0],q01=scores[10],median=scores[511],max=scores[-1],
                               numerator=nums)
            running = max(running,max(nums.values()))
        if size>=16:
            unions[size]=running
    p.write('lower',dict(cells=lower,nested_max_numerators=unions,denominator=1024))
    print(lower,unions)


if __name__ == '__main__':
    assert __debug__
    {'build':build,'reference':reference,'evaluate':evaluate}[sys.argv[1]]()
