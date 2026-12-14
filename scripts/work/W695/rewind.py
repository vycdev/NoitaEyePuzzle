"""W695. Execute from repo root with python3 -B."""
import hashlib
import itertools
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

import physical as ph

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'results/work/W695'
sys.path.insert(0,str(ROOT/'scripts/work/W675'))
import legal
import screen as sc
from tier1_game_seeded_keyword_autokey import CANON82

S, P, G = sc.B, sc.P, sc.G
SIZES = (27,30,74,82)
L = ' '+sc.LETTERS+'ÅÄÖ'+sc.LETTERS.lower()+'åäö0123456789.,!?-'
BOOKS = dict(zip(('ENlast','ENfirst','FIlast','FIfirst','L','CANON82'),sc.BOOKS+[L,CANON82]))
assert [len(x) for x in BOOKS.values()] == [27,27,30,30,74,82]
assert all(len(x)==len(set(x)) for x in BOOKS.values())
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
BOOK_PATHS = [ROOT/'data/reference_texts'/f'kalevala_{name}.txt'
              for name in ['english_pg5186','finnish_pg7000']]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(name, value):
    data = json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(data.encode()) < 2**20
    (OUT/(name+'.json')).write_text(data)


def suffixes(reverse_tops, sizes):
    """Stop as soon as the last accept is impossible for all longer histories."""
    out = {a: [] for a in sizes}
    seen = set()
    for n,r in enumerate(reverse_tops,1):
        if n == 1:
            if not r:
                return out, n, 'zero'
            last = r
        elif r==last:
            return out, n, 'repeat'
        if r:
            seen.add(r)
        if len(seen)>max(sizes):
            return out, n, 'over'
        if len(seen) in out:
            out[len(seen)].append(n)
    return out, n, 'cap'


def history(terminal, stride, sizes=SIZES):
    jump = pow(G,-stride,P)
    preds, qs, invs = [], [], []
    def reverse():
        x = terminal
        for _ in range(10000):
            v = x*jump%P
            q,h = sc.fy(v)
            assert (h if stride==82 else h*G%P)==x
            preds.append(v)
            qs.append(q)
            invs.append(sc.inverse(q))
            yield q[0]
            x = v
    it = reverse()
    f = suffixes(it,sizes)
    def inverse_stream():
        for k in range(10000):
            if k == len(invs):
                next(it)
            yield invs[k][0]
    # Extend same generator if inverse needs more rows.
    i = suffixes(inverse_stream(),sizes)
    starts, raw, inv = ph.history(terminal,stride,len(preds))
    assert starts == preds[::-1] and raw == qs[::-1] and inv == invs[::-1]
    result = []
    for sign, (cells,n,stop), table in zip(('q','inv'),(f,i),(qs,invs)):
        tops = [q[0] for q in table[:n]]
        assert cells == ph.all_starts(tops[::-1],sizes)
        for a in sizes:
            starts1, upto, why = suffixes(tops,[a])
            assert starts1[a] == cells[a]
            result.append((sign,a,cells[a],upto,why,tops[:upto],preds,table))
    return result


class Draw(legal.Draws):
    def __init__(self, x, stride):
        super().__init__('continue',None)
        self.value = x
        self.extra = stride-82

    def shuffle(self):
        q = super().shuffle()
        if self.extra:
            self.value = self.value*G%P
            self.used += 1
        return q


def regenerate(start,stride,sign,a,n,t,table):
    draw = Draw(start,stride)
    actions = legal.held(draw,a,'rejectInverse' if sign=='inv' else 'reject')
    assert (draw.row, draw.used, draw.value, draw.rej)==(n,n*stride,t,n-a)
    end, keep, rows, tops = ph.forward(start,stride,sign=='inv',a)
    assert end==t and len(tops)==n and rows==actions
    assert [table[n-k] for k in keep]==rows and tops==[q[0] for q in table[:n][::-1]]
    assert len({q[0] for q in rows}|{0}) == a+1
    assert all(bytes(sorted(q))==sc.I for q in rows)
    assert all(q[r[0]]!=q[0] for q in rows for r in rows)
    decks = ph.deal(end)
    assert decks['D'] == sc.fy(draw.value)[0]
    return rows,keep,tops,decks


def decode(deck,rows,msg,f):
    sites = bytes(q[0] for q in rows)
    body = msg[f:]
    p,err = ph.decode(deck,rows,body)
    at = sc.compile_bank(sites,rows)
    trial = sc.walk(at,deck,body)
    assert trial.depth==len(p) and not trial.forks and not trial.capped
    assert trial.paths == ([p] if err is None else [])
    wire = sc.emit(sites,rows,deck,p)
    assert msg[:f]+wire == msg[:f+len(p)] == msg[:f]+ph.encrypt(deck,rows,p)
    d = sc.inverse(deck)
    for k,i in enumerate(p):
        assert d[body[k]] == sites[i]
        d = d.translate(at[sites[i]][0][1])
    if err is not None:
        assert d[body[len(p)]]==err and err not in sites
    return p, None if err is None else [f+len(p),body[len(p)],err]


