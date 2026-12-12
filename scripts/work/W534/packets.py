"""Fresh W510 packets. Run from repository root with python3 -B."""
import hashlib
import json
import random
import sys
import time
from pathlib import Path
from collections import Counter

sys.path.append('scripts/work/W510')
from unknown import design
from moments import parameters
from screen import L, LANG, emit, source, REG

OUT = Path('results/work/W534')
BULK = Path('generated/work_W534')
ARMS = ('scaled', 'packet')


def rng(tag, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W534|{tag}|{i}'.encode()).digest(), 'big'))


def save(name, value):
    (OUT/(name+'.json')).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def bins(wire):
    counts = [0]*83
    for v in wire:
        counts[v] += 1
    return tuple(counts.count(k) for k in range(1,5)) + (sum(n>=5 for n in counts),)


def collect(lang, tag, arm, texts, par, size, labels=None):
    digest = hashlib.sha256()
    audit = Counter()
    accepted = []
    runos = Counter()
    for i in range(10000):
        r = rng(tag,i)
        state = r.getstate()
        chapter = r.randrange(len(texts))
        r.setstate(state)
        words,banks = design(r,texts,arm,par)
        assert None not in banks
        wires = [emit(r,w,b) for w,b in zip(words,banks)]
        blob = b''.join(wires)
        digest.update(blob)
        if len(set(blob)) < 83:
            continue
        accepted.append(blob)
        if labels is not None:
            labels.append(chapter)
        runos[chapter] += 1
        freq = Counter(''.join(words))
        for w,b in zip(words,banks):
            f = Counter(w)
            base = {c:min(5,max(1,(f[c]+2)//3 if arm=='scaled' else
                                (len(w)*freq[c]+3*sum(L)-1)//(3*sum(L)))) for c in b}
            assert sum(base.values())<=83
            repair = {c:max(base[c],1+int(c+c in w)) for c in b}
            assert b==repair
            audit.update(promotions=sum(b.values())-sum(base.values()), seats=sum(b.values()),
                         unused_letters=sum(v for c,v in b.items() if not f[c]))
        if len(accepted)==size:
            data = b''.join(accepted)
            (BULK/tag).write_bytes(data)
            return dict(attempts=i+1, accepted=size, all_sha256=digest.hexdigest(),
                        sha256=hashlib.sha256(data).hexdigest(), bytes=len(data),
                        runos=[runos[j] for j in range(len(texts))], audit=audit)
    raise RuntimeError(tag+' cap')


def load(tag,manifest='generation'):
    data = (BULK/tag).read_bytes()
    receipt = json.loads((OUT/(manifest+'.json')).read_text())['cells'][tag]
    assert hashlib.sha256(data).hexdigest()==receipt['sha256']
    stream = iter(data)
    return [[bytes(next(stream) for _ in range(n)) for n in L] for _ in range(receipt['accepted'])]


def main():
    start = time.perf_counter()
    BULK.mkdir(parents=True,exist_ok=True)
    cells = {}
    pins = {str(REG):hashlib.sha256(REG.read_bytes()).hexdigest()}
    for lang in LANG:
        texts,par = parameters(lang)
        pins[lang] = source(lang)[2]
        for split,block,size in [('train',texts[:14],512),('test',texts[14:],256)]:
            for arm in ARMS:
                tag = '-'.join([lang,split,arm])
                cells[tag] = collect(lang,tag,arm,block,par,size)
                print(tag,cells[tag]['attempts'],flush=True)
    save('generation',dict(cells=cells,inputs=pins,python=sys.version,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
