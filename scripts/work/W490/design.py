"""Commands from repo root. Keep generator answers in memory only at grading."""
import hashlib
import json
import random
import re
import string
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

import judge

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'W363'))
import corpus

G = Path('generated/work_W490')
R = Path('results/work/W490')
ALPHA = dict(EN=string.ascii_lowercase+' ', FI=string.ascii_lowercase+'äöå ')
N = 1027


def rng(*args):
    return random.Random(':'.join(map(str, ('W490',)+args)))


def pin(path):
    return [path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest()]


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, ensure_ascii=False)+'\n')


def books(lang):
    return [re.sub('[^'+ALPHA[lang][:-1]+']+', ' ', s.lower()).strip()
            for s in corpus.sections(lang, corpus.book_bytes(lang)).values()]


def draw(rows, n, r):
    starts = [(i,j) for i,s in enumerate(rows)
              for j in range(len(s)-N+1) if j==0 or s[j-1]==' ']
    return r.sample(starts, n)


def pilot():
    doc = Path('notes/SALAD_JUDGE_20261105.md').read_text()
    out = {}
    for a in ('A27','A30'):
        block = doc.split('### '+a+' v5\n')[1].split('\n#')[0]
        counts = {key:int(n) for key,n in re.findall(
            r'\| 1027 \| (P|S2|S3) \| (\d+)/32 \|',block)}
        p = counts['P']
        for k in ('S2','S3'):
            q = counts[k]
            ppv = {}
            for m in (2,10,100,1000):
                t = Fraction(p,32*m)
                f = Fraction(q,32)*(1-Fraction(1,m))
                assert t/(t+f)==Fraction(p,p+q*(m-1))
                ppv[m] = float(t/(t+f))
            out[a+k] = dict(p=p,q=q,ppv=ppv,half=q/(p+q),tenth=q/(9*p+q))
    save(R/'pilot.json',out)


def freeze():
    pilot()
    models, summary = {}, {}
    for lang, alphabet in ALPHA.items():
        rows = books(lang)
        model = judge.fit(rows[:20],len(alphabet))
        cal = rows[20:30]
        starts = draw(cal,100,rng('primary',lang,'cal'))
        scores = sorted(judge.score(model,cal[i][j:j+N]) for i,j in starts)
        model['floor'] = .1*scores[9]+.9*scores[10]
        models[lang] = model
        summary[lang] = dict(floor=model['floor'],grams=len(model['logs']),
                             cells=[len(x) for x in rows],starts=starts,scores=scores)
    save(G/'table.json',models)
    summary['table'] = pin(G/'table.json')
    summary['judge'] = pin(HERE/'judge.py')
    summary['design'] = pin(HERE/'design.py')
    save(R/'freeze.json',summary)
    print({k:m['floor'] for k,m in models.items()})


class Chain:
    def __init__(self, rows, order):
        self.depth = order-1
        self.pool = []
        self.edges = defaultdict(list)
        for row in rows:
            words = row.split()
            for j,w in enumerate(words):
                self.pool.append(words[j:j+self.depth])
                if j>=self.depth:
                    self.edges[tuple(words[j-self.depth:j])].append(w)

    def sample(self,r):
        out = []
        length = -1
        restarts = 0
        while length<N:
            seed = r.choice(self.pool)
            out.extend(seed)
            length += sum(len(w)+1 for w in seed)
            if len(seed)==self.depth:
                while length<N:
                    options = self.edges.get(tuple(out[-self.depth:]))
                    if not options:
                        break
                    word = r.choice(options)
                    out.append(word)
                    length += len(word)+1
            restarts += int(length<N)
        return ' '.join(out)[:N],restarts


def packets(stage='primary', count=32, width=100, sizes=(10,100)):
    for lang in ALPHA:
        rows = books(lang)[30:]
        for order in (2,3):
            chain = Chain(rows,order)
            cell = lang+str(order)
            roots = draw(rows,count,rng(stage,cell,'roots'))
            for b,(i,j) in enumerate(roots):
                plant = rows[i][j:j+N]
                r = rng(stage,cell,b,'chain')
                fake, restarts = zip(*(chain.sample(r) for _ in range(width)))
                slot = rng(stage,cell,b,'slot').randrange(min(sizes))
                for size in sizes:
                    for mixed in (False,True):
                        ix = list(range(size))
                        s = rng(stage,cell,b,size,mixed,'shuffle')
                        s.shuffle(ix)
                        ticket = '%032x'%s.getrandbits(128)
                        candidates = [plant if mixed and k==slot else fake[k] for k in ix]
                        yield ([ticket,lang,candidates],
                               (cell,b,size,mixed,ix,slot,i,j,restarts))


def send():
    fixed = json.loads((R/'freeze.json').read_text())
    assert fixed['judge']==pin(HERE/'judge.py') and fixed['design']==pin(HERE/'design.py')
    assert fixed['table']==pin(G/'table.json')
    for packet,_ in packets():
        print(json.dumps(packet))


if __name__=='__main__':
    if sys.argv[1]=='freeze':
        freeze()
    elif sys.argv[1]=='send':
        send()
    elif sys.argv[1]=='seal':
        path = G/'blind.jsonl'
        assert len(path.read_text().splitlines())==512
        save(R/'seal.json',pin(path))
