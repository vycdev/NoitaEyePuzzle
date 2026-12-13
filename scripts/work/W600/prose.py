"""Fixed prose transfer and legacy Finnish fixture. Run from repository root."""
import hashlib
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'W578'))
import joins as j
import rank578 as d
import train578 as g

OUT = Path('results/work/W600')
SOURCE = Path('data/raw/gutenberg_45046_finnish.txt')
FIX = Path('results/work/W578/train.json')
FI = json.loads(FIX.read_text())['FI']
CUT = FI['cutoffs'][2]
L = j.LENGTHS


def save(name, value):
    body = json.dumps(value, separators=(',', ':'), sort_keys=True, allow_nan=False)+'\n'
    assert len(body.encode()) < 2**20
    (OUT/(name+'.json')).write_text(body)


def seed(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W600|{arm}|{i}'.encode()).digest(),'big'))


def source():
    lines = SOURCE.read_text(encoding='utf-8-sig').splitlines()
    s = '\n'.join(lines[len(lines)//10:9*len(lines)//10])
    norm = unicodedata.normalize('NFC', s).upper().translate(j.base.FOLD)
    v = j.base.Verse(re.findall(r'[^\W\d_]+', norm))
    v.boundaries = set(v.ends)
    return v


def train():
    # Keep bilingual table constructors but do not load or train on English.
    book = j.base.load('FI')
    for v in book.values():
        v.boundaries = set(v.ends)
    empty = type('Empty', (), dict(text='', words=[]))()
    books = {'FI':book, 'EN':dict.fromkeys(book, empty)}
    return book, g.training(books, j.base.train(books))


def fixture(book, tables):
    rows = []
    for phase, count in [('traincal',256), ('traintest',512)]:
        scores = []
        for i in range(count):
            rng = j.rng(phase+'-FI', i)
            r = rng.randint(17,25) if count==256 else rng.randint(26,50)
            _, cuts = draw(book[r], rng)
            packets = [[w for w,a,b in cuts]]
            if count == 512:
                packets += [j.permute(cuts,rng),j.permute(cuts,None),d.blocks(cuts,rng)]
            scores.append([g.scores(p,'FI',tables) for p in packets])
        if count==256:
            thresholds = [j.quantile([p[0][k] for p in scores],.1) for k in range(3)]
            assert thresholds==FI['cutoffs']
        else:
            rows = [sum(v[a][k]>=c for v in scores) for k,c in enumerate(thresholds) for a in range(4)]
            assert rows==FI['counts']
    return dict(counts=rows, cutoffs=thresholds)


def draw(v, rng, quartile=None):
    starts = []
    for n in L:
        m = len(v.text)-n+1
        starts.append(rng.randrange(m) if quartile is None else
                      rng.randrange((m*quartile+3)//4, (m*(quartile+1)+3)//4))
    return starts, [j.cut(v,x,n) for x,n in zip(starts,L)]


def pairs(cuts, rng):
    return d.blocks([(w,a,b-(b-a)%2) for w,a,b in cuts], rng)


def trial(i,v,score,tables):
    rng = seed('main',i)
    x,cuts = draw(v,rng)
    packets = [[w for w,a,b in cuts],j.permute(cuts,rng),pairs(cuts,rng)]
    means = [g.scores(p,'FI',tables)[2] for p in packets]
    vals = list(map(score,packets))
    ref = [score(j.permute(cuts,rng)) for _ in range(199)]
    ranks = [1+sum(r>=s for r in ref) for s in vals]
    sig = hashlib.sha256(str(vals+ref).encode()).hexdigest()
    joins = 1000-sum(max(0,len(u)-3) for w,a,b in cuts for u in w)
    return [x,joins,means,ranks,sig]


def summarize(rows):
    calls = [[int(x>=CUT) for x in a]+[int(r<=10) for r in b] for _,_,a,b,_ in rows]
    def pair(i,k):
        return [sum((c[i],c[k])==p for c in calls) for p in [(1,1),(1,0),(0,1),(0,0)]]
    return dict(n=len(rows), calls=list(map(sum,zip(*calls))),
                GD=[pair(i,3+i) for i in range(3)],
                intact_disrupted=[pair(i,i+a) for i in [0,3] for a in [1,2]])


if __name__=='__main__':
    t = time.monotonic()
    v = source()
    book,tables = train()
    checks = fixture(book,tables)
    print(len(v.text),len(v.words),checks,flush=True)
    score = d.scorer('FI', tables[0]['FI'])
    rows = [trial(i,v,score,tables) for i in range(512)]
    save('packets',rows)
    summary = summarize(rows)
    print(summary)
    by_start = [[summarize([row for row in rows if row[0][k]*4//(len(v.text)-n+1)==q])
                 for q in range(4)] for k,n in enumerate(L)]
    files = [SOURCE,FIX,j.base.SOURCES['FI'],*[Path(m.__file__) for m in (j,d,g,j.base,j.running,
            sys.modules['selector'],sys.modules['model'])]]
    save('primary',dict(letters=len(v.text),tokens=len(v.words),fixture=checks,
                        pins={str(p.relative_to(Path.cwd()) if p.is_absolute() else p):
                              hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                        summary=summary,by_start=by_start,seconds=time.monotonic()-t))
