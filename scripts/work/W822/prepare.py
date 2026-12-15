"""Public inputs, W740 setup replay and known-key practice data for W822. Run from root."""
import csv
import hashlib
import itertools
import json
import random
import statistics
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'scripts/work/W740')
import core
sys.path.pop(0)
from core import A_SET, KEYWORDS, NAMES

OUT = Path('results/work/W822')
GEN = Path('generated/work_W822')
BASE = 20261203000 + 822
P, G, S = 2147483647, 16807, 234899046


def rng(label):
    return random.Random(f'{BASE}/W822/{label}')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(name, value):
    data = json.dumps(value, ensure_ascii=False, indent=1) + '\n'
    assert len(data.encode()) < 2**20
    (OUT / (name + '.json')).write_text(data)


def inputs():
    # W714/verify approach, including a separate jump-ahead generator.
    raw = json.loads(Path('data/derived/messages.json').read_text())['messages']
    glyphs = [[] for _ in NAMES]
    with open('data/derived/trigrams.csv') as f:
        for rec in csv.DictReader(f):
            v = glyphs[NAMES.index(rec['message'])]
            x, y, z = map(int, rec['digits_base5'])
            assert int(rec['index']) == len(v)
            v.append(25*x+5*y+z)
            assert v[-1] == int(rec['value']) < 83
    assert glyphs == [raw[n]['values'] for n in NAMES] and sum(map(len,glyphs)) == 1036
    assert all(v[1:3] == [66,5] and all(x != y for x,y in zip(v,v[1:])) for v in glyphs)
    for i, t in [(0,24), (6,20)]:
        assert len({tuple(v[1:t+1]) for v in glyphs[i:i+3]}) == 1
        assert len({v[t+1] for v in glyphs[i:i+3]}) > 1
    receipt = json.loads(Path('results/work/W671/deck.json').read_text())
    checked = core.check_deal()
    states = [S*pow(G,k,P)%P for k in range(1,84)]
    js = [round(i*s/P) for i,s in zip(range(82,-1,-1),states)]
    assert states[:-1] == receipt['raw_draws'] and js[:-1] == receipt['j']
    assert [states[k] for k in (8,81,82)] == [1465118639,278659395,1914101305]
    decks = []
    b = list(range(83))
    for i,j in zip(range(82,-1,-1),js):
        b[i],b[j] = b[j],b[i]
        if i in (74,1,0):
            assert b[74:] == [v[0] for v in glyphs] == receipt['c0_by_id']
            assert b == checked['D9' if i==74 else 'D']
            if i:
                decks.append(bytes(b))
    return list(map(bytes,glyphs)),decks


