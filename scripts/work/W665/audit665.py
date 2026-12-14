"""Re-read English, regenerate draws, verify paired bootstraps and rational scores."""
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import permutations, product
import json
from math import log, prod
from pathlib import Path
import random
import string
import time
import unicodedata

OUT = Path('results/work/W665')
BULK = Path('generated/work_W665')
ALPH = string.ascii_uppercase


def stream(arm,n,i):
    h = hashlib.sha256(('W665|%s-%d|%d'%(arm,n,i)).encode('ascii')).hexdigest()
    return random.Random(int(h,16))


def parse():
    book = {}
    title = False
    path = Path('data/reference_texts/kalevala_english_pg5186.txt')
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if line == 'EPILOGUE':
            break
        if line.startswith('RUNE ') and line.rstrip().endswith('.'):
            number = line.split()[1].strip('.')
            value = sum({'I':1,'V':5,'X':10,'L':50}[c] for c in number)
            value -= 2*sum(number.count(q) for q in ('IV','IX'))
            value -= 20*number.count('XL')
            assert value==len(book)+1
            book[value] = []
            title = True
        elif title:
            assert line.strip()
            title = False
        elif book:
            book[value].extend(c for c in unicodedata.normalize('NFC',line).upper() if c in ALPH)
    assert len(book)==50
    return {i:''.join(s) for i,s in book.items()}


def model(book):
    num = Counter()
    den = Counter()
    for i in range(1,17):
        text = book[i]
        for j in range(3,len(text)):
            num[text[j-3:j+1]] += 1
            den[text[j-3:j]] += 1
    return num,den


def rational(s,tables):
    num,den = tables
    a = prod(1+num[s[j:j+4]] for j in range(len(s)-3))
    b = prod(26+den[s[j:j+3]] for j in range(len(s)-3))
    return Fraction(a,b)


def extrema(s):
    return [max(s.count(c) for c in ALPH),s.count('E'),
            sum(s.count(c) for c in 'ETOANIRSHD')]


def permute(seq,r):
    for i in range(len(seq),1,-1):
        j = r.randrange(i)
        seq[j],seq[i-1] = seq[i-1],seq[j]


def wilson(s,r):
    # Follow the final pointers after a walk rather than editing its stack.
    outgoing = {}
    for j,c in enumerate(s[:-1]):
        outgoing.setdefault(c,[]).append(j)
    linked = {s[-1]}
    succ = {}
    for node in sorted(set(s)):
        x = node
        while x not in linked:
            choices = outgoing[x]
            j = choices[r.randrange(len(choices))]
            succ[x] = j
            x = s[j+1]
        x = node
        while x not in linked:
            linked.add(x)
            x = s[succ[x]+1]
    stacks = {}
    for c,edges in outgoing.items():
        others = [j for j in edges if j!=succ.get(c)]
        permute(others,r)
        stacks[c] = iter(others[::-1]+([succ[c]] if c in succ else []))
    text = [s[0]]
    for _ in s[1:]:
        text.append(s[next(stacks[text[-1]])+1])
    return ''.join(text)


def tiny():
    # Group all ternary words by endpoints and edge histogram, then
    # enumerate local labelled orders once per fibre. Verify last exits.
    cases = orders = valid = 0
    for n in range(2,8):
        fibres = defaultdict(set)
        for word in product('ABC',repeat=n):
            fibres[word[0],word[-1],tuple(sorted(zip(word,word[1:])))].add(word)
        for (u,v,edges),words in fibres.items():
            adj = defaultdict(list)
            for i,(a,b) in enumerate(edges):
                adj[a].append((i,b))
            tally = Counter()
            for os in product(*(permutations(a) for a in adj.values())):
                orders += 1
                paths = dict(zip(adj,os))
                ok = True
                for c in adj:
                    seen = set()
                    while c!=v:
                        if c in seen:
                            ok = False
                            break
                        seen.add(c)
                        c = paths[c][-1][1]
                walk = [u]
                queues = {c:iter(o) for c,o in paths.items()}
                while walk[-1] in queues:
                    nxt = next(queues[walk[-1]],None)
                    if nxt is None:
                        break
                    walk.append(nxt[1])
                assert ok==(len(walk)==n)
                if ok:
                    valid += 1
                    tally[tuple(walk)] += 1
            assert set(tally)==words and len(set(tally.values()))==1
            cases += 1
    return dict(graphs=cases, orders=orders, complete=valid)