def prose():
    return [re.sub('[^'+sc.LETTERS+('ÅÄÖ' if i else '')+']+',' ',path.read_text().upper()).strip()
            for i,path in enumerate(BOOK_PATHS)]


def tiny():
    counts = Counter()
    for m in range(2,6):
        sizes = tuple(range(1,m))
        for n in range(1,8):
            for tops in itertools.product(range(m), repeat=n):
                found = suffixes(reversed(tops),sizes)[0]
                assert found==ph.all_starts(tops,sizes)
                counts['tapes']+=1
                counts['cuts']+=n*len(sizes)
    for n in (3,4):
        perms = list(itertools.permutations(range(n)))
        for rows in itertools.product(perms,repeat=5 if n==3 else 3):
            for inv in (False,True):
                tops = [q.index(0) if inv else q[0] for q in rows]
                sizes = range(1,n)
                got = suffixes(reversed(tops),sizes)[0]
                assert got==ph.all_starts(tops,sizes)
                counts['permutation_sequences']+=1
    # Exhaustive tiny encryption/decryption, every legal nonzero-top bank.
    for n in (3,4):
        perms = list(map(bytes,itertools.permutations(range(n))))
        for a in range(1,n):
            for sites in itertools.permutations(range(1,n),a):
                for rows in itertools.product(*[[q for q in perms if q[0]==r] for r in sites]):
                    d = bytes(range(n-1,-1,-1))
                    for p in itertools.product(range(a),repeat=3):
                        ct = ph.encrypt(d,rows,p)
                        assert decode(d,rows,ct,0)==(bytes(p),None)
                        counts['tiny_walks']+=1
    return counts


def planted():
    rng = random.Random(695)
    texts = prose()
    witnesses = []
    checks = Counter()
    for stride,sign,a in itertools.product([82,83],['q','inv'],SIZES):
        for attempt in range(10000):
            start = rng.randrange(1,P)
            tape,_ = ph.swap_tape(start,stride)
            if ph.apply(reversed(tape) if sign=='inv' else tape)[0]:
                continue
            t,kept,rows,tops = ph.forward(start,stride,sign=='inv',a)
            if len(set(tops)) < len(tops)-tops.count(0)+1:
                break
        else:
            raise AssertionError('no duplicate')
        assert len(rows)==a and kept[-1]==len(tops) and kept[0]>1
        found = history(t,stride)
        label,size,dist,limit,stop,rev,preds,table = next(
            e for e in found if e[:2]==(sign,a))
        assert stop!='cap' and len(tops) in dist and preds[len(tops)-1]==start
        assert len(tops)-1 in dist and rev[:len(tops)]==tops[::-1]
        rows1,keep1,tops1,decks = regenerate(start,stride,sign,a,len(tops),t,table)
        assert (rows1,keep1,tops1)==(rows,kept,tops)
        witnesses.append([stride,sign,a,start,t,len(tops),tops.count(0),len(tops)-a-tops.count(0),dist])
        for alias,alphabet in BOOKS.items():
            if len(alphabet)!=a:
                continue
            for lang,text in enumerate(texts):
                if a<74 and lang!=(a==30):
                    continue
                for d,f in itertools.product(decks.values(),(1,3)):
                    for k,n in enumerate(sc.LENS):
                        j = rng.randrange(len(text)-n+f+1)
                        w = text[j:j+n-f]
                        pt = bytes(alphabet.index(c) for c in w)
                        head = bytes([d[74+k],66,5][:f])
                        msg = head+ph.encrypt(d,rows,pt)
                        assert all(x!=y for x,y in zip(msg[f:],msg[f+1:]))
                        assert decode(d,rows,msg,f)==(pt,None)
                        cut = rng.randrange(1,n-f)
                        bad = msg[:f+cut]+msg[f+cut-1:f+cut]+msg[f+cut+1:]
                        assert decode(d,rows,bad,f)==(pt[:cut],[f+cut,msg[f+cut-1],0])
                        checks['panels']+=1
                        checks['impossible']+=1
                        checks['letters']+=len(pt)
    return dict(plants=witnesses,checks=checks)


def inputs():
    decks = ph.deal(check=True)
    data,_ = sc.messages()
    assert data == ph.corpus() and sc.D == decks['D']
    assert bytes(v[0] for v in data)==decks['D9'][74:]
    return decks,data


