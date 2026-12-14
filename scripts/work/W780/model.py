"""W780. Use the checked-in W773 code with a local input folder and no installs."""
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import sys
from collections import Counter
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / 'scripts/work'
OUT = ROOT / 'results/work/W780'
TMP = ROOT / 'generated/work_W780'
SRC = TMP / 'src'
INPUT = {
    'deck.json': ROOT / 'results/work/W671/deck.json',
    'messages.json': ROOT / 'data/derived/messages.json',
    'trigrams.csv': ROOT / 'data/derived/trigrams.csv',
    'kal_en.txt': ROOT / 'data/reference_texts/kalevala_english_pg5186.txt',
    'kal_fi.txt': ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt',
    'ATLAS.json': ROOT / 'results/eye_passage_context_atlas_20261029/ATLAS.json',
    **{f+'.py': WORK / w / (f+'.py') for w, f in [
        ('W679','w679'), ('W721','w721lib'), ('W766','w766lib'),
        ('W767','w767lib'), ('W758F','w758flib'), ('W773','w773lib'),
        ('W773','posthoc'), ('W773','posthoc3')]}
}


def save(name, value):
    (OUT / (name+'.json')).write_text(json.dumps(value, indent=1, ensure_ascii=False)+'\n')


def receipt(p):
    data = p.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def setup():
    SRC.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    if not (TMP / ".gitignore").exists():
        (TMP / ".gitignore").write_text("*\n")
    for name, path in INPUT.items():
        data = path.read_bytes()
        if name == 'w721lib.py':
            # W767.init uses only decks(), which has no numpy dependency.
            assert data.count(b'import numpy as np') == 1
            data = data.replace(b'import numpy as np', b'# unused for shuffle/decks')
        (SRC / name).write_bytes(data)


if __name__ == '__main__':
    setup()
os.environ['W773_SRC'] = str(SRC)
sys.path.insert(0, str(SRC))
import w773lib as L
from posthoc import nc_key

W = L.W7
D = L.D
CELLS = list(itertools.product(('P', 'one', 'five'), ('EN', 'FI'), (50, 75, 100)))
NAMES = ['R', 'S2', 'S3', 'S4x9', 'S5sx18', 'S6', 'M']
LIMITS = (4, 4, 4, 1)


def stream(*parts):
    return random.Random('780/' + '/'.join(map(str, parts)))


def header():
    dk = json.loads(INPUT['deck.json'].read_text())
    b = list(range(83))
    state = 234899046
    stops = {}
    for step, i in enumerate(range(82,-1,-1), 1):
        state = (state*16807) % 2147483647
        # nearest integer via exact remainder test
        j, rem = divmod(state*i, 2147483647)
        j += 2*rem > 2147483647
        if i:
            assert (state,j) == (dk['raw_draws'][step-1],dk['j'][step-1])
        b[i],b[j] = b[j],b[i]
        if step in (9,82,83):
            stops[step] = state
            assert b[74:] == dk['c0_by_id'] == [r[0] for r in L.EYES]
            assert b == (L.G7['D9'] if step==9 else D)
    assert b == dk['deck']
    assert stops == {9:1465118639,82:278659395,83:1914101305}
    recon = {}
    with INPUT['trigrams.csv'].open() as f:
        for x in csv.DictReader(f):
            k = x['message'],int(x['index'])
            assert k not in recon
            recon[k] = int(x['digits_base5'], 5)
            assert recon[k] == int(x['value'])
    assert len(recon)==sum(L.LENS)==1036
    for name, row in zip(L.KEYS,L.EYES):
        assert [recon[name,i] for i in range(len(row))] == row
        assert row[1:3] == [66,5]
    tree = {L.NAMES[p]+'/'+L.NAMES[q]:s for (p,q),s in L.SPRE.items()}
    for group,n in [([0,1,2],24),([6,7,8],20)]:
        assert all(L.SPRE[p,q]==n for p,q in itertools.combinations(group,2))
    assert set(tree.values())=={2,5,9,20,24}
    atlas = json.loads(INPUT['ATLAS.json'].read_text())['rows']
    assert [r['repeat_constraints'] for r in atlas]==L.EYE_RC and len(atlas)==18
    assert all(a+l<=L.LENS[p] and b+l<=L.LENS[q] for _,p,a,q,b,l in L.ATLAS)
    return dict(stops=stops,c0=D[74:],lengths=L.LENS,tree=tree,repeats=L.EYE_RC,
                corpus={k:[len(t),a] for k,(t,a) in L.TEXT.items()})


