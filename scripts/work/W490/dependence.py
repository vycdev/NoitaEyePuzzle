"""Generate structured search menus with the original judge, no fitted features."""
from array import array
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from design import G,R,Chain,books,rng,judge,pin,save

LAWS = ('Pool','Branch','Rune')
NC = 512
NE = 1024
BASE = 'dependence'
HERE = Path(__file__).resolve().parent


def cuts(cell,law,cal,floor):
    path = G/(cell+'.bin')
    assert pin(path)==json.loads((R/(cell+'.json')).read_text())['pin']
    bank = array('d',path.read_bytes())
    assert len(bank)==200000 and len(cal)==NC
    def threshold(q):
        return bank[-int(q*(len(bank)+1))]
    return {'original':floor, 'single':threshold(1/32),
            'independent':threshold(1-(31/32)**.01),
            'matched':sorted(cal)[-16]}


def seedmap(chain):
    options = defaultdict(list)
    for seed in chain.pool:
        options[seed[0]].append(seed)
    return options


def walk(chain,r,limit,state=(),continuations=None):
    if state:
        prefix,context = state
        words = [prefix]
        length = len(prefix)
        if chain.depth==2 and len(context)==1:
            # At truncation only the first of a restart pair was visible.
            # Draw its second (or a dead end) conditional on that first word.
            seed = r.choice(continuations[context[0]])
            if len(seed)==2:
                words.append(seed[1])
                length += 1+len(seed[1])
                context = tuple(seed)
            else:
                context = ()
    else:
        words = []
        context = ()
        length = -1
    while length<limit:
        nxt = chain.edges.get(context)
        if nxt:
            w = r.choice(nxt)
            context = context[1:]+(w,)
            words.append(w)
            length += len(w)+1
        else:
            seed = r.choice(chain.pool)
            context = ()
            for w in seed:
                words.append(w)
                length += len(w)+1
                context += (w,)
                if length>=limit:
                    break
            # A terminal singleton can be at the stopping time too. Only
            # its first word is conditioned on, not the sampled offset.
    return ' '.join(words),context


def fake_list(law,chain,r,options):
    if law=='Branch':
        state = walk(chain,r,770)
        assert 770<=len(state[0])<1027
        return [walk(chain,r,1027,state,options)[0][:1027] for _ in range(100)]
    return [chain.sample(r)[0] for _ in range(100)]


def perm(cell,law,stage,i):
    a = list(range(101 if stage=='eval' else 100))
    rng(BASE,cell,law,stage,i,'perm').shuffle(a)
    return a


def vector(model,strings):
    return [judge.score(model,x) for x in strings]


def generate(cell):
    tic = time.monotonic()
    lang,k = cell[:2],int(cell[2])
    fixed = json.loads((R/'freeze.json').read_text())
    assert pin(G/'table.json')==fixed['table'] and pin(HERE/'judge.py')==fixed['judge']
    model = json.loads((G/'table.json').read_text())[lang]
    rows = books(lang)[30:]
    starts = [(i,j) for i,s in enumerate(rows)
              for j in range(len(s)-1026) if j==0 or s[j-1]==' ']
    pool = Chain(rows,k)
    local = [Chain([x],k) for x in rows]
    options = seedmap(pool)
    passage_prefixes = {s[j:j+48] for s in rows
                        for j in range(len(s)-1026) if j==0 or s[j-1]==' '}
    joined = '\n'.join(rows)
    for stage,n in [('cal',NC),('eval',NE)]:
        path = G/(cell+'_'+stage+'.bin')
        log = {}
        with path.open('wb') as f:
            for law in LAWS:
                peaks = []
                hits = 0
                duplicates = 0
                for i in range(n):
                    a,b = rng(BASE,cell,stage,i,'root').choice(starts)
                    r = rng(BASE,cell,law,stage,i,'chains')
                    xs = fake_list(law,local[a] if law=='Rune' else pool,r,options)
                    hits += sum(x[:48] in passage_prefixes and x in joined for x in xs)
                    duplicates += 100-len(set(xs))
                    if stage=='eval':
                        xs.append(rows[a][b:b+1027])
                    order = perm(cell,law,stage,i)
                    v = vector(model,[xs[j] for j in order])
                    if stage=='cal':
                        peaks.append(max(v))
                    array('d',v).tofile(f)
                    if stage=='eval':
                        # Opaque equivalence class per string to grade exact
                        # matches among duplicate candidates after the seal.
                        group = {}
                        f.write(bytes(group.setdefault(xs[j],h) for h,j in enumerate(order)))
                log[law] = dict(copies=hits,duplicates=duplicates)
                if stage=='cal':
                    log[law]['cuts'] = cuts(cell,law,peaks,model['floor'])
                print(cell,stage,law,round(time.monotonic()-tic,2),flush=True)
        log['pin'] = pin(path)
        log['code'] = pin(Path(__file__))
        save(R/(cell+'_'+stage+'.json'),log)


if __name__=='__main__':
    for c in sys.argv[1:]:
        generate(c)