def reproduce(n,k,book,training):
    x = stream('start',n,k).randrange(sum(len(book[i])-n+1 for i in range(17,51)))
    for rid in range(17,51):
        if x+n<=len(book[rid]):
            break
        x -= len(book[rid])-n+1
    s = book[rid][x:x+n]
    uniform,train = stream('uniform',n,k),stream('training',n,k)
    shuffled = list(s)
    permute(shuffled,stream('shuffle',n,k))
    twin = wilson(s,stream('euler',n,k))
    assert twin[0]==s[0] and twin[-1]==s[-1] and sorted(twin)==sorted(s)
    assert sorted(twin[j:j+2] for j in range(n-1))==sorted(s[j:j+2] for j in range(n-1))
    seq = [s, ''.join(uniform.choice(ALPH) for _ in s),
           ''.join(train.choice(training) for _ in s), ''.join(shuffled), twin]
    return rid,x,seq


def verify_intervals(n,groups,cells):
    ids = sorted(groups)
    draws = []
    for i in range(1999):
        r = stream('bootstrap',n,i)
        draws.append(Counter(ids[r.randrange(len(ids))] for _ in ids))
    for label,info in cells.items():
        col = {k:[row[label] for row in rows] for k,rows in groups.items()}
        totals = Counter(x for group in col.values() for x in group)
        assert [totals[z] for z in (2,1,0)]==[info[m] for m in 'wtl']
        assert info['rate']==(totals[2]+totals[1]/2)/256
        num = {k:sum(v) for k,v in col.items()}
        den = {k:2*len(v) for k,v in col.items()}
        vals = sorted(Fraction(sum(mult*num[j] for j,mult in draw.items()),
                               sum(mult*den[j] for j,mult in draw.items())) for draw in draws)
        assert [float(vals[49]),float(vals[-50])]==info['ci']


def main():
    before = time.process_time()
    info = json.loads((OUT/'paired.json').read_text())
    book = parse()
    assert [len(v) for v in book.values()]==info['lengths']
    training = ''.join(book[j] for j in range(1,17))
    assert [training.count(c) for c in ALPH]==info['training_histogram']
    tables = model(book)
    err = 0.
    total = 0
    for n in (32,64,96,128):
        obj = info[str(n)]
        buf = (BULK/f'pairs{n}.json').read_bytes()
        assert hashlib.sha256(buf).hexdigest()==obj['sha256']
        groups = defaultdict(list)
        for k,(rid,start,seq,sc) in enumerate(json.loads(buf)):
            x = [''.join(ALPH[j] for j in bytes.fromhex(h)) for h in seq]
            assert (rid,start,x)==reproduce(n,k,book,training)
            values = []
            for s,row in zip(x,sc):
                mx,e,ten = extrema(s)
                q = rational(s,tables)
                assert [mx,e,ten]==[row[0],row[1],row[3]]
                err = max(err,abs((log(q.numerator)-log(q.denominator))/(n-3)-row[2]))
                values.append([mx,e,q,ten])
                total += 1
            record = {}
            for arm,v in zip(('uniform','training','shuffle','euler'),values[1:]):
                for metric,a,b in zip(('max','E','tetragram','MFL'),values[0],v):
                    record[arm+'_'+metric] = 1+int(a>b)-int(a<b)
            groups[rid].append(record)
        verify_intervals(n,groups,obj['cells'])
    assert err<1e-12 and total==5120
    result = dict(texts=total, max_error=err, tiny=tiny(), ngrams=len(tables[0]))
    print(result, 'CPU', time.process_time()-before)
    (OUT/'replay.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    main()