def edits(m,k):
    first = [(25,k[0]),(33,k[1])]
    last = {'P':[(21,k[2]),(28,1)],'one':[(21,k[2])],
            'five':[(21,4),(28,1),(32,3),(36,2),(41,1)]}[m]
    return {1:first,8:last}


@lru_cache(None)
def plan(m,k):
    changes = edits(m,k)
    uf = L.UF()
    req = L.required_differences()
    if m != 'P':
        req[8].remove((6,32))
    for (p,q),s in L.SPRE.items():
        if (p,q) in [(0,1),(6,8)]:
            s = 49 if p==0 else (31 if m=='P' else 42)
            omit = {t for c,n in changes[q] for t in range(c,c+n)}
        else:
            omit = set()
        for c in range(1,s+1):
            if c not in omit:
                uf.union(L.node(p,c),L.node(q,c))
    for _,p,a,q,b,n in L.ATLAS:
        for t in range(n):
            uf.union(L.node(p,a+t),L.node(q,b+t))
    ids = [[uf.find(L.node(i,c)) for c in range(length)] for i,length in enumerate(L.LENS)]
    if m=='P':
        u,edges = L.build_uf((*k,1),'P')
        assert edges == changes and req==L.REQ
        assert all(u.find(L.node(i,c))==r for i,row in enumerate(ids) for c,r in enumerate(row))
    endpoints = []
    for q,spans in changes.items():
        for c,n in spans:
            for t in sorted({c,c+n-1}):
                endpoints.append((q,t,ids[q][t]))
                if (q-1 if q==1 else 6,t) not in req[q]:
                    req[q].append((0 if q==1 else 6,t))
    for q,tests in req.items():
        for p,c in tests:
            assert ids[p][c]!=ids[q][c], (m,k,p,q,c)
    return ids,changes,req,endpoints


def check_plans():
    summary = {}
    for m in ('P','one','five'):
        ctr = Counter()
        forced = Counter()
        for k in itertools.product(range(1,5),range(1,5),[4] if m=='five' else range(1,5)):
            ids,ch,req,ep = plan(m,k)
            ctr[len({x for row in ids for x in row[1:]})]+=1
            for q,c,r in ep:
                if r//1000<q:
                    forced[f'{L.NAMES[q]}_{c}={L.NAMES[r//1000]}_{r%1000}']+=1
        summary[m] = dict(configurations=sum(ctr.values()),components=ctr,prior_endpoints=forced)
    return summary


def build(rng,lang,m):
    """W773.plaintext with cached components, endpoint tests folded into req."""
    book = L.TEXT[lang][0]
    n = len(book)
    failures = 0
    for attempt in range(200):
        k = (rng.randint(1,4),rng.randint(1,4),4 if m=='five' else rng.randint(1,4))
        ids,changes,req,_ = plan(m,k)
        assigned = {}
        letters = []
        for p,roots in enumerate(ids):
            size = len(roots)-1
            for _ in range(50):
                newly = []
                if p in changes:
                    ref = letters[0 if p==1 else 6]
                    for c,w in changes[p]:
                        while True:
                            st = rng.randrange(n-w)
                            span = book[st:st+w]
                            if span[0]!=ref[c] and span[-1]!=ref[c+w-1]:
                                break
                        for rt,x in zip(roots[c:c+w],span):
                            if rt not in assigned:
                                assigned[rt] = x
                                newly.append(rt)
                st = rng.randrange(n-size-1)
                row = [None]
                for rt,x in zip(roots[1:],book[st:st+size]):
                    if rt not in assigned:
                        assigned[rt] = x
                        newly.append(rt)
                    row.append(assigned[rt])
                if all(row[c]!=letters[q][c] for q,c in req.get(p,())):
                    letters.append(row)
                    break
                for rt in newly:
                    del assigned[rt]
                failures+=1
            else:
                break
        else:
            return [r[1:] for r in letters],k,failures,attempt
    raise L.BuildFail('packet redraw cap')


def encode(tx,key,deck=D):
    return [[-1]+W.encode('NC50',key,t,list(deck),deck,None)[0] for t in tx]


def scores(rows):
    x = L.fork_X(rows)
    return (sum(v is not None and v<=t for v,t in zip(x,LIMITS)), L.s2(rows), L.s3(rows),
            round(9*L.s4(rows)),round(18*L.s5s(rows)),L.s6(rows),W.m18(rows[6],rows[8],25,0))


if __name__=='__main__':
    h = header()
    checks = check_plans()
    print(h,checks,flush=True)
    save('inputs',dict(header=h,links=checks,python=sys.version,inputs={
        str(p.relative_to(ROOT)):receipt(p) for p in INPUT.values()}))