def tables():
    tables, audit = core.construct()
    # Additional forward first-arrival sort on each recorded interval. Read the
    # schedule directly, independently of W740's backwards indexing and bins.
    prior = Path('results/work/W718')
    grid = json.loads((prior/'grid_check.json').read_text())['rows']
    by_uv = {tuple(r[:2]): r for r in grid}
    free = json.loads((prior/'simple.json').read_text())['records'][-1]['backwards']
    assert audit['tables'] == audit['distinct'] == 167 and audit['rows'] == 167*82
    assert len(set(q for _,q,_ in core.variants(tables))) == 668
    for table,cert in zip(tables,audit['certificates']):
        if cert['hold'] == ['free']:
            skipped = [r['hold'] for r in reversed(free)]
            assert cert['seed'] == free[-1]['predecessor']
        else:
            u,v,d,i,j,*_,seed = by_uv.pop(tuple(cert['hold']))
            assert cert['seed'] == seed and cert['grid'] == [d,i,j]
            skipped = [(u+v*(81-k))%83 for k in range(82)]
        x = cert['seed']
        d,i,j = cert['grid']
        assert sum(cert['lengths']) == cert['draws']
        for q,h,n in zip(table,skipped,cert['lengths']):
            first = [n]*83
            for t in range(n):
                x = G*x%P
                bin_id = (82*x+(i*x+j*P)//d)//P
                first[bin_id] = min(first[bin_id],t)
            eligible = [z for z in range(83) if z != h]
            order = sorted(range(82),key=lambda j:first[eligible[j]])
            assert bytes(order) == q
            assert [first[eligible[j]] for j in order[-2:]] == [n-1,n]
        assert x == S
        cert['endpoint'] = x
    assert not by_uv
    return tables,audit


def keywords():
    data = bytearray()
    literals = []
    for key in KEYWORDS:
        word = bytes(ord(c)%2 for c in key)
        data.extend(bytes([len(word)])+word)
        for a,abc in A_SET.items():
            ordered = core.alphabet(a,key)
            check = list(abc)
            for letter in key[::-1]:
                if letter in abc:
                    check.remove(letter)
                    check.insert(0,letter)
            assert ordered == ''.join(check)
            for spread in range(2):
                readers = bytes(1+((82*j)//a if spread else j) for j in range(a))
                assert tuple(r-1 for r in readers) == core.CODES[len(literals)%4]
                data.extend(bytes([a])+readers)
                literals.append((word,bytes(readers[ordered.index(c)] for c in abc)))
    (GEN/'keywords').write_bytes(data)
    return literals


def books():
    out = {}
    for a,abc in A_SET.items():
        name = {27:'english_pg5186',30:'finnish_pg7000'}[a]
        data = Path('data/reference_texts/kalevala_'+name+'.txt').read_text()
        text = unicodedata.normalize('NFC',data.upper())
        clean = ' '.join(''.join(c if c in abc else ' ' for c in text).split())
        assert clean == core.book(a)
        out[a] = bytes(abc.index(c) for c in clean)
    return out


def reset(b,prefix):
    d = bytearray(b)
    if len(prefix)==3:
        i = d.index(prefix[-1])
        d[0],d[i] = d[i],d[0]
    return bytes(d)


def moves(table,rev,word):
    result = [None]
    for j,row in enumerate(table[::1-2*rev]):
        q = bytes(map(row.index,range(82))) if word[j%len(word)] else row
        # Combine top exchange with the gather, destination -> original source.
        result.append(bytes([j+1]+[0 if r==j else r+1 for r in q]))
    return result


def emit(d,actions,slots):
    wire = bytearray()
    for r in slots:
        wire.append(d[r])
        d = bytes(map(d.__getitem__,actions[r]))
    return bytes(wire)


def pack(glyphs,decks):
    return b''.join(decks)+b''.join(bytes([len(g)])+g for g in glyphs)


def comparisons(glyphs,decks):
    permutations = []
    for label,n in [('labels',83), ('heads',74)]:
        rand = rng(label)
        for j in range(8):
            p = list(range(n))
            rand.shuffle(p)
            if n==83:
                g = [v[:1]+v[1:].translate(bytes(p)+bytes(256-n)) for v in glyphs]
                b = decks
            else:
                b = [bytes(d[i] for i in p)+d[n:] for d in decks]
                g = glyphs
            permutations.append(dict(kind=label,rep=j,perm=p))
            (GEN/f'packet{len(permutations)}').write_bytes(pack(g,b))
    (GEN/'packet0').write_bytes(pack(glyphs,decks))
    return permutations


def plants(glyphs,decks,banks,books,literals):
    stats = []
    f = (GEN/'plants').open('wb')
    for a in A_SET:
        for free in (0,1):
            rand = rng(f'plant/{a}/{free}')
            for i in range(12):
                w = rand.randrange(167)
                rev,deck,frame = i%2,i//2%2,1+2*(i//4%2)
                if free:
                    n = 1+i%10
                    bits = bytes(rand.randrange(2) for _ in range((n+1)//2))
                    word = (bits+bits[::-1][n%2:])
                    assert word == word[::-1]
                    readers = bytes(rand.sample(range(1,83),a))
                    lit = 255
                else:
                    lit = 4*(i%8)+2*(a==30)+i//8
                    word,readers = literals[lit]
                actions = moves(banks[w],rev,word)
                book = books[a]
                paths,wire = [],[]
                for panel,g in enumerate(glyphs):
                    m = len(g)-frame
                    start = rand.randrange(len(book)-m+1)
                    text = bytearray(book[start:start+m])
                    if panel in (1,2,7,8):
                        t = (24 if panel<3 else 20)-(frame-1)
                        text[:t] = paths[panel//3*3][:t]
                    # Reserve final letter of A-Z for its debut on panel nine.
                    text = text.replace(bytes([25]),bytes([0]))
                    if panel==8:
                        text[-2:] = bytes([25,25])
                    paths.append(text)
                    slots = bytes(readers[c] for c in text)
                    wire.append(g[:frame]+emit(reset(decks[deck],g[:frame]),actions,slots))
                seq = bytes(readers[c] for text in paths for c in text)
                assert seq.index(readers[25]) == len(seq)-2
                collision = len({(r-1)%len(word) for r in seq}) < len(set(seq))
                r,s = sorted(set(seq))[:2]
                u,v = actions[r],actions[s]
                assert bytes(map(u.__getitem__,v)) != bytes(map(v.__getitem__,u))
                assert 0 not in seq and max(seq)<=82
                f.write(bytes([w,rev,deck,frame,lit,len(word)])+word+pack(wire,decks)+seq)
                stats.append(dict(a=a,free=free,w=w,rev=rev,deck=deck,frame=frame,lit=lit,
                                  residue_collision=collision,palindrome=word==word[::-1],slots=len(set(seq)),max_slot=max(seq),
                                  late_first=len(seq)-2,length=len(word),wire_sha256=sha(b''.join(wire))))
    f.close()
    assert sum(row["residue_collision"] for row in stats) >= 40
    return stats


def forks(decks,banks,books,literals):
    rows = []
    # The table rows are expensive to invert, so build each inverse only once.
    inv = list(map(core.inverse,banks))
    for a,free,k in itertools.product(A_SET,(0,1),range(1,5)):
        rand = rng(f'fork/{a}/{free}/{k}')
        hist = Counter()
        book = books[a]
        for j in range(2000):
            w,rev,d,frame = j%167,j%2,j//2%2,1+2*(j//4%2)
            if free:
                word = bytes(rand.randrange(2) for _ in range(1+(j//8)%10))
                readers = bytes(rand.sample(range(1,83),a))
            else:
                word,readers = literals[4*((j//8)%8)+2*(a==30)+(j//64)%2]
            origin = reset(decks[d],bytes([0,66,5][:frame]))
            start = rand.randrange(len(book)-63)
            p = book[start:start+64]
            q = bytearray(p)
            for z in range(20,20+k):
                q[z] = (q[z]+rand.randrange(1,a))%a
            def walk(text):
                d = origin
                out = bytearray()
                for c in text:
                    r = readers[c]
                    out.append(d[r])
                    b = bytearray(d)
                    b[r] = d[0]
                    choose = (banks,inv)[word[(r-1)%len(word)]][w]
                    row = choose[82-r if rev else r-1]
                    d = d[r:r+1]+row.translate(b[1:]+bytes(174))
                return bytes(out)
            u,v = walk(p),walk(q)
            if j<16:
                actions = moves(banks[w],rev,word)
                for text,wire in ((p,u),(q,v)):
                    assert emit(origin,actions,[readers[c] for c in text]) == wire
            assert u[:20] == v[:20] and u[20] != v[20]
            x = next((x for x in range(1,41) if u[20+x:24+x]==v[20+x:24+x]),41)
            hist[x] += 1
        rows.append(dict(a=a,free=free,k=k,hist=hist,median=statistics.median(hist.elements()),
                         le4=sum(hist[t] for t in range(1,5))))
    return rows


if __name__ == '__main__':
    assert __debug__
    start = time.process_time()
    GEN.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    wires,decks = inputs()
    banks,audit = tables()
    (GEN/'tables').write_bytes(b''.join(map(b''.join,banks)))
    literals = keywords()
    text = books()
    audit.update(books={a:[len(t),sha(t)] for a,t in text.items()},keywords=KEYWORDS,
                 panel_lengths=list(map(len,wires)),decks=list(map(sha,decks)),
                 comparisons=comparisons(wires,decks))
    audit['plants'] = plants(wires,decks,banks,text,literals)
    audit['forks'] = forks(decks,banks,text,literals)
    audit['cpu'] = time.process_time()-start
    save('inputs',audit)
    print(audit['cpu'],audit['rows'],audit['distinct_rows'],audit['draws'],audit['forks'])
