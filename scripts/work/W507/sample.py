"""Generate W507 pairs of synthetic tree packets and audit LZ78 pricing."""
import hashlib
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path
from time import perf_counter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W363'))
from corpus import book_bytes, sections
sys.path.pop(0)
OUT = Path('results/work/W507')
REG = Path('results/work/W424/registration.json')
reg = json.loads(REG.read_text())
L = reg['body_lengths']
depth = {(a,b):d for a,b,d in reg['pair_depths']}
assert len(depth)==36 and sum(L)==1027
D = [max([depth[j,i] for j in range(i)],default=0) for i in range(9)]
parent = [next((j for j in range(i) if depth[j,i]==D[i]),None) for i in range(9)]
SEED = 20261203507
N = np.array([16,24,32,48,64,80,96])


def save(name, value):
    (OUT/(name+'.json')).write_text(json.dumps(value,allow_nan=False,
        default=lambda x:x.tolist(),separators=(',',':'))+'\n')


def source(lang):
    data = book_bytes(lang)
    chunks = sections(lang,data)
    alpha = '[A-Z]' if lang=='EN' else '[A-ZÅÄÖ]'
    return {i:''.join(re.findall(alpha,chunks[i].removesuffix(' BOOK II'))) for i in range(17,51)}


def prefix(rows,i):
    return rows[parent[i]][:D[i]] if i else ''


def valid(rows,w):
    i = len(rows)
    return all(u[depth[j,i]]!=w[depth[j,i]] and u[:depth[j,i]]==w[:depth[j,i]]
               for j,u in enumerate(rows))


def sample(book,rng,avoid=()):
    offsets,rows = [],[]
    for i,n in enumerate(L):
        counts = [max(0,len(s)-n+1) for s in book.values()]
        for tries in range(1,100001):
            k = rng.randrange(sum(counts))
            for r,count in zip(book,counts):
                if k<count:
                    break
                k -= count
            if any(r==s and a<k+n and k<b for s,a,b in avoid):
                continue
            if any(r==s and a<k+n and k<a+m for (s,a,_),m in zip(offsets,L)):
                continue
            word = prefix(rows,i)+book[r][k+D[i]:k+n]
            if valid(rows,word):
                rows.append(word)
                offsets.append((r,k,tries))
                break
        else:
            raise RuntimeError('window cap')
    return rows,offsets


def shuffle(rows,rng):
    for attempt in range(1,100001):
        ans = []
        for i,w in enumerate(rows):
            tail = list(w[D[i]:])
            rng.shuffle(tail)
            v = prefix(ans,i)+''.join(tail)
            if not valid(ans,v):
                break
            ans.append(v)
        else:
            return ans,attempt
    raise RuntimeError('shuffle cap')


def audit(rows,control,offsets):
    for family in rows,control:
        assert list(map(len,family))==L
        for (i,j),d in depth.items():
            assert next(t for t,(x,y) in enumerate(zip(family[i],family[j])) if x!=y)==d
            r,a,_ = offsets[i]
            s,b,_ = offsets[j]
            assert r!=s or a+L[i]<=b or b+L[j]<=a
    for u,v,d in zip(rows,control,D):
        assert sorted(u[d:])==sorted(v[d:])


def direct(s):
    lookup = {'':0}
    out = []
    pos = 0
    while pos<len(s):
        k = pos
        while k<len(s) and s[pos:k+1] in lookup:
            k += 1
        out.append((lookup[s[pos:k]],s[k:k+1],(len(lookup)-1).bit_length()+5))
        if k<len(s):
            lookup[s[pos:k+1]] = len(lookup)
        pos = k+1
    return out


def trie(s):
    edges = [{}]
    node = 0
    result = []
    for c in s:
        if c in edges[node]:
            node = edges[node][c]
        else:
            result.append((node,c,5+math.ceil(math.log2(len(edges)))))
            edges[node][c] = len(edges)
            edges.append({})
            node = 0
    if node:
        result.append((node,'',5+math.ceil(math.log2(len(edges)))))
    return result


def checked(s):
    phrases = direct(s)
    assert phrases==trie(s)
    table = ['']
    for i,(p,c,bits) in enumerate(phrases):
        assert p<=i and (c or (p and i==len(phrases)-1))
        table.append(table[p]+c)
    assert ''.join(table)==s
    return sum(f[2] for f in phrases), len(phrases), int(bool(phrases and not phrases[-1][1]))


def main():
    start = perf_counter()
    for n in range(13):
        for v in itertools.product('AB',repeat=n):
            checked(''.join(v))
    assert checked('AA')==(11,2,1) and checked('AAA')==(11,2,0)
    assert checked('ABCDE')==(33,5,0)
    rng = random.Random(SEED)
    for lang in ['EN','FI']:
        book = source(lang)
        records,counts = [],[]
        for _ in range(48):
            words,offsets = sample(book,rng)
            null,tries = shuffle(words,rng)
            audit(words,null,offsets)
            records.append([offsets,tries,hashlib.sha256('|'.join(words+null).encode()).hexdigest()])
            counts.append([[[checked(w[:n]) for n in N] for w in rows] for rows in [words,null]])
        save(lang,dict(offsets_tries_hash=records,counts=counts,rune_lengths=list(map(len,book.values())),
                       book=hashlib.sha256(book_bytes(lang)).hexdigest(),reg=hashlib.sha256(REG.read_bytes()).hexdigest()))
        print(lang,len(records),sum(map(len,book.values())),np.array(counts).shape)
    print(perf_counter()-start)


if __name__=='__main__':
    main()