def screen():
    decks,data = inputs()
    bounds, banks, trials, texts = {}, {}, [], []
    ordered,unord,named = set(),set(),set()
    for stride in (82,83):
        for sign,a,lengths,n,stop,tops,preds,table in history(S,stride):
            cell = f'{stride}-{sign}-{a}'
            bounds[cell] = dict(lengths=lengths,inspected=n,stop=stop,
                                reverse=tops,oldest=preds[n-1],distinct=len(set(tops)-{0}))
            for distance in lengths:
                start = preds[distance-1]
                rows,keep,forward,bs = regenerate(start,stride,sign,a,distance,S,table)
                assert decks==bs
                key = f'{cell}-{distance}'
                h = sha(b''.join(rows))
                ordered.add(h)
                unord.add(sha(b''.join(sorted(rows))))
                banks[key] = dict(seed=start,draws=distance*stride,keep=keep,
                                  sites=[q[0] for q in rows],zeros=forward.count(0),
                                  duplicates=distance-a-forward.count(0),sha256=h)
                labels = [tag for tag,b in BOOKS.items() if len(b)==a]
                for label in labels:
                    named.add(tuple(sorted(zip(BOOKS[label],rows))))
                for dk,f in itertools.product(decks,(1,3)):
                    panels = []
                    for panel,msg in zip(NAMES,data):
                        pt,err = decode(decks[dk],rows,msg,f)
                        panels.append([list(pt),err])
                        if err is None:
                            for label in labels:
                                w = ''.join(BOOKS[label][x] for x in pt)
                                texts.append([key,dk,f,panel,label,w])
                    trials.append([key,dk,f,labels,panels])
    files = [ROOT/'data/derived/messages.json', ROOT/'data/derived/trigrams.csv',
             ROOT/'results/work/W671/deck.json']+BOOK_PATHS
    info = dict(inputs={str(f.relative_to(ROOT)):sha(f.read_bytes()) for f in files},
                decks={k:list(v) for k,v in decks.items()},books=BOOKS,
                ordered=len(ordered),unordered=len(unord),named=len(named),
                bounds=bounds,banks=banks,trials=trials,texts=texts)
    save('screen',info)
    for k,v in bounds.items():
        print(k,v['lengths'],v['inspected'],v['stop'],v['distinct'])
    print('banks',len(banks),len(ordered),len(unord),len(named),'complete',len(texts))
    for k,d,f,ls,panels in trials:
        print(k,d,f,ls,[len(p) for p,e in panels])
    for text in texts:
        print(text)
    return list(bounds), [len(v['lengths']) for v in bounds.values()]


def nulls(keys,obs):
    rng = random.Random(695)
    records, cap, work = [], [], Counter()
    solutions = hashlib.sha256()
    for k in range(999):
        t = rng.randrange(1,P)
        lengths = []
        for stride in [82,83]:
            cells = history(t,stride)
            work['proposal_tapes'] += len(cells[0][-2])
            for sign,a,v,n,why,tops,preds,table in cells:
                assert keys[len(lengths)] == f'{stride}-{sign}-{a}'
                lengths.append(len(v))
                work['cuts_by_cell'] += n
                if why=='cap':
                    cap.append([t,stride,sign,a])
                for i in v:
                    rows,keep,forward,decks = regenerate(preds[i-1],stride,sign,a,i,t,table)
                    work['successful_starts']+=1
                    solutions.update(b''.join(rows)+decks['D9']+decks['D'])
        records.append([t]+lengths)
    def summary(x,lst):
        seq = sorted(lst)
        return dict(observed=x,total=sum(seq),nonzero=sum(y>0 for y in seq),
                    order_25_500_975_999=[seq[j-1] for j in (25,500,975,999)],
                    rank=1+sum(y>=x for y in seq),ties=seq.count(x))
    desc = {key:summary(x,lst) for key,x,lst in zip(keys,obs,zip(*(r[1:] for r in records)))}
    desc['sum'] = summary(sum(obs),[sum(r[1:]) for r in records])
    desc['active'] = summary(sum(y>0 for y in obs),[sum(y>0 for y in r[1:]) for r in records])
    save('uniform',dict(keys=keys,obs=obs,summary=desc,terminal_counts=records,
                        cap=cap,work=work,positive_banks_deals=solutions.hexdigest()))
    print(desc,work,cap)


if __name__ == '__main__':
    times = {}
    t = time.perf_counter()
    for job in ['tiny','planted','screen','nulls']:
        val = globals()[job](*args) if job=='nulls' else globals()[job]()
        if job=='screen':
            args = val
        elif job!='nulls':
            print(val)
            save(job,val)
        now = time.perf_counter()
        times[job]=now-t
        t = now
        print(job,times[job],flush=True)
    save('runtime',times)
